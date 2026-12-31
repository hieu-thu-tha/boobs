# BOOBS

Native Blood workspace for editing a Git project and driving a local OpenCode
service. Public mode is the default. The application runs without Python.

## Run

From the project root on Apple Silicon macOS 15+ with Xcode Command Line Tools:

```sh
sh tools/bootstrap
./blood build boobs.main --release -o .build/BOOBS
.build/BOOBS
```

If the release binary is already present, only the last line is needed.
For development with Blood on your `PATH`, run `blood run boobs.main`.
Optionally pass an absolute project directory as the first argument.
Run `./blood --version` from the project root. The `./` selects the local
launcher even when `blood` isn't on your shell's `PATH`. It uses the
project-local 0.0.28 compiler and lets Blood manage its
per-workspace cache outside the checkout. An explicit `BLOOD_DB` still works.

1. Choose a project or press Cmd/Ctrl+O and enter an absolute path.
   Cmd/Ctrl+B toggles project and session navigation. Use **Files** on the
   right to edit a file. Cmd/Ctrl+S saves, Cmd/Ctrl+F finds. Drag the divider,
   expand the editor or hide the pane. **Changes** shows Git status and a
   working-tree preview.
2. For a local service, run `opencode pair` privately. Copy the one-use URL.
   Click **Offline → Paste link & connect**. For manual attachment type a
   loopback HTTP origin with port, copy the password and use **Paste password
   & connect**. Credentials stay in process memory. Pair again after restart.
3. Press Cmd/Ctrl+N to name a session. Type a prompt and use **Send** or
   Cmd/Ctrl+Enter. Enter adds a line. Open a second session while the first
   runs. Select the intended session before pressing **Stop**. Click its title
   to rename it. Open the model control and select **Next model** to cycle.
4. For camera-free diagnostics, click **Public → Replay**, then **Public** to
   turn it off. [Camera setup](tools/gaze/DOCUMENTATION.md) is separate.

## Quality and agent behavior

Run `python3 tools/boobs-check.py --tests` at the Git root with Python 3.10+
(`python3.13` on this Mac). Use `--base <target-ref>` for committed PR changes.
Review the selection before `python3 tools/blood-format.py --base <target-ref> --write`.
For instruction-only edits run `python3 tools/boobs-check.py --guidance-only`.

For isolated tests run `sh tools/bootstrap --with-opencode`, then
`python3 tests/client_smoke.py` or `python3 tools/habit-bench/run.py --mock`.
See [Habit Bench](tools/habit-bench/README.md) for cases, reports and CI.

## Architecture

```mermaid
flowchart LR
  UI[Native window] --> A[App commands]
  A --> Q[Request and Stop queues]
  Q --> C[Blood OpenCode client]
  C <-->|Authenticated HTTP and SSE| S[Stock OpenCode]
  C --> R[Session reducer]
  R --> UI
  A --> W[File and Git worker]
  W --> UI
  A --> G[Gaze controller]
  G <-->|Local pipes after opt-in| H[EyeTrax]
  G -->|Diagnostics only| UI
```

OpenChamber's sidebar, chat actions, event router and recovery responsibilities
map to [views](src/ui/DOCUMENTATION.md), [actions](src/app/DOCUMENTATION.md),
[wire client](packages/opencode/DOCUMENTATION.md) and [reducer](src/sync/DOCUMENTATION.md).
Settings and Git are [host adapters](src/workspace/DOCUMENTATION.md). The
attached server owns execution and history. [Vlad](vendor/README.md) supplies
the document and incremental Markdown engines. See [verification](evidence/README.md)
for evidence, commands and gaps, and [agent guidance](AGENTS.md) before changes.
