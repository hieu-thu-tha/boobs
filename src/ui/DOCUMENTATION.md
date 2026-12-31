# Workspace window

`window.blood` draws the rail, editor and conversation from `App` and emits
`Msg` values to [the action handler](../app/DOCUMENTATION.md). Keys belong
to persistent objects, not incoming deltas. A control acting on a session
must capture its ID before focus can move. Pairing credentials go directly
from clipboard to the action handler, never into a label or the settings file.
Tab actions identify a file by path. Bind Discard, Overwrite and Reload
to the file and prompt number shown when the action was created.
Use separate ticketed keys for tab and quit confirmations: an old press
must not activate a different Discard button after a redraw.

[Shared controls](chrome.blood) implement the Bloodline shell. Keep the
project basename in the toolbar and a separate leading marker on selected
file and session rows so hover cannot hide selection. Measure the branch,
encoding and gaze status before shortening file notices or connection errors.
**Details** shows both full messages in a scrollable area without dismissing
either one. Activate a message in the status bar to dismiss that message.

The [conversation](conversation.blood) and [panels](panels.blood) emit
[session actions](session_actions.blood) bound to their session and generation.
The title, Archive/Restore, composer actions, rename field and confirmation,
and pending controls have matching target-scoped keys. Opening Rename cancels
any deferred file/quit close just like opening another panel, without
cancelling the save. Drop an already-confirmed request replay before it can
raise the pending status again; keep unrelated requests.
Keep the submitted answer read-only until a matching result arrives, even
when reopening the same project. A failure restores editing for explicit retry.

Verify empty, disconnected, paired, conflict and dirty-close layouts. Use
the [desktop checks](../../.agents/skills/desktop-shell/SKILL.md).
The [native design guide](../../DESIGN.md) defines Bloodline and the approved
conversation-centered workspace. The original implementation still puts the
editor in the center. Keep selection, focus and ownership explicit when
moving a surface; hiding a pane is not permission to discard its state.
