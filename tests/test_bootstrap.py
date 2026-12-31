"""Run the Windows bootstrap branch against disposable, verified ZIPs in a minimal shell."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile


@unittest.skipUnless(os.name == "posix", "Fixture emulates Git Bash with a POSIX shell")
class WindowsBootstrap(unittest.TestCase):
    def test_verified_archives_without_unzip(self):
        with tempfile.TemporaryDirectory(prefix="boobs bootstrap ") as temp:
            root = Path(temp)
            tools = root / ".tools"
            tools.mkdir()
            commands = root / "bin"
            commands.mkdir()
            for name in ("chmod", "dirname", "mkdir", "sha256sum" if shutil.which("sha256sum") else "shasum"):
                (commands / name).symlink_to(shutil.which(name))
            (commands / "python3").symlink_to(sys.executable)

            def script(path, command):
                path.write_text(f"#!/bin/sh\n{command}\n")
                path.chmod(0o755)

            script(commands / "uname", "echo MINGW64_NT-10.0 x86_64")
            # POSIX needs execute bits for the stand-ins after the real ZIP extraction.
            script(commands / "python", """set -e
python3 "$@"
for exe in .tools/sdk/bin/blood.exe .tools/opencode.exe; do
    if [ -f "$exe" ]; then chmod +x "$exe"; fi
done""")
            repo = Path(__file__).resolve().parents[1]
            shutil.copy2(repo / "blood", root / "blood")

            source = (repo / "tools/bootstrap").read_text()
            compiler = "bin/blood.exe"
            store = "share/blood/std-store/sysroot.k2"
            for variable, members in (("blood", [compiler, store]), ("oc", ["opencode.exe"])):
                pattern = rf"{variable}=(windows-\S+\.zip)\s+\w+=([a-f0-9]{{64}})"
                suffix, pin = re.search(pattern, source).groups()
                name = re.search(rf'"([^"]+-)\${variable}" "\$(?:bh|oh)"', source).group(1)
                archive = tools / (name + suffix)
                with zipfile.ZipFile(archive, "w") as package:
                    for member in members:
                        payload = f'#!/bin/sh\necho "{member} $*"\n' if member.endswith(".exe") else "verified"
                        package.writestr(member, payload)
                source = source.replace(pin, hashlib.sha256(archive.read_bytes()).hexdigest())

            (root / "tools").mkdir()
            (root / "tools/bootstrap").write_text(source)
            command = ["/bin/sh", "tools/bootstrap", "--with-opencode"]
            env = {"PATH": str(commands)}
            run = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stdout.strip().splitlines()[-1], "opencode.exe --version")
            self.assertIn(f"{compiler} --version", run.stdout.splitlines())
            self.assertEqual((tools / "sdk" / store).read_text(), "verified")
            installed = (tools / "opencode.exe").read_bytes()

            with zipfile.ZipFile(archive, "w") as changed:
                changed.writestr("opencode.exe", "unverified")
            failed = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual((tools / "opencode.exe").read_bytes(), installed)
