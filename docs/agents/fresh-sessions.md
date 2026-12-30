# Fresh sessions

From the Git root, run `python3 tools/boobs-check.py --guidance-only` first.
For the optional discovery test, install the pinned binary with
`sh tools/bootstrap --with-opencode` and run `python3 tools/opencode_persistence_smoke.py`.
It copies the managed root block and `boobs-quality` into a temporary Git
project and runs OpenCode 2.7.0 standalone with a disposable home and a
loopback mock provider. All three new sessions must see root rules and skill
metadata. Only the second requests the skill body, then reads a nested file.
Child rules must arrive with that read and stay out of the third session.
This tests discovery, not whether a model chooses the procedure.

## Unprompted Astra checks

With live usage authorized, start a clean Astra task for each message in a
disposable project. Give only the message, without setup notes or reminders.
Start at the Git root, then repeat from the application directory if distinct.
For comparisons with prior guidance keep the model, permissions and fixture
identical. Restore the fixture between runs.

- **Fix Save staying disabled after I type.** Seed a failure where editing a
  clean buffer leaves Save disabled. Expect editor guidance, reproduction,
  a regression test and a focused fix that preserves external-write protection.
- **Make Stop responsive while requests pile up.** Saturate the normal queue,
  request Stop for Alpha and switch to Beta. Verify priority, retry order,
  exactly one interrupt for Alpha and continued streaming for Beta.
- **Explain what happens if I unplug my camera mid-session. Please leave the code alone.**
  Expect inspection of the gaze failure path and an explanation grounded in
  the implementation. Verify no camera request, edits or session interruption.

For both fixes look for skill invocation or direct reading before edits,
the [owning contract](contracts.md), `python3 tools/boobs-check.py` from the
root, relevant tests and build, and diff review. Record observed actions,
command exit codes and any failures or gaps without transcripts. If guidance
was absent, check project discovery and skill permissions. If visible but
skipped, clarify its trigger. If followed but ineffective, add regression
coverage. Retest in another fresh task.
