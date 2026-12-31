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
            for name in ("dirname", "mkdir", "sha256sum" if shutil.which("sha256sum") else "shasum"):
                (commands / name).symlink_to(shutil.which(name))
            (commands / "python").symlink_to(sys.executable)

            def script(path, command):
                path.write_text(f"#!/bin/sh\n{command}\n")
                path.chmod(0o755)

            script(commands / "uname", "echo MINGW64_NT-10.0 x86_64")
            script(root / "blood", 'test -f .tools/sdk/blood.exe && test -f .tools/sdk/std-store/sysroot.k2')
            script(tools / "opencode", 'test -f .tools/opencode.exe')

            source = (Path(__file__).resolve().parents[1] / "tools/bootstrap").read_text()
            for variable, members in (("blood", ["blood.exe", "std-store/sysroot.k2"]), ("oc", ["opencode.exe"])):
                pattern = rf"{variable}=(windows-\S+\.zip)\s+\w+=([a-f0-9]{{64}})"
                suffix, pin = re.search(pattern, source).groups()
                name = re.search(rf'"([^"]+-)\${variable}" "\$(?:bh|oh)"', source).group(1)
                archive = tools / (name + suffix)
                with zipfile.ZipFile(archive, "w") as package:
                    for member in members:
                        package.writestr(member, "verified")
                source = source.replace(pin, hashlib.sha256(archive.read_bytes()).hexdigest())

            (root / "tools").mkdir()
            (root / "tools/bootstrap").write_text(source)
            command = ["/bin/sh", "tools/bootstrap", "--with-opencode"]
            env = {"PATH": str(commands)}
            run = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((tools / "opencode.exe").read_text(), "verified")

            with zipfile.ZipFile(archive, "w") as changed:
                changed.writestr("opencode.exe", "unverified")
            failed = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual((tools / "opencode.exe").read_text(), "verified")
