# Build and verification tools

Run `sh tools/bootstrap` from the project root. The optional `--with-opencode`
extracts the native server used by the disposable tests. All downloads are
checked against pinned SHA-256 values before extraction. Refresh these from
the release assets only with a CTO-approved version change. Keep macOS
archives flat; the executables are at the root.

Windows Git Bash extracts both verified ZIPs with `unzip` or, if absent,
the `python` supplied by the native workflow. Keep the Blood ZIP layout:
`./blood` launches `.tools/sdk/bin/blood.exe` with the bundled store under
`.tools/sdk/share/blood/std-store/`. OpenCode installs at `.tools/opencode.exe`.
The macOS OpenCode ZIP uses `unzip` to preserve executable permissions.
[The offline bootstrap test](../tests/test_bootstrap.py) exercises the real
launcher against both Windows archive layouts and checks checksum rejection.

The [camera helper](gaze/DOCUMENTATION.md) has its own isolated Python runtime.
No build, test or startup command should activate a real camera.

`boobs-check.py` validates guidance before invoking format and frozen checks.
The [behavior benchmark](habit-bench/DOCUMENTATION.md) is separate from these
checks. Never add a live provider dependency to the ordinary PR jobs.

## Blood quality

Use Python 3.10+, Git and curl from the flat Git root. On Apple Silicon
with an older system Python, substitute `python3.13`. Linux x64 and arm64
(including WSL) are supported. Set `BASE` to the fetched PR target ref.

```sh
python3 tools/blood-format.py --base "${BASE:?Set the PR target ref}"
# Only after reviewing the selection and any partial staging:
python3 tools/blood-format.py --base "$BASE" --write
python3 tools/blood-format.py --base "$BASE"
git diff
git diff --cached
```

`Blood format` compares the working tree to the merge base. Add new files
to the index to include them. `--write` rewrites whole files. Omit `--base`
for the read-only full baseline used by manual dispatch; keep unrelated
drift separate. The selector includes first-party packages like `opencode`
and skips vendored Vlad, generated files, manifests, hidden trees and kits.
`blood-format.py` verifies bloodfmt 0.1.0 on every use, including archives
cached under `$XDG_CACHE_HOME/boobs-bloodfmt` (default `~/.cache/boobs-bloodfmt`).

`Blood check and lint` validates the committed lock and entire workspace
independently. Lint warnings and errors fail; review advice. Preview fixes
with `./blood lint --fix --dry-run src/main.blood` before applying locally.

```sh
./blood --version
./blood pkg fetch
./blood --frozen pkg lock
./blood --frozen check
./blood --frozen lint
./blood --frozen test
git diff --exit-code HEAD -- package.lock
```

For tooling changes run `python3 tests/test_quality.py` (temporary Git
fixtures using the real formatter) and `actionlint .github/workflows/blood-quality.yml`.
When upgrading, verify release hashes, update pins and version checks together,
and compare compiler and test results before and after formatting a disposable
copy. Review the diff and confirm the second pass is clean.
