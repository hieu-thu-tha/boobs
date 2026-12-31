# Native workspace

Start with the [window](ui/DOCUMENTATION.md) and [commands](app/DOCUMENTATION.md).
The [editor](editor/DOCUMENTATION.md) owns buffers; [workspace](workspace/DOCUMENTATION.md)
owns disk and Git. [Synchronization](sync/DOCUMENTATION.md) routes session
updates to the [transcript](transcript/DOCUMENTATION.md). The remaining
boundaries are [settings](settings/DOCUMENTATION.md) and [gaze](gaze/DOCUMENTATION.md).

[`boobs.run`](main.blood) owns the window and worker lifetimes for interactive,
verification and measurement runs. UI callbacks
dispatch actions and display state. Keep HTTP, Git, camera work and waiting
for workers outside rendering. Drain bounded event queues in batches.

The [client](../packages/opencode/DOCUMENTATION.md) issues requests; the app
owns selection, drafts, per-session state and reconciliation. Preserve the
session ID captured by an action even when focus changes before delivery.
Keep credentials separate from preferences. Start in Public every launch.

Blood 0.0.28 rejects inline assembly pulled in by the Windows desktop
package's `<wchar.h>` include. [The app manifest](package.blood) pins only
`ui.desktop` to [Blood's Windows fix](https://github.com/anomalyco/blood/pull/13413).
When the pinned toolchain includes that fix, switch this dependency back to
`.Blood`, regenerate `package.lock` with `./blood pkg lock`, and verify the
native Windows tests and release build.

For integration proof, edit a disposable Git file while two sessions stream,
interrupt only Alpha, switch to Beta, and reopen both histories. Simulate an
external edit before saving. Repeat without the gaze helper installed.
