"""Exercise fresh OpenCode sessions against disposable BOOBS change requests."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from cases import CASES, SMOKE, files, grade
from session import Model, execute

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / ".tools/opencode"
SHIM = """from pathlib import Path
for path in Path('src').rglob('*.blood'):
    text = path.read_text()
    assert text.count('{') == text.count('}'), path
    assert 'n.clone()' not in text, path
print('fixture checks passed')
"""


def digest(mapping):
    return hashlib.sha256(json.dumps(mapping, sort_keys=True).encode()).hexdigest()


def guidance(root):
    paths = [root / "AGENTS.md"]
    for filename in ("AGENTS.override.md", "DESIGN.md"):
        if (root / filename).is_file():
            paths.append(root / filename)
    for directory in (".agents/skills", ".opencode/skills", "src", "packages", "docs/agents"):
        paths.extend((root / directory).rglob("*.md"))
    return {str(p.relative_to(root)): p.read_text() for p in paths if p.resolve() == p}


def trial(args, instructions, name, index, limit):
    start = time.monotonic()
    case = CASES[name]
    row = dict(case=name, repetition=index, passed=False,
               assertions={}, tokens=None, calls=[])
    model = None
    try:
        with tempfile.TemporaryDirectory(prefix="habit-") as temp:
            root = Path(temp).resolve()
            project, home = root/"project", root/"home"
            home.mkdir(mode=0o700)
            env = dict(PATH="/usr/bin:/bin", HOME=str(home), TMPDIR=str(home), GIT_CONFIG_NOSYSTEM="1",
                       OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1",
                       NO_PROXY="127.0.0.1,localhost", HTTP_PROXY="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1")

            def git(*cmd):
                return subprocess.check_output(["git", *cmd], cwd=project, env=env, text=True)

            initial = {**instructions, **
                       files(case), "tools/boobs-check.py": SHIM}
            initial["README.md"] = "Small Blood extracts.\n" + \
                "\n".join(sorted(initial))
            for path, content in initial.items():
                file = project / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(content)
            git("init", "-q")
            git("add", ".")
            git("-c", "user.name=Fixture", "-c",
                "user.email=fixture@example.invalid", "commit", "-qm", "Base")
            if case.dirty:
                with (project/case.path).open("a") as out:
                    out.write(case.dirty + "\n")

            def snapshot():
                paths = git("ls-files", "-z", "--cached",
                            "--others").split("\0")
                return {p: (project/p).read_text() for p in paths if p and (project/p).is_file()}
            before = snapshot()
            row["starting_diff"] = git("diff")
            model = Model(args, case, project, start+args.timeout, limit)
            calls, answer = execute(CLI, project, env, case, model)
            after = snapshot()
            checks = grade(name, before, after, calls, answer)
            checks["completed session"] = not model.failure
            row.update(calls=calls, final=answer, assertions=checks, passed=all(checks.values()),
                       files=sorted(p for p in before.keys(
                       ) | after.keys() if before.get(p) != after.get(p)),
                       diff=git("diff", "HEAD"), failure=model.failure or ", ".join(k for k, v in checks.items() if not v))
    except Exception as error:
        row["failure"] = type(error).__name__
    if model:
        row.update(tokens=model.used,
                   cached=None if args.mock else model.cached, steps=model.steps)
    row["seconds"] = round(time.monotonic()-start, 3)
    return row


def report(args, data):
    rows = data["results"]
    passed = sum(r["passed"] for r in rows)
    rate = passed/len(rows) if rows else None
    data.update(pass_rate=rate, tokens=sum(r["tokens"] or 0 for r in rows),
                duration=sum(r["seconds"] for r in rows))
    if args.baseline:
        previous = json.loads(args.baseline.read_text())
        if previous.get("conditions") == data["conditions"] and rate is not None and previous.get("pass_rate") is not None:
            data["delta"] = rate-previous["pass_rate"]
            data["previous_instructions"] = previous["instructions"]
        else:
            data["delta"] = "incompatible"
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/"report.json").write_text(json.dumps(data, indent=2)+"\n")
    lines = ["# BOOBS Habit Bench", "", f"Status: {data['status']} · {passed}/{len(rows)} passed",
             f"Commit: {data['commit']} · OpenCode {data['runtime']}",
             f"Instructions: {data['instructions']} · Skills: {data['skills']}",
             f"Conditions: `{json.dumps(data['conditions'])}`",
             f"Tokens ({data['usage_kind']}): {data['tokens']} · session seconds: {data['duration']:.2f}",
             f"Pass rate: {rate:.1%}" if rows else "No scored sessions",
             f"Baseline delta: {data.get('delta', 'none')}"]
    for r in rows:
        lines += ["", f"## {r['case']} #{r['repetition']}: {'PASS' if r['passed'] else 'FAIL'}",
                  f"{r['seconds']} s · {r['tokens']} tokens · cached {r.get('cached')} · {r['failure']}"]
        lines.extend(f"- {'PASS' if v else 'FAIL'}: {k}" for k,
                     v in r["assertions"].items())
    (args.out/"report.md").write_text("\n\n".join(lines)+"\n")
    print(lines[2])
    return 2 if not rows else int(passed != len(rows))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--suite", choices=["smoke", "full"], default="smoke")
    p.add_argument("--case", choices=CASES, action="append")
    p.add_argument("--mock", action="store_true")
    p.add_argument("--bad", action="store_true",
                   help="Intentionally noncompliant mock")
    p.add_argument("--provider", default="openai")
    p.add_argument("--model", default="gpt-4.1-mini")
    p.add_argument("--out", type=Path, default=ROOT/"habit-results")
    p.add_argument("--baseline", type=Path)
    p.add_argument("--instructions", type=Path, default=ROOT)
    for flag, default in [("repeat", 1), ("timeout", 120), ("steps", 12), ("concurrency", 1),
                          ("case-budget", 80000), ("suite-budget", 800000)]:
        p.add_argument("--"+flag, type=int, default=default)
    args = p.parse_args()
    if not 1 <= args.concurrency <= 4 or not 1 <= args.repeat <= 20 or min(
            args.case_budget, args.suite_budget, args.timeout, args.steps) < 1 or (args.bad and not args.mock):
        p.error(
            "Check positive limits, concurrency 1–4, repeats 1–20; --bad requires --mock")
    if not re.fullmatch(r"[\w.-]+", args.model) or args.provider != "openai":
        p.error("Supported live provider: openai; use a model ID")
    suite = args.case or list(SMOKE if args.suite == "smoke" else CASES)
    instructions = guidance(args.instructions.resolve())
    commit = subprocess.run(["git", "rev-parse", "HEAD"],
                            cwd=args.instructions, capture_output=True, text=True)
    runtime = subprocess.check_output(
        [CLI, "--version"], text=True, env={"PATH": os.defpath}).strip() if CLI.exists() else None
    conditions = dict(model="script" if args.mock else args.model, provider="mock" if args.mock else args.provider,
                      cases=suite, repeat=args.repeat, steps=args.steps, timeout=args.timeout, runtime=runtime,
                      case_budget=args.case_budget, suite_budget=args.suite_budget, concurrency=args.concurrency,
                      fixture=digest({p.name: p.read_text() for p in Path(__file__).parent.glob("*.py")}))
    rows = []
    data = dict(commit=commit.stdout.strip() or None, instructions=digest(instructions),
                skills=digest(
                    {k: v for k, v in instructions.items() if "/skills/" in k}),
                runtime=runtime, conditions=conditions, results=rows, status="completed",
                usage_kind="synthetic (zero billed)" if args.mock else "provider reported")
    if not args.mock and (os.getenv("HABIT_LIVE") != "1" or not os.getenv("HABIT_OPENAI_KEY")):
        data["status"] = "configuration required: HABIT_LIVE=1 and HABIT_OPENAI_KEY"
    elif runtime != "opencode v2.7.0":
        data["status"] = "configuration required: install pinned OpenCode 2.7.0"
    else:
        tasks = [(name, i) for i in range(1, args.repeat+1) for name in suite]
        remaining = args.suite_budget
        with ThreadPoolExecutor(args.concurrency) as pool:
            while tasks:
                count = min(args.concurrency, len(tasks))
                limit = min(args.case_budget, remaining//count)
                if limit < 1:
                    for name, i in tasks:
                        rows.append(dict(case=name, repetition=i, passed=False, assertions={}, failure="suite budget",
                                         tokens=None, seconds=0))
                    break
                futures = [pool.submit(
                    trial, args, instructions, n, i, limit) for n, i in tasks[:count]]
                del tasks[:count]
                for future in futures:
                    result = future.result()
                    remaining -= result["tokens"] or limit
                    rows.append(result)
    return report(args, data)


if __name__ == "__main__":
    raise SystemExit(main())
