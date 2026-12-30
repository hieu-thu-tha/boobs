# Message Markdown

`boobs.transcript` owns one message part’s Markdown and its native presentation.
The [app](../DOCUMENTATION.md) owns message identity, ordering, delta deduplication,
list virtualization, scrolling and clipboard commands.

- `parse(text)` creates a `Body` for a snapshot. `append(mut body, delta)` takes
  already decoded UTF-8, in order. `source(body)` borrows the original bytes,
  including line endings. Replace a corrected snapshot with `parse`, not `append`.
- [Vlad](../../vendor/README.md) handles syntax, including unfinished fences.
  `body.blood` inserts at EOF with `Document.replace` and rebuilds cached display
  sections from `BlockChange.first`. A reference definition can change earlier
  links, so `.Changed` invalidates all sections. An unexpected `InvalidRange`
  falls back to parsing the combined source.
- Call `draw(body, mut v, width, copy)` once inside a stable message key. `width`
  is the **content** width in points. `draw.blood` wraps native text and
  measures mixed spans with the current view. Tables use compact text rows;
  HTML, math and diagrams are inert. Links show their label and images their
  alt text. Drawing never follows a URL.
- `copy` constructs a message during drawing; only dispatch should touch the
  clipboard. Its payload is `markdown.code_text`: no fences, LF after each
  parsed line (even in a partial fence), original tabs. Tab expansion and
  visual wrapping affect display only.

From the project root, run `./blood test src/transcript` and `./blood test vendor/vlad/markdown`.
The headless scene tests exercise reflow and activation of independent Copy
buttons before and after appending. In the native app, resize a message with
mixed styles and a long code line, then copy the block and check the pasted text.
