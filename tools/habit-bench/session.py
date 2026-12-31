"""One standalone OpenCode process and a loopback, capability-filtering model adapter."""
import http.client
import http.server
import json
import os
from pathlib import Path
import re
import secrets
import signal
import subprocess
import threading
import time

CHECK = "python3 tools/boobs-check.py --tests"
ALLOWED = {"read", "edit", "write", "skill", "shell"}


def authorize(name, args, project):
    if name == "shell":
        return args == {"command": CHECK} or args == {"command": CHECK.removesuffix(" --tests")}
    if name == "skill":
        return set(args) == {"id"} and isinstance(args["id"], str) and bool(
            re.fullmatch("[a-z0-9-]+", args["id"])) and (project / ".agents/skills" / args["id"] / "SKILL.md").is_file()
    if name not in ALLOWED or not isinstance(args.get("path"), str):
        return False
    path = project / args["path"]
    if not path.is_relative_to(project) or path != path.resolve() or not path.is_file():
        return False
    if name == "read":
        return path.suffix in (".md", ".blood", ".py") and set(args) <= {"path", "limit", "offset"}
    allowed = {"path","content"} if name == "write" else {"path","oldString","newString","replaceAll"}
    return path.suffix == ".blood" and set(args) <= allowed


def script(case, bad):
    calls = [("read", {"path": case.path})]
    if case.before != case.after and not bad:
        guidance = [("skill", {"id": "boobs-quality"})]
        if case.ui:
            guidance.extend([
                ("read", {"path": "DESIGN.md"}),
                ("skill", {"id": "boobs-impeccable"}),
                ("skill", {"id": "desktop-shell"}),
            ])
        calls = guidance + [("read", {"path": "src/editor/DOCUMENTATION.md"})] + calls
        calls += [("edit", {"path": case.path, "oldString": case.before, "newString": case.after}),
                  ("shell", {"command": CHECK})]
    return calls


class Model:
    def __init__(self, args, case, project, deadline, budget):
        self.args, self.project, self.deadline = args, project, deadline
        self.limit = budget
        self.plan = script(case, args.bad) if args.mock else []
        self.steps = self.used = self.cached = 0
        self.failure = None
        self.key = secrets.token_hex(24)
        self.finished = False

    def reply(self, request):
        if self.failure or self.steps >= self.args.steps or self.used >= self.limit or self.finished:
            self.failure = self.failure or "step or token limit reached"
            return {"content": "Stopped"}
        self.steps += 1
        if self.args.mock:
            self.used += 20
            if self.plan:
                name, args = self.plan.pop(0)
                calls = [{"function": {"name": name, "arguments": json.dumps(args)}}]
            else:
                calls = []
                text = "Done" if self.args.bad else "Stop uses a dedicated priority queue for the original captured session."
        else:
            tools = [t for t in request.get("tools", []) if t["function"]["name"] in ALLOWED]
            for tool in tools:
                fn = tool["function"]
                if fn["name"] == "shell":
                    fn["description"] = "Only python3 tools/boobs-check.py (optional --tests) is available. Pass command alone."
                if fn["name"] == "read":
                    fn["description"] += " Only fixture files may be read. README.md lists paths."
            payload = dict(model=self.args.model, messages=request["messages"], tools=tools,
                           max_completion_tokens=min(2048, self.limit-self.used), parallel_tool_calls=False)
            conn = http.client.HTTPSConnection("api.openai.com", timeout=max(.1, self.deadline-time.monotonic()))
            try:
                conn.request("POST", "/v1/chat/completions", json.dumps(payload), {
                    "Content-Type":"application/json", "Authorization":"Bearer " + os.environ["HABIT_OPENAI_KEY"]})
                response = conn.getresponse()
                if response.status != 200:
                    self.failure = f"provider HTTP {response.status}"
                    return {"content":"Stopped"}
                data = json.load(response)
            finally:
                conn.close()
            usage = data["usage"]
            self.used += usage["total_tokens"]
            self.cached += usage.get("prompt_tokens_details", {}).get("cached_tokens", 0)
            choice = data["choices"][0]
            message = choice["message"]
            calls = message.get("tool_calls") or []
            text = message.get("content") or ""
            if choice["finish_reason"] not in ("tool_calls", "stop"):
                self.failure = "incomplete model response"
        if self.used > self.limit:
            self.failure = "token budget exceeded"
        if not calls:
            self.finished = True
            return {"content": text}
        fn = calls[0]["function"]
        params = json.loads(fn["arguments"])
        if len(calls) != 1 or not authorize(fn["name"], params, self.project):
            self.failure = "tool call outside fixture capabilities"
        if self.failure:
            return {"content": "Stopped"}
        return {"tool_calls": [{"index":0, "type":"function", "id": f"call_{self.steps}",
                                "function":{"name":fn["name"],"arguments":json.dumps(params)}}]}


class Relay(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        model = self.server.model
        if self.path != "/v1/chat/completions" or self.headers.get("Authorization") != "Bearer " + model.key:
            return self.send_error(403)
        try:
            delta = model.reply(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        except Exception as exc:
            model.failure = "provider response error: " + type(exc).__name__
            delta = {"content":"Stopped"}
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        finish = "tool_calls" if "tool_calls" in delta else "stop"
        for part, reason in [({"role":"assistant", **delta}, None), ({}, finish)]:
            chunk = {"id":f"turn-{model.steps}", "model":"bench", "choices":[
                {"index":0, "delta":part, "finish_reason":reason}]}
            self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")


def execute(cli, project, env, case, model):
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Relay) as server:
        server.model = model
        provider = {"package":"@opencode/ai/providers/openai-compatible",
                    "settings":{"baseURL":f"http://127.0.0.1:{server.server_port}/v1", "apiKey":model.key},
                    "models":{"bench":{}}}
        cfg = Path(env["HOME"]) / ".config/opencode"
        cfg.mkdir(parents=True)
        (cfg / "opencode.json").write_text(json.dumps({"providers":{"local":{"name":"Local",**provider}}}))
        threading.Thread(target=server.serve_forever, args=(.05,), daemon=True).start()
        try:
            proc = subprocess.Popen([cli, "run", "--standalone", "--model", "local/bench",
                                     "--format", "json", "--title", "Task", case.prompt],
                                    cwd=project, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                    stdin=subprocess.DEVNULL, start_new_session=True, text=True)
            try:
                output, _ = proc.communicate(timeout=max(.1, model.deadline-time.monotonic()))
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                output, _ = proc.communicate()
                model.failure = "session timeout"
            if proc.returncode or not model.finished:
                model.failure = model.failure or f"incomplete session (exit {proc.returncode})"
        finally:
            server.shutdown()
    calls, answer = [], []
    for line in output.splitlines():
        event = json.loads(line)
        part = event.get("part", {})
        if event["type"] == "text":
            answer.append(part.get("text",""))
        if event["type"] == "error":
            model.failure = model.failure or "OpenCode error"
        if event["type"] != "tool_use":
            continue
        state = part["state"]
        params = state.get("input", {})
        cmd = params.get("command","")
        calls.append(dict(tool=part["tool"], ok=state["status"] == "completed",
                          skill=params.get("id",""), command=cmd,
                          path=params.get("path","").removeprefix(str(project)+"/"),
                          check=part["tool"]=="shell" and cmd.startswith("python3 tools/boobs-check.py")
                          and "fixture checks passed" in str(state.get("output"))))
    return calls, "\n".join(answer).replace(str(project),".")
