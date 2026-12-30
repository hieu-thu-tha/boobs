"""Exercise the native app loop and real OpenCode service in an isolated project."""
from pathlib import Path
import os
import subprocess
import isolated_server
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def exercise():
    (ROOT / "evidence").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="boobs-window-") as home:
        env = dict(HOME=home, XDG_CONFIG_HOME=home, PATH=os.defpath, TMPDIR=home)
        with isolated_server.fixture(ROOT / ".tools/opencode", Path(home).resolve()) as (client, project, code):
            pairing = f"http://127.0.0.1:{client.port}/auth/connect/{code}"
            source = project / "hello.blood"
            source.write_text("namespace orbit\n\npub fn main() -> u8 {\n    0\n}\n")
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=project, env=env, check=True)
            (project / ".git/info/exclude").write_text("opencode.json\n")
            subprocess.run([str(ROOT / ".build/native-check"), str(project)], input=pairing,
                           text=True, cwd=ROOT, env=env, check=True, timeout=45)
            assert "// Edited while streaming" in source.read_text()
            print("PASS  Editor saved a live edit to disk")


if __name__ == "__main__":
    exercise()
