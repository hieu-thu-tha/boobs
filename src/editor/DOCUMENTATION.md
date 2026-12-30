# Native file editor

`boobs.editor` owns one `Buffer` per file tab. [Vlad documents](../../vendor/README.md)
owns its UTF-8 text, byte selection, edit history and disk fingerprints. Keep
the buffer alive when switching tabs. The [application](../DOCUMENTATION.md)
owns tab choice, Find and Save commands, and conflict decisions.

## Input and painting

In a fill-sized column call `boobs.editor.draw(buffer, mut v, size) { move e => .Edit(move e) }`.
The input surface is keyed by `buffer.path`. Forward the event to the same
buffer with `boobs.editor.input(mut buffer, e, host)` under `ui.WindowHost`.
Use the runner's current window handle for `host`; omitted or zero selects
a buffer-local clipboard for headless use. A failed native clipboard write
must not delete a cut selection.

`prompt` reuses the multiline input surface without a gutter. Plain Enter
inserts a newline. Cmd/Ctrl+Enter is routed only by this surface and checks
for marked text before submission. A file-editor shortcut cannot send chat.

[Drawing](draw.blood) paints a clipped, unwrapped viewport of numbered
monospace rows. The handler converts point distances and the pane extent
to measured editor cells before dispatch. [Input](input.blood) uses those
cells for hit testing, scrolling and vertical column retention, and Vlad
positions for edits. A tab displays as four spaces but stays one byte.
Preedit is visual only; commit replaces the selection. Blur cancels preedit.
Shift extends selection, double-click selects a word, and triple-click or
the gutter selects a line. `find` selects the next literal match, wrapping
at the end. Unhandled shortcuts pass through to the parent.

## Disk handoff

Pass `open_file(path, raw)` the exact UTF-8 read result. Submit `contents(b)`
and `b.original` to the [workspace worker](../workspace/DOCUMENTATION.md).
`contents` retains the BOM and untouched line endings; inserted newlines
follow the file's first line ending. Only acknowledge a successful write
with `saved(mut b, raw)` using the submitted bytes. A late acknowledgment
updates the comparison baseline while retaining newer edits and undo history.
`dirty` compares against that baseline on edits, not on each draw.

`disk_changed(mut b, raw)` accepts an external observation. A clean buffer
can reload with history. A `true` result means keep the draft and let
the user decide. No editor function writes a file or authorizes overwrite.

## Verification

From the project root run `./blood test src/editor` and `./blood lint src/editor`.
[Tests](editor_tests.blood) exercise save races, conflicts, mixed line
endings, graphemes, IME, clipboard, pointer selection, scroll and a headless
scene at two widths. For a live check use a disposable file, compose text,
cut/paste through another app, resize, scroll to a long line, and verify
that an external edit before Save requires a decision.
