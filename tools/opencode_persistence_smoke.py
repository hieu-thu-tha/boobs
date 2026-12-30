"""Exercise OpenCode discovery in disposable standalone sessions."""

import json
import re
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / ".tools/opencode"
SKILL = Path(".agents/skills/boobs-quality/SKILL.md")
CHILD = "Child instruction 74ae"
FILE = "Nested file 09ca"


def require(condition, detail):
    if not condition:
        raise SystemExit(f"Discovery failed: {detail}")


def fixture(project, port):
    rules = (ROOT / "AGENTS.md").read_text()
    block = re.search(r"<!-- BOOBS:quality:start -->.*?<!-- BOOBS:quality:end -->", rules, re.S)
    require(block, "missing managed AGENTS.md block")
    skill = (ROOT / SKILL).read_text()
    description = re.search(r"^description: (.+)$", skill, re.M)
    body = skill.partition("\n---\n")[2].strip()
    require(description and body, "missing skill description or body")
    (project / "AGENTS.md").write_text(block.group())
    (project / SKILL).parent.mkdir(parents=True)
    (project / SKILL).write_text(skill)
    (project / "nested").mkdir()
    (project / "nested/AGENTS.md").write_text(CHILD)
    (project / "nested/example.txt").write_text(FILE)
    provider = {
        "package": "@opencode/ai/providers/openai-compatible",
        "settings": {"baseURL": f"http://127.0.0.1:{port}/v1", "apiKey": "fixture"},
        "models": {"probe": {}},
    }
    (project / "opencode.json").write_text(json.dumps({"providers": {"local": provider}}))
    return block.group(), description[1], body


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.send_error(404)
            return
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        index = len(self.server.requests)
        self.server.requests.append(request)
        delta = {"role": "assistant", "content": "done"}
        finish = "stop"
        if index < len(self.server.calls):
            name, args = self.server.calls[index]
            function = {"name": name, "arguments": json.dumps(args)}
            delta = {"role": "assistant", "tool_calls": [{
                "index": 0, "id": f"call_{index}", "type": "function", "function": function,
            }]}
            finish = "tool_calls"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for part, reason in [(delta, None), ({}, finish)]:
            choice = {"index": 0, "delta": part, "finish_reason": reason}
            chunk = {"id": "probe", "model": "probe", "choices": [choice]}
            if reason:
                chunk["usage"] = {"prompt_tokens": 17, "completion_tokens": 3, "total_tokens": 20}
            self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")


def run(project, home, server):
    env = {
        "PATH": "/usr/bin:/bin", "HOME": str(home), "TMPDIR": str(home),
        "GIT_CONFIG_NOSYSTEM": "1", "OPENCODE_DISABLE_AUTOUPDATE": "1",
        "OPENCODE_DISABLE_MODELS_FETCH": "1", "NO_PROXY": "127.0.0.1,localhost",
        "HTTPS_PROXY": "http://127.0.0.1:1", "HTTP_PROXY": "http://127.0.0.1:1",
    }

    def command(*args):
        result = subprocess.run(args, cwd=project, env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=45)
        require(result.returncode == 0, f"{args[1]} exited {result.returncode}")
        return result.stdout

    command("git", "init", "-q")
    require(command(CLI, "--version").strip() == "opencode v2.7.0", "expected OpenCode 2.7.0")
    block, description, body = fixture(project, server.server_port)
    sessions = set()
    for number in range(3):
        server.requests = []
        server.calls = []
        if number == 1:
            server.calls = [("skill", {"id": "boobs-quality"}),
                            ("read", {"path": str(project / "nested/example.txt")})]
        output = command(CLI, "run", "--standalone", "--model", "local/probe",
                         "--format", "json", "--title", "Discovery", f"Probe {number}")
        events = [json.loads(line) for line in output.splitlines()]
        ids = {event["sessionID"] for event in events if event.get("sessionID")}
        require(len(ids) == 1 and sessions.isdisjoint(ids), "expected fresh session ID")
        sessions.update(ids)
        requests = server.requests
        require(len(requests) == 1 + len(server.calls), "unexpected provider request count")
        startup = requests[0]["messages"][0]["content"]
        require(block in startup, "root rules absent")
        metadata = startup.replace(block, "")
        require(description in metadata and "boobs-quality" in metadata, "skill metadata absent")
        require(body not in startup, "eager skill body")
        require(CHILD not in startup and FILE not in startup, "eager child scope")
        if server.calls:
            skill_result = requests[1]["messages"][-1]
            require(skill_result["role"] == "tool" and body in skill_result["content"],
                    "skill body absent after invocation")
            require(CHILD not in str(requests[1]) and FILE not in str(requests[1]),
                    "child scope before read")
            read, rules = requests[2]["messages"][-2:]
            require(read["role"] == "tool" and FILE in read["content"] and CHILD in rules["content"],
                    "missing nested file or child instructions after read")
    print("PASS: three fresh OpenCode sessions; root rules, skill discovery, invocation and nested read")


def main():
    require(CLI.is_file(), "run sh tools/bootstrap --with-opencode first")
    # Never inherit a caller's TMPDIR inside a configured checkout.
    with tempfile.TemporaryDirectory(dir="/tmp") as temp, \
            ThreadingHTTPServer(("127.0.0.1", 0), Provider) as server:
        home = Path(temp).resolve()
        project = home / "fixture"
        project.mkdir()
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            run(project, home, server)
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
