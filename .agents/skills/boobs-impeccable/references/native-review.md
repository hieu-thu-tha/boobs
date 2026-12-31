# Native visual review

Capture the changed build on a machine with a display. Use a disposable
workspace, synthetic content and an app-only capture. Never capture the
desktop, private project files, real prompts, credentials or camera images.

## Two repeatable views

From the project root, use the pinned tools from `sh tools/bootstrap --with-opencode`
and Python 3.10+. The [driver](../../../../tests/native_window.py) writes
relative to its own checkout. Run a private copy to keep tracked evidence
intact. This example is for macOS or Linux; use `python3.13` on this Mac.

```sh
(
    set -eu
    mkdir -p .build
    review=$(mktemp -d "$PWD/.build/review.XXXXXX")
    mkdir "$review/.build" "$review/.tools" "$review/tests"
    cp tests/native_window.py tests/isolated_server.py "$review/tests/"
    ln -s "$PWD/.tools/opencode" "$review/.tools/opencode"
    ./blood build boobs.verify.main --release -o "$review/.build/native-check"
    python3.13 "$review/tests/native_window.py"
    for image in "$review/evidence/streaming.png" "$review/evidence/public.png"; do
        test -s "$image"
        echo "$image"
    done
)
```

**Open both PNGs.** A passing exit code alone cannot tell whether a frame
was saved or whether a button was clipped. Compare the full window first,
then examine type, selection, focus and edges at native resolution. These
are logical window sizes; the backing image can be larger.

- `streaming.png` (1160 × 740 pt): two active sessions, edited source and
  synthetic Replay. Can you tell which session is selected and what Stop
  targets? Check gutter alignment, the composer and both trailing actions.
- `public.png` (1270 × 800 pt): interrupted Alpha, completed Beta and the
  working diff. Check that status, selection and diff signs remain distinct,
  the status bar is visible and the replay point is gone.

## Exercise what changed

These views don't cover arbitrary panels, focus, hover, error states or
physical input. Open the changed surface in the actual app with isolated
preferences. Capture that state too using the app's native screenshot
facility or a single-window capture. Check a long label, keyboard traversal,
resize and the primary action. Test IME or clipboard behavior if affected.
Compare before/after at the same size when fixing a rendering bug.

Report the build, views inspected, concrete findings, fixes and remaining
unverified states. Keep temporary captures local unless explicitly requested.
