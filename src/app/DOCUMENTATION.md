# Application commands

`state.blood` converts a `Msg` to local state and outbound effects. An editor
tab owns its original revision. An incoming file result must match the
workspace generation before it can change a tab. Saving and refreshing the
diff are independent operations. Never turn `Refresh` into a write.

After UI input, [frame.blood](frame.blood) processes up to 128
[session](../sync/DOCUMENTATION.md), 16 file and 32 gaze events, in that
order. Check the entry mode before retrying subscriptions or requesting a
diff. [dispatch.blood](dispatch.blood) retains failed sends for the next
frame. Stop uses a separate queue and the original session ID. Reconcile
and redraw after events or a change of selected composer.

[run](../main.blood) closes the window and channels, cancels network and
gaze tasks and joins the [disk worker](../workspace/DOCUMENTATION.md) before
releasing the handles. Closing its output can abandon later queued jobs;
joining alone is not a save acknowledgment.

Run `./blood --frozen test src/app` for queue, frame, measurement and
single pending save coverage. Measurement prints `FIRST_TURN` once at
tick 1 and exits at tick 100. Verification returns 3 for rejected startup
input and 4 for an unfinished probe. Otherwise an unopened window returns
2 and a completed run returns 0.

Test with unsaved edits and an external file update, switch workspaces while
results are pending, and close during a request. See [view rules](../ui/DOCUMENTATION.md).
