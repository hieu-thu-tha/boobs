# Benchmark boundaries

`run.py` owns clean fixtures, initial dirty snapshots, budgets and comparison.
`session.py` owns the local provider, per-call capability checks and process
cleanup. `cases.py` owns deterministic scoring outside the agent directory.
See [operation](README.md) and [fresh sessions](../../docs/agents/fresh-sessions.md).

`DESIGN.md` is copied and hashed when present. For `editor-font`, the trace
must show successful design and editor guide reads plus both native UI skills
before the first edit or write. Reading a skill's file is an accepted fallback.
This measures discovery and ordering, not visual correctness.

The adapter rejects all but existing fixture reads, edits to existing Blood
files, known skills and the two fixed check commands. No model-generated
code is executed by the check shim. This is a capability filter, not an OS
sandbox: use ephemeral trusted runners. Keep reports out of source control.
