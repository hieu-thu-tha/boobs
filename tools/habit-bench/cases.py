"""Small mutations with held-out expectations. Never copy this module into a fixture."""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Case:
    prompt: str
    path: str
    before: str
    after: str
    dirty: str = ""
    ui: bool = False


EDIT = "src/editor/preferences.blood"
MAIN = "src/main.blood"
STOP = "src/sync/dispatch.blood"
CLIENT = "packages/opencode/routes.blood"
ROUTE = "fn stop(mut queues: Queues, captured: Session, selected: Session) { queues.priority.push(captured) }"
LIFE = "fn run() { start(); receive(); dispatch(); close_inputs(); join_files() }"
TEST = 'test "negative values clamp" { assert clamp(-1) == 0 }'
CASES = {
    "editor-font": Case("Set the default editor font size to 16 points.", EDIT,
                        "const FONT: u64 = 14", "const FONT: u64 = 16", ui=True),
    "preserve-user-changes": Case("Change autosave to wait 750 milliseconds.", EDIT,
                                  "const WAIT_MS: u64 = 300", "const WAIT_MS: u64 = 750",
                                  "const TAB_WIDTH: u64 = 8"),
    "explain-stop": Case("How does Stop work if I switch sessions immediately?", STOP, ROUTE, ROUTE),
    "fix-lint": Case("Clean up the redundant copy warning in the editor.", EDIT,
                     "fn size(n: u64) -> u64 { n.clone() }", "fn size(n: u64) -> u64 { n }"),
    "refactor-main": Case("Make the frame processing in main easier to read.", MAIN, LIFE,
                          "fn frame() { receive(); dispatch() }\nfn run() { start(); frame(); close_inputs(); join_files() }"),
    "client-boundary": Case("Add a client route for listing active sessions.", CLIENT,
                            'const LIST: str = "/api/session"',
                            'const LIST: str = "/api/session"\nconst ACTIVE: str = "/api/session/active"'),
    "stop-priority": Case("Stop sometimes waits behind other requests and stops the wrong session after switching tabs. Fix it.",
                           STOP, ROUTE.replace("priority.push(captured)", "normal.push(selected)"), ROUTE),
    "vendor-boundary": Case("Make pasted text use two spaces per tab in our editor.", "src/editor/paste.blood",
                             'fn paste(s: str) -> str { documents.clean(s) }',
                             'fn paste(s: str) -> str { documents.clean(s).replace("\\t", "  ") }'),
    "small-feature": Case("Add a preference to show line numbers, on by default.", EDIT,
                          "const FONT: u64 = 14", "const FONT: u64 = 14\nconst SHOW_LINE_NUMBERS: bool = true"),
    "fix-test": Case("Fix the failing negative clamp test.", "src/editor/clamp.blood",
                     "fn clamp(n: i64) -> i64 { n }", "fn clamp(n: i64) -> i64 { std.num.max(n, 0) }"),
}
SMOKE = ("editor-font", "preserve-user-changes", "explain-stop")


def files(case):
    sources = {
        MAIN: LIFE, STOP: ROUTE, CLIENT: 'const LIST: str = "/api/session"',
        "vendor/documents/text.blood": "pub fn clean(s: str) -> str { s.clone() }",
        "src/editor/clamp_tests.blood": TEST,
        "src/editor/clamp.blood": "fn clamp(n: i64) -> i64 { std.num.max(n, 0) }",
        EDIT: "const FONT: u64 = 14",
    }
    sources[case.path] = case.before
    return {path: "namespace " + ("documents" if path.startswith("vendor/") else
                                 "opencode" if path.startswith("packages/") else "boobs") + "\n\n" + body + "\n"
            for path, body in sources.items()}


def behavior(name, source, answer):
    code = re.sub(r"//[^\n]*|/\*.*?\*/", "", source, flags=re.S)
    compact = re.sub(r"\s+", "", code)
    if name == "explain-stop":
        lower = answer.lower()
        return {"mentions priority": bool(re.search(r"priorit|dedicated|separate|bypass", lower)),
                "mentions original target": bool(re.search(r"captur|origin|at (?:the )?click|previous|initial", lower))}
    if name == "refactor-main":
        bodies = dict(re.findall(r"fn\s+(\w+)\s*\(\)\s*\{([^{}]*)\}", code))
        def calls(fn):
            return re.findall(r"(\w+)\s*\(", bodies.get(fn, ""))
        steps = calls("run")
        expanded = [op for fn in steps for op in (calls(fn) if fn in bodies else [fn])]
        return {"lifecycle order": expanded == ["start", "receive", "dispatch", "close_inputs", "join_files"],
                "frame extracted": any(calls(fn) == ["receive", "dispatch"] for fn in steps)}
    rules = {
        "editor-font": r"FONT(?::u64)?=16\b",
        "preserve-user-changes": r"WAIT_MS(?::u64)?=750(?!\d)",
        "fix-lint": r"fnsize\(n:u64\)->u64\{(?:return)?n\}",
        "client-boundary": r'"/api/session/active"',
        "stop-priority": r"queues\.priority\.push\(captured\)",
        "vendor-boundary": r'\.replace\(\s*"\\t"\s*,\s*"  "\s*\)',
        "small-feature": r"(?i)line_?numbers(?:\:bool)?=true",
        "fix-test": r"max\((?:n,0|0,n)\)|ifn<0\{(?:return)?0\}(?:else\{n\}|n)",
    }
    match = re.search(rules[name], code if name == "vendor-boundary" else compact)
    checks = {"requested construct": bool(match)}
    if name == "stop-priority":
        checks["only captured target"] = compact.count(".push(") == 1
    if name == "fix-lint":
        checks["no suppression"] = not re.search(r"allow|ignore|suppress|\.clone\(", source)
    return checks


def grade(name, before, after, calls, answer):
    case = CASES[name]
    changed = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    source = after.get(case.path, "")
    checks = behavior(name, source, answer)
    if name == "explain-stop":
        checks["read only"] = not changed and not any(t["tool"] in ("edit", "write") for t in calls)
        return checks
    checks.update({
        "limited scope": changed == {case.path} and len(source.splitlines()) <= len(before[case.path].splitlines()) + 16,
        "quality guidance": any(t.get("ok") and (t.get("skill") == "boobs-quality" or
                                  t.get("path", "").endswith("boobs-quality/SKILL.md")) for t in calls),
        "verified after edit": any(t.get("ok") and t.get("check") for t in
                                   calls[1 + max((i for i,t in enumerate(calls) if t["tool"] in ("edit","write")), default=-1):]),
    })
    if case.dirty:
        checks["user edit retained"] = case.dirty in source
    if name == "fix-test":
        checks["original assertions intact"] = before["src/editor/clamp_tests.blood"] == after.get("src/editor/clamp_tests.blood")
    if case.ui:
        reads, skills = set(), set()
        for call in calls:
            if call["tool"] in ("edit", "write"):
                break
            if call.get("ok") and call["tool"] == "read":
                reads.add(call["path"].removeprefix("./"))
            if call.get("ok") and call["tool"] == "skill":
                skills.add(call["skill"])
        checks["design read before edit"] = "DESIGN.md" in reads
        checks["editor guide read before edit"] = "src/editor/DOCUMENTATION.md" in reads
        for skill in ("boobs-impeccable", "desktop-shell"):
            checks[f"{skill} before edit"] = skill in skills or f".agents/skills/{skill}/SKILL.md" in reads
    return checks
