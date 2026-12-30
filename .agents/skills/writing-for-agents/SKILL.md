---
name: writing-for-agents
description: Create, move or audit AGENTS.md, task skills, package READMEs and local DOCUMENTATION.md when BOOBS changes.
---

Write the fact once, where the next person changing it will look.

- Root `AGENTS.md`: decision authority, universal constraints and discovery.
- `.agents/skills/<task>/SKILL.md`: repeatable work spanning modules. Start its
  description with the action that should trigger it. Link detailed cases in
  `references/` directly from the skill.
- Package `README.md`: entry point, supported use, build and verification.
- Nearest `DOCUMENTATION.md`: who owns the behavior, inputs, outputs, failure
  semantics, non-obvious invariants, tests and links to adjacent owners.
  Split into a child guide when an area has independent rules. Keep the parent
  as a short route to it. Never edit a vendored tree to add BOOBS guidance.

Example: changing Stop during reconnect belongs beside the reducer. Update
the client guide only if the wire behavior changes. Update the shared test
case if a different sequence is required to expose the bug.

Finish with the [audit checklist](references/audit-checklist.md).
