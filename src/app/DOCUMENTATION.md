# Application commands

`state.blood` converts a `Msg` to local state and outbound effects. An editor
tab owns its original revision. An incoming file result must match the
workspace generation before it can change a tab. Saving and refreshing the
diff are independent operations. Never turn `Refresh` into a write.

After UI input, [frame.blood](frame.blood) processes up to 128
[session](../sync/DOCUMENTATION.md), 16 file and 32 gaze events, in that
order. Check the entry mode before retrying subscriptions or requesting a
diff. [dispatch.blood](dispatch.blood) retains failed sends for the next
frame. File jobs stop dispatching at the first failed send to keep their
order. Stop uses a separate queue and the original session ID. Reconcile
and redraw after events or a change of selected composer.

[File actions](file_actions.blood) track one submitted save per path,
including saves still waiting for queue space. A repeated Save while one
is pending does not submit another write; save newer edits after the first
finishes. Quit and tab close wait for the relevant results, then recheck
for unsaved edits. A save conflict or failure cancels that close and keeps
the buffer. Close may open or retarget the dialog but cannot discard a
draft. `DiscardTab` must match the live dialog's captured path and prompt
number, even if the selection changed. Cancel and retargeting invalidate
old confirmations. Overwrite and Reload also require the live conflict's
path and prompt number. Switching tabs dismisses the prompt; a new
observation or draft edit invalidates its previous controls. Overwrite
compares against the observed disk bytes; a newer disk change prompts again.

Reload retains the draft and undo history until the matching read succeeds
for the same still-open tab. Editing (including undo/redo), starting a
save, closing the tab or changing projects revokes that read's authority.
A failed reload reports the error and keeps the draft; stale and duplicate
reload results never fall through to ordinary file opening.

Outside the UI loop, [run](../main.blood) closes the window and cancels
network and gaze tasks. [Shutdown](shutdown.blood) submits the remaining
file work while consuming results, closes the input, then drains the
output to EOF before joining the [disk worker](../workspace/DOCUMENTATION.md).
It does not queue follow-up Git refreshes from late acknowledgments.
Closing the output first can abandon writes; joining alone is not a save
acknowledgment.

Run `./blood --frozen test src/app` for queue, frame, measurement and
save/close coverage. The shutdown regression starts with both channels
full and more saves waiting in the app. Measurement prints `FIRST_TURN` once at
tick 1 and exits at tick 100. Verification returns 3 for rejected startup
input and 4 for an unfinished probe. Otherwise a failed write during
shutdown returns 5, an unopened window returns 2, and a completed run
returns 0.

During verification, a delayed resize notification can restore stale bounds.
Redraw at the requested size and restart the settling interval before taking
either screenshot. A failed capture also leaves the probe unfinished.

Test with unsaved edits and an external file update, switch workspaces while
results are pending, and close during a request. See [view rules](../ui/DOCUMENTATION.md).

Behavior reference: OpenChamber 2.12.1
[`useFileClosing.tsx`](https://github.com/openchamber/openchamber/blob/cc3aa12a9c3dffddcc1dc313845407c6b20800d9/packages/ui/src/components/views/files/view/useFileClosing.tsx)
and [`useFileSaving.tsx`](https://github.com/openchamber/openchamber/blob/cc3aa12a9c3dffddcc1dc313845407c6b20800d9/packages/ui/src/components/views/files/view/useFileSaving.tsx)
([MIT](https://github.com/openchamber/openchamber/blob/cc3aa12a9c3dffddcc1dc313845407c6b20800d9/LICENSE)).
The native implementation uses BOOBS commands and channels, not upstream source.
