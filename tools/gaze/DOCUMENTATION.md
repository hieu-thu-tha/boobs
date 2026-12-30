# Optional local EyeTrax worker

The [Blood controller](../../src/gaze/DOCUMENTATION.md) alone launches
`worker.py` after Start. Public and Replay require none of this setup.
The worker uses one explicitly selected camera. Frames, features and the
trained estimator stay in memory. There is no model download, file export
or session API. The estimator and capture are closed on exit.

## Explicit setup for a consenting tester

From the project root, use a trusted local helper folder and **Python 3.12**:

```sh
python3.12 -m venv tools/gaze/.venv
tools/gaze/.venv/bin/python3.12 -m pip install --dry-run -r tools/gaze/requirements.txt
```

The four [direct pins](requirements.txt) resolved on macOS arm64 with
project-local uv 0.9.18 and Python 3.12.12. See the [tested environment](macos-arm64.lock).
Imports, constructor signatures and `uv pip check` passed. EyeTrax 0.4.0 requires
`opencv-python`, while MediaPipe 1.5.0 requires `opencv-contrib-python`;
both ship `cv2` at 4.11.0.86. An import check cannot establish device
compatibility. Recreate the environment instead of uninstalling one over
the other. MediaPipe's [privacy notice](https://pypi.org/project/mediapipe/1.5.0/)
also describes usage metrics; the helper is not an OS network sandbox.

Supply a local [Face Landmarker task asset](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker)
and set these variables **for the app launch**, not in a project file:

```sh
BOOBS_GAZE_HOME="$PWD/tools/gaze" \
EYETRAX_FACE_LANDMARKER_MODEL=/absolute/path/to/face_landmarker.task \
./blood run
```

The controller runs the helper folder's `.venv/bin/python3.12` (Windows:
`.venv\Scripts\python.exe`) with isolated imports and that folder as cwd.
The child environment contains only the model path and, on Windows,
`SystemRoot`. The worker checks the model before importing vision packages
and passes its path explicitly to `GazeEstimator`, bypassing EyeTrax's
download fallback. The release wheel's `gaze.py`, `calibration/nine_point.py`
and `utils/screen.py` match the pinned reference. Do not call the bundled
calibration UI: it uses monitor zero instead of the app content rectangle.

## Protocol and verification

One UTF-8 JSON object per line; envelope `v:1`, `type`, `generation`,
`seq` increasing independently per direction, and `t_ms` Unix milliseconds.
`start` adds `device`; `target` adds the 1-based index. `calibrate`
increments generation. `finish`, `pause` and `stop` carry no extras.
Pause, stop, malformed commands and EOF end the worker. Stdout carries
only `status` (`code`, `target`, `error_milli`) or `sample` (`x`, `y`,
`valid`, `blink`). Invalid points carry two nulls. No raw exceptions or
library output are forwarded.

After each target confirmation allow 250 ms to settle. Ten consecutive
stable vectors complete a target. Blinks, missing or nonfinite features
break the run. Retry after five seconds. Finish fits seven positions and
checks two entire unseen positions (2 and 5). Error is root mean squared
Euclidean distance in normalized content coordinates, in thousandths.

Run `python3.13 -B tools/gaze/test_worker.py -v` from the project root for
setup-free fixtures, including denial, unplug, permission cleanup,
recalibration and missing-model pipes. This does not prove camera access.
For an authorized hardware check, calibrate while two sessions stream,
inspect the error, then unplug or revoke access. Return to Public, verify
process exit and camera release, and confirm typing and manual Stop still
work. Never capture biometric output as evidence.
