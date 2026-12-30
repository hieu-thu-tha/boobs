"""Exercise the Blood transport with a private OpenCode 2.7.0 server and a local model."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import isolated_server as kit

ROOT = Path(__file__).resolve().parents[1]
SDK = ROOT / "packages" / "opencode"
sys.dont_write_bytecode = True


def build(work: Path) -> Path:
    # Blood 0.0.28 forbids host entry points inside a workspace dependency.
    # Promote only this disposable copy to a root. No SDK source rewriting.
    src = work / "client"
    shutil.copytree(SDK, src)
    shutil.copy(src / "probe_main.blood.in", src / "main.blood")
    manifest = src / "package.blood"
    package = manifest.read_text().rstrip().removesuffix("}")
    package = package.replace(".Scheduler]", ".Scheduler, .Stdio]", 1)
    grants = [line for line in (ROOT / "package.blood").read_text().splitlines()
              if 'Grant { via: ["http",' in line]
    manifest.write_text(package + "    grants: [\n" + "\n".join(grants) + "\n    ]\n}\n")
    executable = work / "probe"
    env = dict(os.environ, BLOOD_DB=str(work / "db"))
    blood = ROOT / "blood"
    for args in (["pkg", "lock", "--offline"], ["build", "opencode.probe.main", "-o", executable]):
        subprocess.run([blood, *args], cwd=src, env=env, check=True)
    return executable


def run(executable: Path, client, project: Path, code: str) -> None:
    # Seed independent pending work: the text-only mock cannot ask questions.
    fixture = client.request("/api/session", {
        "title": "Pending", "location": {"directory": str(project)},
        "permissions": [{"action": "edit", "resource": "*", "effect": "ask"}],
    })["data"]["id"]
    base = f"/api/session/{fixture}"
    permission = client.request(base + "/permission", {"action": "edit", "resources": ["scratch.txt"]})
    kit.check(permission["data"]["effect"] == "ask", "Expected a pending permission")
    client.request(base + "/form", {
        "title": "Choose a label",
        "fields": [{"type": "string", "key": "label", "required": True, "title": "Label"}],
    })
    data = json.dumps({
        "link": f"http://{kit.HOST}:{client.port}/auth/connect/{code}",
        "directory": str(project), "pending": fixture,
    }).encode()
    try:
        result = subprocess.run([executable], input=data, env={"PATH": os.defpath}, cwd=project,
                                stderr=subprocess.DEVNULL, timeout=50)
    except subprocess.TimeoutExpired:
        raise SystemExit("Blood probe timed out") from None
    if result.returncode:
        raise SystemExit(f"Blood probe failed at check {result.returncode} (see probe.blood)")
    for kind in ("permission", "form"):
        kit.check(not client.request(base + "/" + kind)["data"], f"Unanswered {kind} fixture")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", type=Path, default=ROOT / ".tools" / "opencode")
    parser.add_argument("--probe", type=Path, help="Reuse an already-built Blood probe")
    args = parser.parse_args()
    args.hold = False
    with tempfile.TemporaryDirectory(prefix="boobs-client-") as tmp:
        root = Path(tmp).resolve()
        exe = args.probe.resolve() if args.probe else build(root)
        with kit.fixture(args.opencode, root) as (client, project, code):
            run(exe, client, project, code)


if __name__ == "__main__":
    main()
