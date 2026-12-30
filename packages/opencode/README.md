# Blood client for OpenCode 2

The `opencode` package has no UI dependency. See the
[wire contract](DOCUMENTATION.md) and [probe](probe.blood) for worker
lifetimes, connection flow and request examples. From the project root run
`./blood test packages/opencode --engine native`, then
`python3.13 tests/client_smoke.py --opencode .tools/opencode`.
