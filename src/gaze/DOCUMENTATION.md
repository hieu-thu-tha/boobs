# Gaze diagnostics

`boobs.gaze` owns source selection, the child lifetime, protocol checks and
latest diagnostic snapshot. The [app](../DOCUMENTATION.md) owns drawing and
user actions. No project, editor, network or session types cross this API.

## Window integration

- Start every launch with `State {}` (Public). In `main`'s existing task
  scope, run `fork { provide { std.sys.Env.Snapshot } { boobs.gaze.worker(input, output) } }`.
  The outer scope provides Clock, Fs and Process. Blood 0.0.28 rejects a
  fork reaching the live `SystemEnv` binding. Both channels are borrowed.
- Use a bounded command channel and a dedicated snapshot channel (capacity
  one suffices). Keep unsent commands for retry, particularly Off. Drain
  with `try_recv` and call `boobs.gaze.apply(mut state, event)`. Close
  input before joining outside the render loop; release both handles.
- Increment `generation` and reset the UI's point on Off, Replay, Start and
  Calibrate. Queue commands with that generation. Never persist the source,
  point or calibration. Only an explicit Start selects the local worker.
  Use the chosen numeric device (0–99); do not enumerate. Pause releases
  the camera too. Starting again needs a fresh opt-in.
- Debug command: `.Replay` loops 64 synthetic points at 10 Hz, including
  blink and loss, through the same decoder and `apply` as live data. Render
  a cursor only if `valid`. Left/right zones end at 40% and start at 60%
  of content width. `live` means camera active, never replay.
- Calibrate after a display, geometry or DPI change; stop on device change.
  Keep manual recalibration available for moves the compositor cannot report.
  Draw `state.target` (1–9, row-major, top-left origin) at 10%, 50%, 90%
  of **content** width and height. Target confirms that current number;
  do not increment it locally. Wait for the next number or retry. Zero
  hides the target. Send Finish when prompted; held-out RMSE stays in
  `status`. Target and Finish keep the calibration generation.

## Failure and verification

`protocol.blood` checks version, shape, finite coordinates, increasing
sequence and generation. It rejects time reversal, samples over 500 ms
old and timestamps over 100 ms ahead. Invalid samples clear the cursor.
`local.blood` limits lines to 1 KiB, polls at 15 ms, and allows 20 seconds
for setup and 3 seconds of silence thereafter. On stop, close or failure,
send a terminal command, close stdin and allow 250 ms before aborting and
reaping only the owned child. No automatic restart.

From the project root, `./blood test src/gaze` needs no camera or Python. To
also exercise actual pipes, failure and a hung child without a model:

```sh
BOOBS_GAZE_TEST_PYTHON="$(command -v python3.13)" ./blood test src/gaze --engine native
python3.13 -B tools/gaze/test_worker.py -v
```

The [worker guide](../../tools/gaze/DOCUMENTATION.md) covers setup, wire
fields and the separate consent-required hardware check.
