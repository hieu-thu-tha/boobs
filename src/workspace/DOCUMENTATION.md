# Local workspace worker

[`boobs.workspace.worker`](worker.blood) borrows a pair of bounded channels
from the [application](../DOCUMENTATION.md) and handles one request at a time.
Provide `std.sys.SystemFs`, `std.sys.SystemProcess`, `std.sys.Env.Snapshot`
and `std.tasks.PoolTasks` around the task scope. Blood 0.0.28 rejects
`std.sys.SystemEnv` across a fork. Close input once all work has been
submitted. Read results until the worker closes output; only then join and
release the channels. Closing the worker's output early can abandon writes.
The caller ignores events from old generations.

Send absolute `root` and `path`. Each result echoes its action and generation;
empty `List` and `Diff` paths default to the root. `error` is safe for display.
A conflict reload is a `Read` with a caller-supplied `reload` ticket echoed
even on failure. An ordinary read has no ticket.

- `List` returns a single directory, folders first. `.git`, links and special
  files are omitted. [Files](files.blood) checks containment on resolved paths.
- `Read` and `Save` support regular UTF-8 files up to 2 MiB without NUL.
  Pass the exact last read/saved bytes as `original`, including any BOM,
  CRLF and final newline. On mismatch `conflict` is true and `text` holds
  the latest disk bytes. Keep the buffer dirty. The app's explicit overwrite
  uses those bytes as `original` in a new guarded request, not `force`.
  Missing or unreadable files still fail. A successful atomic save echoes
  the submitted `text`. Comparison and publication are separate operations,
  so they cannot exclude a simultaneous writer.
- `Diff` runs [Git](git.blood) by argument vector, without a shell or optional
  index writes. `status` is porcelain v1 without the branch header, `branch`
  is separate, and `text` includes tracked changes against HEAD and patches
  for nonignored untracked files. Before the first commit, staged additions
  and subsequent edits appear separately. Limits: 3 seconds per command,
  256 KiB status, 1 MiB patch budget and 24 untracked entries. A preview
  warning preserves the available status. Refresh after saves and tool edits.
- `Preferences` sends only `prefs` to [settings](../settings/DOCUMENTATION.md).

From the project root, run `./blood test src/workspace`. The tests exercise a real
task scope, a disposable external edit and Git repository, and a virtual
filesystem for missing files, binary input and symlink escapes.
