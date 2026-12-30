#!/usr/bin/env python3
"""Check tracked first-party Blood files. Only --write changes local sources."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import platform
import shlex
import subprocess
import sys
import tarfile
import tempfile

REPO = Path(__file__).resolve().parents[1]
VERSION = "v0.1.0"  # devalade/bloodfmt e16e2ea6ef56e56fd9ff56e848634285d4d7d6ff
DIGEST = {
    "linux-x86_64": "c1b73dc6924ffe1243c97c4887d5ecd8521324f115b7a1100ffb76cf50437f9b",
    "linux-arm64": "ca7800e629536b953ac411f968d172b43bf5cb2e71979b82d1bcf8c4f5baa2be",
    "macos-arm64": "0097d6f033cf6579462ffc5d0ee15610b78cb947a1d940cc835adc85b0e94756",
}
ROOTS = {"src", "packages", "tests", "tools", "apps", "libs"}
EXCLUDE = {"vendor", "third_party", "generated", "node_modules", "target", "build", "dist"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO)


def sources(base):
    if not (REPO / "workspace.blood").is_file():
        raise SystemExit("Missing workspace.blood at the project root.")
    if git("rev-parse", "--show-prefix").strip():
        raise SystemExit("Expected the Blood workspace at the Git root.")
    if base is not None:
        reference = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
        common = git("merge-base", reference.decode(), "HEAD").decode().strip()
        entries = git("diff", "--name-only", "-z", "--no-renames", "--diff-filter=ACMRT", common, "--")
    else:
        entries = git("ls-files", "-z", "--cached")
    for name in entries.split(b"\0"):
        if not name.endswith(b".blood"):
            continue
        rel = Path(os.fsdecode(name))
        if len(rel.parts) > 1 and rel.parts[0] not in ROOTS:
            continue
        if any(part.startswith(".") or part in EXCLUDE for part in rel.parts):
            continue
        if rel.name in {"workspace.blood", "package.blood"} or rel.name.endswith("_generated.blood"):
            continue
        path = REPO / rel
        if path.is_file() and path.resolve() == path:
            yield "./" + rel.as_posix()


def tool(temp):
    system = {"Darwin": "macos", "Linux": "linux"}.get(platform.system())
    arch = {"aarch64": "arm64", "AMD64": "x86_64"}.get(platform.machine(), platform.machine())
    key = f"{system}-{arch}"
    if key not in DIGEST:
        raise SystemExit("Use Linux x64/arm64 (including WSL) or Apple Silicon for the pinned formatter.")
    release = "bloodfmt-" + key
    filename = release + ".tar.gz"
    cache = Path(os.getenv("XDG_CACHE_HOME") or Path.home() / ".cache") / "boobs-bloodfmt" / VERSION
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / filename
    if not archive.exists():
        url = f"https://github.com/devalade/bloodfmt/releases/download/{VERSION}/{filename}"
        data = subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--max-time", "90", url])
        if hashlib.sha256(data).hexdigest() != DIGEST[key]:
            raise SystemExit("Formatter download did not match its pinned SHA-256.")
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as part:
            part.write(data)
        os.replace(part.name, archive)
    # Verify the exact bytes to be executed, including on cache hits.
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST[key]:
        raise SystemExit(f"Invalid cached formatter. Review and remove {archive} before retrying.")
    binary = Path(temp) / "bloodfmt"
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        member = tar.getmember(release + "/bloodfmt")
        if not member.isfile():
            raise SystemExit("Expected a regular file in the formatter archive.")
        binary.write_bytes(tar.extractfile(member).read())
    binary.chmod(0o700)
    return binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Limit to files changed since the merge base with this ref.")
    parser.add_argument("--write", action="store_true", help="Apply formatting locally. Review the diff.")
    args = parser.parse_args()
    if args.write and os.getenv("GITHUB_ACTIONS") == "true":
        parser.error("The PR check is read-only.")
    paths = sorted(set(sources(args.base)))
    if not paths:
        print("No eligible tracked Blood sources in this selection.")
        return 0
    result = 0
    with tempfile.TemporaryDirectory(prefix="boobs-fmt-") as temp:
        cmd = [str(tool(temp))] + ([] if args.write else ["--check"])
        for index in range(0, len(paths), 100):
            code = subprocess.run(cmd + paths[index:index + 100], cwd=REPO).returncode
            if code not in (0, 1) or (args.write and code):
                return 2
            result = max(result, code)
    if result:
        scope = f" --base {shlex.quote(args.base)}" if args.base else ""
        print(f"Review selected files before running python3 tools/blood-format.py{scope} --write",
              file=sys.stderr)
    return result


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(f"{error.cmd[0]} failed with status {error.returncode}.")
