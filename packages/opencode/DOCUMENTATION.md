# Local OpenCode client

This package owns the OpenCode 2.7 wire contract. Keep UI, Git, workspace
state and gaze out of it. The caller supplies the target directory, session
ID and connection generation. Treat server-issued IDs as opaque values.

## Connection and worker lifetime

Start `requests` twice and `stream` once in concurrent tasks, with
`std.sys.Net`, `std.sys.Poll` and `std.sys.Clock` supplied by the host. Each
worker borrows its input queue and the shared, bounded `Channel<Event>`. Keep
Interrupt on a dedicated request queue. The owner closes inputs and output,
cancels/joins workers, then releases the channels. Never wait on the UI thread.

- `Attach` takes `connection.base` as a one-use pairing link or HTTP origin
  with an explicit port and `connection.password`. The allowlist is
  `127.0.0.1`, `localhost` (normalized to IPv4) and `[::1]`. The client resolves
  literals locally, rejects userinfo and unexpected paths, and never redirects.
- Redemption is one unauthenticated JSON GET. Only authenticated `/api/info`
  readiness may retry (up to four attempts for connection failures or 503).
  A 200 response from OpenCode 2 yields a `Reply` containing the normalized
  in-memory connection, including the actual password, and version in `text`.
  Never log or persist a `Request`, pairing link, connection or raw HTTP error.
  A 401 requires fresh credentials. Mutations are never retried automatically.
- Queue that connection on `stream`. `Connected` means the server's SSE
  marker arrived. The reader keeps Blood's `SseParser` across chunks and
  idle timeouts, including split UTF-8. An idle read checks for a queued
  replacement every 250 ms. A replacement closes the previous feed; an empty
  base parks it. Network failure, EOF, malformed frames or 45 seconds without
  traffic emit `Disconnected`. Queue the next target to reconnect.

The event reader owns framing and decoding. The [application](../../src/DOCUMENTATION.md)
owns selection, deduplication, backoff and reconciliation. Every event carries
the originating generation. `event_id` identifies a live event, including
equal text deltas; `seq` is the session's durable sequence, zero if absent.
`StepAborted` never substitutes for `Interrupted`. Live tools carry their call
ID in `request_id`; unlike text they have no wire ordinal. A bounded in-flight
map gives each tool a high `part` slot so its progress and final status update
one card without replacing text. Raw tool arguments and reasoning stay out
of these rows.

## Requests and responses

Successful operations emit zero or more rows followed by one `Reply`. Errors
emit `Error` with safe text and an HTTP status when available. Responses are
capped at 16 MiB; SSE has no whole-stream cap. Failed snapshots are not empty
successes. Requests and replies retain the action and captured session ID.

- `Sessions` filters by absolute `directory`. `Create` takes `directory` and
  a title in `text`. Both emit `Session` rows with title in `text`, plus
  `archived`, optional `model` and `outcome`. `Rename` takes the new title;
  `Archive` and `Restore` patch only that flag. `Active` returns running IDs
  across the server. `Models` uses the location directory and returns `Model`
  rows with name in `text` and `provider/id` in `model`.
- `Messages` starts with the newest page, emitting text rows oldest first.
  Each `Message` has a `role`, `message_id` and independent `part` ordinal.
  Non-text parts still count toward that ordinal. Pass a `Sessions` or
  `Messages` reply's `cursor` back unchanged for the next page.
- An optional `model` sets the model on creation or explicitly switches it
  before `Prompt`. The prompt reply acknowledges queuing only. For
  `Interrupt`, `Reply.status` is 200 if interrupted, 0 if already inactive.
- `Permissions` and `Forms` surface pending IDs and human-readable `text`,
  as do live `permission.asked` and `form.created` events. Supply `request_id`
  only after an explicit decision: `Allow` means once, `Reject` denies, and
  `Answer` accepts a JSON object keyed by field or plain text for a single
  pending string field. A stale or invalid request never authorizes anything.

## Verification

Run the [package and integration checks](README.md). Blood 0.0.28 refuses a
host-wiring `main` inside a workspace dependency. The [fixture](../../tests/client_smoke.py)
builds a temporary root copy of this package with the same HTTP grants, adds
stdio there, and loads [the probe entry](probe_main.blood.in). Its
[driver](probe.blood) receives the private fixture over stdin. It verifies
authentication, rejected and stale approvals, a form reply, concurrent
execution, targeted Stop, live generation replacement, history and repeated
Stop. A nonzero exit identifies the failed driver check. The mock model emits
text only; a provider-driven tool edit is a separate test.

Verify wire shapes against `.refs/opencode/packages/protocol/openapi.json`
and the isolated server. Exercise both split UTF-8 framing and interrupted
history. See [recovery cases](../../.agents/skills/boobs-change-discipline/references/sync-state-invariants.md).
