---
name: security-boundaries
description: Change local pairing, request credentials, file saving, tool approvals, camera access or subprocess lifecycle.
---

- Inspect URL validation before constructing auth headers. Reject non-loopback
  hosts, userinfo, redirects and unexpected pairing paths. Keep secrets in
  memory unless a working OS credential store is explicitly integrated.
- Use isolated servers and temporary projects. Verify a rejected permission
  reply and an external file change. Never log request bodies or raw responses.
- Check child ownership and its environment. An attached service outlives the
  UI. Only an explicit opt-in starts camera work. Test worker failure, return
  to Public and editor input with the worker absent. No project data to the
  tracker; no gaze data to the server.
