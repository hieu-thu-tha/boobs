# Session state cases

Trace each input from transport through reduction to the visible row.

- Select Beta immediately after pressing Stop on Alpha. Only Alpha's ID goes
  to interrupt. A repeated click or `interrupted: false` requires reconciliation.
- Drop the stream between prompt acceptance and the first delta. Keep the
  draft recoverable. Reconnect and inspect history; never resubmit on silence.
- Interleave two sessions, repeated equal text, a full snapshot, and a delayed
  terminal event. Deduplicate by event identity and ordering, not text equality.
  Keep message ID distinct from part index. A step abort does not end a turn.
- After changing workspace or server, deliver an old response. It must not
  update the new generation. Preserve partial output, distinguish unavailable
  data from empty success, and show missing usage as unknown.
- Exercise pending requests after reconnect. A missing or stale request must
  never turn into an implicit approval.
