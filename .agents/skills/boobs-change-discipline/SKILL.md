---
name: boobs-change-discipline
description: Implement or verify a BOOBS change, trace ownership, choose meaningful checks, and keep shared contracts consistent.
---

1. Start at the user action or failing example. Find the owner and the nearest
   module guide. Trace effects back to the state the user sees. Check existing
   work before editing. Raise unresolved choices with the CTO.
2. Check the pinned toolchain and API rather than assuming a newer example
   applies. From the project root, use `./blood --version`, `./blood guide <topic>` and
   `./blood show <symbol>`. Keep upstream source read-only.
3. Exercise the boundary that changed. For events, boot, switching or reconnect,
   use [session state cases](references/sync-state-invariants.md). For desktop
   changes test the native window as well as state. For disk writes use a
   disposable folder and simulate an external edit before saving.
4. Run `./blood check`, `./blood test`, `./blood lint` and the affected binary
   build from the workspace. Inspect each exit status. Distinguish fixture,
   headless, native, and real-provider evidence.
5. Search for the old contract in guides, skills, tests and callers. Fix stale
   guidance alongside the implementation. Use the
   [audit checklist](../writing-for-agents/references/audit-checklist.md).
