"""Repository quality entry. Python 3.10+. Run from the Git root."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ".agents/skills/boobs-quality/SKILL.md"
GUIDANCE = "tools/boobs-check.py --guidance-only"


def guidance(root):
    def require(file, *terms):
        path = root / file
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"Missing or unsafe {file}")
        text = path.read_text()
        for term in terms:
            if term not in text:
                raise ValueError(f"{file}: missing {term}")
        return text

    start, end = "<!-- BOOBS:quality:start -->", "<!-- BOOBS:quality:end -->"
    def block(path):
        text = require(path, start, end)
        section = text.partition(start)[2].partition(end)[0]
        if text.count(start) != 1 or text.count(end) != 1 or end not in text.partition(start)[2]:
            raise ValueError(f"{path}: expected one managed block")
        for term in (SKILL, "docs/agents/contracts.md", GUIDANCE, "python3 tools/boobs-check.py`"):
            if term not in section:
                raise ValueError(f"{path}: stale {term}")
        return section

    rules = block("AGENTS.md")
    override = root / "AGENTS.override.md"
    if override.exists() and override.read_text().strip() and block(override.name) != rules:
        raise ValueError("Conflicting AGENTS.override.md")
    header = require(SKILL, "tools/boobs-check.py --tests").split("---", 2)
    if len(header) != 3 or header[0] or "name: boobs-quality" not in header[1].splitlines() or "description: Edit" not in header[1]:
        raise ValueError(f"{SKILL}: invalid metadata")
    for folder in (".agents/skills", ".opencode/skills", ".opencode/skill"):
        for file in (root / folder).rglob("SKILL.md"):
            if file != root / SKILL and (file.parent.name == "boobs-quality" or "name: boobs-quality" in file.read_text().splitlines()):
                raise ValueError(f"Duplicate skill: {file}")
    for doc in ("contracts", "fresh-sessions"):
        require(f"docs/agents/{doc}.md", "#")
    require(".github/workflows/boobs-guidance.yml", "name: BOOBS agent guidance", GUIDANCE)
    require(".github/workflows/blood-quality.yml", "name: Blood format", "name: Blood check and lint",
            "tools/blood-format.py", "--frozen check", "--frozen lint")
    for script in ("boobs-check.py", "blood-format.py", "opencode_persistence_smoke.py", "habit-bench/run.py"):
        compile(require("tools/" + script), script, "exec")
    if json.loads(require("blood-lint.json")).get("lexicon") is not True:
        raise ValueError("Enable lexicon in blood-lint.json")
    print("Agent guidance OK")


def run(*cmd):
    subprocess.run(cmd, check=True, cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--guidance-only", action="store_true")
    parser.add_argument("--base")
    parser.add_argument("--tests", action="store_true")
    args = parser.parse_args()
    guidance(ROOT)
    if args.guidance_only:
        return
    base = args.base
    if not base:
        base = next((ref for ref in ("origin/HEAD", "origin/main", "HEAD") if
                     subprocess.run(["git", "rev-parse", "-q", "--verify", ref], cwd=ROOT,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0), None)
    if not base:
        raise ValueError("No Git baseline. Run from a checkout with a commit.")
    print("Formatting against", base, flush=True)
    run("git", "ls-files", "--others", "--exclude-standard", "--", "*.blood")
    run(sys.executable, "tools/blood-format.py", "--base", base)
    run("git", "ls-files", "--error-unmatch", "package.lock")
    lock = ROOT / "package.lock"
    before = lock.read_bytes()
    blood = str(ROOT / "blood") if (ROOT / ".tools/sdk/blood").exists() else "blood"
    if subprocess.check_output([blood, "--version"], text=True).split()[1] != "0.0.28":
        raise ValueError("Expected Blood 0.0.28")
    run(blood, "pkg", "fetch")
    run(blood, "--frozen", "pkg", "lock")
    run(blood, "--frozen", "check")
    run(blood, "--frozen", "lint")
    if args.tests:
        run(blood, "--frozen", "test")
    if before != lock.read_bytes():
        raise ValueError("package.lock changed")
    run("git", "diff", "--exit-code", "--", "package.lock")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, SyntaxError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
