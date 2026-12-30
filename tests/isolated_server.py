"""Disposable OpenCode 2 service. No inherited configuration or account."""
import base64
import contextlib
import http.client
import http.server
import json
import os
import secrets
import signal
import socket
import subprocess
import threading
import time

HOST = "127.0.0.1"


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


class Client:
    def __init__(self, port, password):
        self.port, self.password = port, password

    def request(self, path, body=None, *, redeem=False, timeout=5):
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if not redeem:
            auth = base64.b64encode(f"opencode:{self.password}".encode()).decode()
            headers["Authorization"] = "Basic " + auth
        with contextlib.closing(http.client.HTTPConnection(HOST, self.port, timeout=timeout)) as conn:
            conn.request("GET" if body is None else "POST", path,
                         None if body is None else json.dumps(body).encode(), headers)
            res = conn.getresponse()
            check(200 <= res.status < 300, f"Local server HTTP {res.status}")
            return json.loads(res.read() or b"{}")


class Mock(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def chunks(self, payload):
        for i in range(35):
            yield {"content": " tick" if i else "Hello", "role": "assistant"}, None
            time.sleep(.15)
        yield {}, "stop"

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        chunk = dict(id="chatcmpl-" + secrets.token_hex(6), object="chat.completion.chunk",
                     created=int(time.time()), model="demomodel")
        try:
            for delta, reason in self.chunks(payload):
                chunk["choices"] = [dict(index=0, delta=delta, finish_reason=reason)]
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
        except OSError:
            pass


@contextlib.contextmanager
def service(executable, root, project, port, *, config=None):
    home = root / "home"
    cfg = home / ".config/opencode"
    cfg.mkdir(parents=True)
    provider = {"name": "Demo", "env": ["FAKE_DEMO_KEY"],
                "package": "@opencode/ai/providers/openai-compatible",
                "settings": {"baseURL": f"http://{HOST}:{port}/v1"},
                "models": {"demomodel": {"name": "Demo"}}}
    settings = dict(config or {}, providers={"localdemo": provider}, model="localdemo/demomodel")
    (cfg / "opencode.json").write_text(json.dumps(settings))
    with socket.socket() as sock:
        sock.bind((HOST, 0))
        client = Client(sock.getsockname()[1], secrets.token_urlsafe(32))
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH=os.defpath, TMPDIR=str(root),
               OPENCODE_PASSWORD=client.password, FAKE_DEMO_KEY="dummy",
               OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1")
    child = subprocess.Popen([str(executable.resolve()), "serve", "--hostname", HOST,
                              "--port", str(client.port)], cwd=project, env=env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        for _ in range(150):
            check(child.poll() is None, "Server failed to start")
            try:
                info = client.request("/api/info", timeout=.5)
                break
            except (OSError, RuntimeError):
                time.sleep(.1)
        else:
            raise TimeoutError("Server readiness")
        check(info.get("version") == "2.7.0", "Expected OpenCode 2.7.0")
        yield client
    finally:
        if child.poll() is None:
            os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(3)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()


@contextlib.contextmanager
def fixture(executable, root):
    project = root / "project"
    project.mkdir()
    with http.server.ThreadingHTTPServer((HOST, 0), Mock) as provider:
        threading.Thread(target=provider.serve_forever, daemon=True).start()
        try:
            with service(executable, root, project, provider.server_port) as client:
                yield client, project, client.request("/api/pair", {})["code"]
        finally:
            provider.shutdown()
