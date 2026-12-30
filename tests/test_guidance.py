import runpy
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
check = runpy.run_path(str(ROOT / "tools/boobs-check.py"))


class Guidance(unittest.TestCase):
    def test_broken_discovery(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for pattern in ["AGENTS.md", check["SKILL"], "docs/agents/*.md",
                            ".github/workflows/*.yml", "tools/*.py", "tools/habit-bench/*.py", "blood-lint.json"]:
                for src in ROOT.glob(pattern):
                    dst = root / src.relative_to(ROOT)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(src, dst)
            validate = check["guidance"]
            skill = root / check["SKILL"]
            skill.unlink()
            with self.assertRaisesRegex(ValueError, "SKILL.md"):
                validate(root)
            shutil.copy(ROOT / check["SKILL"], skill)
            validate(root)
            (root/"AGENTS.override.md").write_text("different")
            with self.assertRaisesRegex(ValueError, "override"):
                validate(root)
