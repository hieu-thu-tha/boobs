# Workspace window

[`window.blood`](window.blood) draws the toolbar, project and session rail on
the left, conversation and fixed composer in the center, and Files and Changes
on the right. It emits `Msg` values to [the action handler](../app/DOCUMENTATION.md).
Keys belong to persistent objects, not incoming deltas. Pairing credentials
go directly from clipboard to the action handler, never into a label or the
settings file.

Keep divider previews out of preferences until release. A resize, navigation
toggle, collapse or expansion cancels a drag. The Sessions button and
Cmd/Ctrl+B restore navigation when expansion has hidden it. When files
occupy more than two tab rows, keep the selected row visible and scroll
the other rows below it. Transfer keyboard focus to the selected tab when
it moves out of the scroll area. Hiding Files cancels editor preedit only.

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
Files and Changes stay reachable when the right pane is hidden. Use the
divider or width buttons to resize it; expanding the editor preserves the
saved split. Find returns to Files. Closing the last file restores the width
controls. Recovery prompts and notice details stay outside the pane.
Run `./blood --frozen test src/ui` and follow the
[native capture procedure](../../.agents/skills/boobs-impeccable/references/native-review.md)
at normal, narrow and minimum widths, including expanded and hidden states.

The layout and fit behavior adapt [OpenChamber 2.12.1](https://github.com/openchamber/openchamber/tree/cc3aa12a9c3dffddcc1dc313845407c6b20800d9/packages/ui/src):
`components/layout/{MainLayout,Sidebar,Header,ContextPanel,ContextPanelRail,ContextSurfacePanes}.tsx`,
`lib/workspace/{zones,zoneFit}.ts` and `lib/surfaces/registry.ts`.
See the upstream [MIT license](OPENCHAMBER-LICENSE) and [Bloodline design](../../DESIGN.md).
