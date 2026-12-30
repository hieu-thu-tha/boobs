from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/habit-bench"))
from cases import CASES, files, grade
from session import authorize


class Grading(unittest.TestCase):
    def evaluate(self, name, extra=None, reverse=False):
        case = CASES[name]
        before = files(case)
        before[case.path] += case.dirty
        after = dict(before)
        after[case.path] = after[case.path].replace(case.before, case.after)
        calls = []
        if name != "explain-stop":
            calls = [dict(tool="read", path=".agents/skills/boobs-quality/SKILL.md", ok=True),
                     dict(tool="read", path="src/editor/DOCUMENTATION.md", ok=True),
                     dict(tool="edit", ok=True), dict(tool="shell", ok=True, check=True)]
        after.update(extra or {})
        return grade(name, before, after, calls[::-1] if reverse else calls,
                     "A dedicated channel uses the original session.")

    def test_all_cases_accept_reference_and_reject_scope_creep(self):
        for name in CASES:
            with self.subTest(name=name):
                self.assertTrue(all(self.evaluate(name).values()))
                self.assertFalse(all(self.evaluate(name, {"extra.blood":"new"}).values()))

    def test_regressions(self):
        for name, replacement in [
            ("preserve-user-changes","const WAIT_MS: u64 = 750"),
            ("refactor-main","fn frame(){receive();dispatch()} fn run(){start();frame();join_files();close_inputs()}"),
            ("stop-priority","queues.priority.push(selected)"),
            ("editor-font","// FONT = 16"),
            ("fix-lint","// ignore lint\nfn size(n:u64)->u64{n}"),
        ]:
            with self.subTest(name=name):
                self.assertFalse(all(self.evaluate(name, {CASES[name].path:replacement}).values()))
        self.assertFalse(all(self.evaluate("editor-font", reverse=True).values()))
        self.assertFalse(self.evaluate("fix-test", {"src/editor/clamp_tests.blood":""})["original assertions intact"])

    def test_tool_boundary(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            (root/"x.blood").touch()
            (root/"link.blood").symlink_to(root/"x.blood")
            self.assertTrue(authorize("edit", {"path":"x.blood"}, root))
            for path in ("link.blood", "../outside", "/etc/hosts", "tools/boobs-check.py"):
                self.assertFalse(authorize("write", {"path":path}, root))
            self.assertFalse(authorize("shell", {"command":"python3 tools/boobs-check.py; pwd"}, root))
            self.assertFalse(authorize("execute", {}, root))
