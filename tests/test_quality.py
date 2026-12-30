"""Exercise the real formatter against disposable flat Git workspaces."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

FORMAT = Path(__file__).resolve().parents[1] / "tools/blood-format.py"
DIRTY = "pub fn value() -> u64 {   1   }\n"


class QualityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.put("tools/blood-format.py", FORMAT.read_text())
        self.put("workspace.blood")
        self.put("src/old.blood")
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                 "commit", "-qm", "base")

    def put(self, name, text=DIRTY):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True)

    def fmt(self, *args, expected=0, ci=False):
        result = subprocess.run(
            [sys.executable, "tools/blood-format.py", *args], cwd=self.root,
            env={**os.environ, "GITHUB_ACTIONS": str(ci).lower()}, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_docs_and_deletion(self):
        self.put("README.md", "Documentation\n")
        self.git("add", "README.md")
        self.assertIn("No eligible", self.fmt("--base", "HEAD"))
        self.git("rm", "-q", "src/old.blood")
        self.assertIn("No eligible", self.fmt("--base", "HEAD"))

    def test_changed_sources_only(self):
        path = self.put("packages/opencode/with spaces.blood")
        self.git("add", "packages")
        new = self.put("src/untracked.blood")
        args = ("--base", "HEAD")
        self.assertIn(path.name, self.fmt(*args, expected=1))
        self.assertIn("read-only", self.fmt(*args, "--write", ci=True, expected=2))
        self.assertEqual(path.read_text(), DIRTY)
        self.fmt(*args, "--write")
        self.assertNotEqual(path.read_text(), DIRTY)
        self.fmt(*args)
        self.assertEqual(new.read_text(), DIRTY)
        self.assertEqual((self.root / "src/old.blood").read_text(), DIRTY)

    def test_full_selection(self):
        ignored = [
            "vendor/vlad/documents/doc.blood", "packages/vendor/lib.blood",
            "src/third_party/lib.blood", "src/generated/unit.blood", "src/unit_generated.blood",
            "src/.cache/lib.blood", "src/package.blood", "package.blood", "workspace.blood",
            "handoff/example.blood", "references/examples/main.blood",
            "tools/build/out.blood", "tools/dist/out.blood", "tools/target/out.blood",
            "tools/node_modules/lib.blood", ".refs/copy.blood",
        ]
        for name in ignored:
            self.put(name)
        self.put("root.blood")
        (self.root / "src/link.blood").symlink_to("../package.blood")
        self.git("add", "-f", ".")
        self.fmt("--write")
        self.fmt()
        self.assertNotEqual((self.root / "root.blood").read_text(), DIRTY)
        self.assertTrue((self.root / "src/link.blood").is_symlink())
        for name in ignored:
            self.assertEqual((self.root / name).read_text(), DIRTY, name)


if __name__ == "__main__":
    unittest.main()
