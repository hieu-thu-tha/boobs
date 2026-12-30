# Vlad engines

`vlad/documents` and `vlad/markdown` are unmodified copies of the two
`packages/` directories in [Vlad at b4e0d19](https://github.com/guiwohl/vlad/tree/b4e0d19a347e70ee3edc21e281ea3607cf9ab841).
Copyright 2026 Guilherme Wohl. See [LICENSE](vlad/LICENSE),
[NOTICE](vlad/NOTICE) and [Markdown origins](vlad/markdown/PORTED.md).
The notice describes upstream Vlad as a whole, including components not shipped here.
The two packages are workspace members; BOOBS adapters belong under `src`.
Compare both directories recursively at upgrades and retain all upstream tests.
The upstream document tests also read `docs/specs/rebasing-cases.txt` from
the workspace root; it comes from the same Vlad commit under the same license.
