# Local workspace worker

[`boobs.workspace.worker`](worker.blood) borrows a pair of bounded channels
from the [application](../DOCUMENTATION.md) and handles one request at a time.
Provide `std.sys.SystemFs`, `std.sys.SystemProcess`, `std.sys.Env.Snapshot`
and `std.tasks.PoolTasks` around the task scope. Blood 0.0.28 rejects
`std.sys.SystemEnv` across a fork. Close input to drain queued work. Drain
or close output before joining; closing it can abandon queued requests.
The caller releases both channels and ignores events from old generations.

Send absolute `root` and `path`. Each result echoes its action and generation;
empty `List` and `Diff` paths default to the root. `error` is safe for display.

- `List` returns a single directory, folders first. `.git`, links and special
  files are omitted. [Files](files.blood) checks containment on resolved paths.
- `Read` and `Save` support regular UTF-8 files up to 2 MiB without NUL.
  Pass the exact last read/saved bytes as `original`, including any BOM,
  CRLF and final newline. On mismatch `conflict` is true and `text` holds
  the latest disk bytes. Keep the buffer dirty. Only an explicit overwrite
  may set `force`; missing or unreadable files still fail. A successful
  atomic save echoes the submitted `text`. Comparison and publication are
  separate operations, so they cannot exclude a simultaneous writer.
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
