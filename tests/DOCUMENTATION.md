# Isolated verification

Both integration drivers use the [isolated fixture](isolated_server.py).
`client_smoke.py` drives the [client](../packages/opencode/DOCUMENTATION.md)
without the window. `native_window.py` uses `boobs.verify.main` against the
same kind of disposable service. It supplies a fresh workspace, scratch HOME,
loopback fake provider and a private one-use link on stdin. The test entry
drives actions through the native loop; it does not test physical input events.

Never point a smoke test at a user's service or project. Restrict captures
to the app renderer and inspect them before sharing. `tools/gaze` tests
are camera-free. CI does not open desktop windows or publish artifacts.
