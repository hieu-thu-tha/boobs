# Session synchronization

`State` owns a connection generation and project, with one `Session` per server
ID. `receive` is the only entry for [client events](../../packages/opencode/DOCUMENTATION.md).
`requests` and `subscribe` are effects drained by the [native loop](../DOCUMENTATION.md).
Never route a delayed response by the selected index.

Keep drafts, follow mode and pending prompts with their session. A successful
prompt acknowledges queueing. Only a terminal execution event establishes an
outcome. Unknown usage stays empty. Ignore old generations before applying
events, never deduplicate repeated words by string value, and preserve
interrupted output when refreshing history.

Exercise [these recovery cases](../../.agents/skills/boobs-change-discipline/references/sync-state-invariants.md)
when modifying ordering or Stop.
