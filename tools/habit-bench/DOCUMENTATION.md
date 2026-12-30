# Benchmark boundaries

`run.py` owns clean fixtures, initial dirty snapshots, budgets and comparison.
`session.py` owns the local provider, per-call capability checks and process
cleanup. `cases.py` owns deterministic scoring outside the agent directory.
See [operation](README.md) and [fresh sessions](../../docs/agents/fresh-sessions.md).

The adapter rejects all but existing fixture reads, edits to existing Blood
files, known skills and the two fixed check commands. No model-generated
code is executed by the check shim. This is a capability filter, not an OS
sandbox: use ephemeral trusted runners. Keep reports out of source control.
