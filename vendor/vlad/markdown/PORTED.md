# Ported files

Everything here is Apache 2.0 or MIT. Winc is v0.1.970 (Apache 2.0), folder `crates/winc-preview/src/markdown`. Blood is v0.0.25 (MIT), folder `pkg`.

| Our file | Their file | What changed |
|---|---|---|
| `emoji_names.blood` | Winc `emoji.txt` (gemoji, MIT) | Same names and symbols, packed into one searchable text |
| `character.blood` | Blood `md/flank.blood` | Only the table of symbol ranges; the classification around it is ours |
| `line_break.blood` | Winc `enter.rs`, `paragraph.rs` | Same behaviour for paragraphs, lists, quotes and fences; asks the tree instead of scanning for code |
| `line_prefix.blood`, `renumber.blood`, `nesting.blood` | Winc `enter.rs` | Same markers and numbering; an item moves together with the items below it |
| `erase_mark.blood` | Winc `enter.rs` (`backspace`), `live.rs` (`live_fenced_backspace`) | Same behaviour; fences are found in the tree |
| `table_edit.blood` | Winc `cells.rs` | Same moves between cells; rows and columns are found in the tree, so tables in quotes and lists work |
| `format.blood`, `inline_span.blood` | Winc `format.rs` | Same handling of spaces and of the empty pair at the caret; marks are found in the tree, never by counting characters |
| `word_count.blood` | Winc `words.rs` | Same definition of a word; counts the tree instead of the source |
| `corpus_first_tests.blood`, `corpus_second_tests.blood` | Blood `md` tests | Only the example sources; the expected HTML comes from `md` at test time |

The parser (`scan`, `opening`, `matching`, `node`, `build`, `inline_*`, `emphasis`, `autolink`) follows the CommonMark 0.31.2 and GFM texts and is not a port.
