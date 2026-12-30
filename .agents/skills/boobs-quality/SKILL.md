---
name: boobs-quality
description: Edit or review BOOBS Blood sources, worker queues, OpenCode sessions, editor buffers, gaze, manifests, tests, lint rules or GitHub Actions. Use before a code change and again to verify it.
---

1. Read the [contracts](../../../docs/agents/contracts.md) and nearest module guide.
   Inspect Git status and both diffs. Reproduce a failure before fixing it.
   Questions and reviews alone do not authorize edits.
2. Follow [change discipline](../boobs-change-discipline/SKILL.md). Use `blood guide list`
   and `blood show --sig SYMBOL` to verify APIs. Make minimal changes, preserving
   pending work, explicit ownership, worker lifetime and public behavior.
3. Add regression coverage. Update only the owning contract. Preview lint fixes;
   never disable lint, edit vendor code or weaken tests to pass.
4. From the root run `python3 tools/boobs-check.py --tests` and build the affected
   binary. Review formatting drift before `python3 tools/blood-format.py --base REF --write`.
   Inspect staged, unstaged and untracked changes and report evidence and gaps.
