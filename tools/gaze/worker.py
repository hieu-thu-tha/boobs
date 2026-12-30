"""Private, one-camera EyeTrax worker. Only a validated start opens resources."""

import io
import json
import math
import os
import queue
import sys
import threading
import time
from contextlib import ExitStack
from importlib import metadata
from pathlib import Path


AXIS = (0.1, 0.5, 0.9)
POINTS = [(x, y) for y in AXIS for x in AXIS]
HELD_OUT = {2, 5}  # Entire positions, not adjacent frames from the training set.
SAMPLES = 10
COMMANDS = {"start", "calibrate", "target", "finish", "pause", "stop"}


class Unavailable(Exception):
    """The argument is a fixed status code, never text from another library."""


def open_local(device, resources):
    path = Path(os.environ.get("EYETRAX_FACE_LANDMARKER_MODEL", ""))
    if not path.is_absolute() or not path.is_file():
        raise Unavailable("model")
    if sys.version_info[:2] != (3, 12):
        raise Unavailable("setup")
    try:
        for pin in Path(__file__).with_name("requirements.txt").read_text().splitlines():
            name, version = pin.split("==")
            if metadata.version(name) != version:
                raise Unavailable("setup")
        import cv2
        from eyetrax import GazeEstimator
    except ImportError:
        raise Unavailable("setup") from None
    if cv2.__version__ != "4.11.0":
        raise Unavailable("setup")

    # Never let EyeTrax look for (or download) its default task asset.
    estimator = GazeEstimator(face_landmarker_model=str(path))
    resources.callback(estimator.close)
    camera = cv2.VideoCapture(device)
    resources.callback(camera.release)
    if not camera.isOpened():
        # OpenCV commonly reports denial and a missing device identically.
        raise Unavailable("camera")
    return camera, estimator


def unique_object(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def command(line):
    if len(line) > 1024 or not line.endswith(b"\n"):
        raise ValueError
    data = json.loads(line.decode("utf-8"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or data.get("type") not in COMMANDS:
        raise ValueError
    fields = {"v", "seq", "t_ms", "generation"}
    if data["type"] == "start":
        fields.add("device")
    if data["type"] == "target":
        fields.add("target")
    if data.keys() != fields | {"type"}:
        raise ValueError
    if any(type(data[k]) is not int or not 0 <= data[k] < 2**64 for k in fields):
        raise ValueError
    if data["v"] != 1 or not data["seq"] or data.get("device", 0) > 99:
        raise ValueError
    if not 1 <= data.get("target", 1) <= 9:
        raise ValueError
    return data


def read_commands(source, inbox):
    try:
        while line := source.readline(1025):
            msg = command(line)
            inbox.put(msg)
            if msg["type"] in ("pause", "stop"):
                break
    except (OSError, ValueError, TypeError, RecursionError):
        pass  # Malformed input, broken pipe and EOF all close the camera.
    finally:
        inbox.put(None)


class Output:
    def __init__(self, sink, generation):
        self.sink = sink
        self.generation = generation
        self.seq = 0

    def send(self, kind, t_ms=None, **payload):
        self.seq += 1
        message = dict(v=1, type=kind, seq=self.seq, generation=self.generation,
                       t_ms=time.time_ns() // 1_000_000 if t_ms is None else t_ms, **payload)
        self.sink.write(json.dumps(message, allow_nan=False, separators=(",", ":")) + "\n")
        self.sink.flush()


class Tracker:
    def __init__(self, estimator, output):
        self.estimator = estimator
        self.output = output
        self.groups = []
        self.window = []
        self.status("ready")

    def status(self, code, error=0):
        self.code = code
        self.next_heartbeat = time.monotonic() + 0.4
        target = len(self.groups) + 1 if code in ("target", "collect", "retry") else 0
        self.output.send("status", code=code, target=target, error_milli=error)

    def handle(self, msg, now):
        kind = msg["type"]
        generation = msg["generation"]
        if kind == "calibrate" and generation > self.output.generation:
            self.output.generation = generation
            self.groups.clear()
            self.window.clear()
            self.status("target")
        elif generation == self.output.generation:
            if kind == "target" and self.code in ("target", "retry"):
                if msg["target"] == len(self.groups) + 1:
                    self.started = now
                    self.status("collect")
            elif kind == "finish" and self.code == "finish":
                self.fit()

    def fit(self):
        train, targets, check, expected = [], [], [], []
        for index, group in enumerate(self.groups, 1):
            xs, ys = (check, expected) if index in HELD_OUT else (train, targets)
            xs.extend(group)
            ys.extend([POINTS[index - 1]] * len(group))
        self.estimator.train(train, targets)
        predicted = self.estimator.predict(check)
        squared = [math.dist(p, t) ** 2 for p, t in zip(predicted, expected, strict=True)]
        rmse = math.sqrt(sum(squared) / len(squared))
        self.groups.clear()
        self.status("tracking", round(1000 * rmse))

    def observe(self, features):
        if features is None:
            self.window.clear()
            return
        # EyeTrax returns flattened, inter-eye-normalized coordinates and pose.
        # Require consecutive vectors within 0.02 RMS of the first stable frame.
        if self.window and math.dist(self.window[0], features) > 0.02 * math.sqrt(len(features)):
            self.window.clear()
        self.window.append(features)
        if len(self.window) == SAMPLES:
            self.groups.append(self.window)
            self.window = []
            self.status("finish" if len(self.groups) == 9 else "target")

    def frame(self, frame_bgr, now):
        if self.code == "collect" and now - self.started > 5:
            self.window.clear()
            self.status("retry")
        if self.code != "tracking" and now >= self.next_heartbeat:
            self.status(self.code)
        collecting = self.code == "collect" and now - self.started >= 0.25
        if not collecting and self.code != "tracking":
            return
        capture_ms = time.time_ns() // 1_000_000
        features, blink = self.estimator.extract_features(frame_bgr)
        if blink or features is None or len(features) == 0 or not all(map(math.isfinite, features)):
            features = None
        if collecting:
            self.observe(features)
            return
        if features is not None:
            x, y = map(float, self.estimator.predict([features])[0])
            if 0 <= x <= 1 and 0 <= y <= 1:
                self.output.send("sample", t_ms=capture_ms, valid=True, blink=False, x=x, y=y)
                return
        self.output.send("sample", t_ms=capture_ms, valid=False, blink=bool(blink), x=None, y=None)


def serve(inbox, sink, open_devices=open_local):
    start = inbox.get()
    if not start or start["type"] != "start":
        return
    seq = start["seq"]
    output = Output(sink, start["generation"])
    try:
        with ExitStack() as resources:
            camera, estimator = open_devices(start["device"], resources)
            tracker = Tracker(estimator, output)
            while True:
                try:
                    msg = inbox.get_nowait()
                except queue.Empty:
                    pass
                else:
                    if not msg or msg["type"] in ("stop", "pause"):
                        return
                    if msg["seq"] > seq:
                        seq = msg["seq"]
                        tracker.handle(msg, time.monotonic())
                    continue
                ok, frame = camera.read()
                if not ok or frame is None:
                    raise Unavailable("unplugged")
                tracker.frame(frame, time.monotonic())
                del frame
    except Unavailable as exc:
        code = exc.args[0]
    except PermissionError:
        code = "permission"
    except BrokenPipeError:
        return
    except Exception:
        code = "failed"
    output.send("status", code=code, target=0, error_milli=0)


if __name__ == "__main__":
    # The protocol owns a private duplicate. Suppress native library output,
    # including paths or frame details, even when invoked outside Blood.
    with os.fdopen(os.dup(1), "w", encoding="utf-8") as sink:
        with open(os.devnull, "wb") as discard:
            os.dup2(discard.fileno(), 1)
            os.dup2(discard.fileno(), 2)
        inbox = queue.Queue(maxsize=16)
        source = io.FileIO(0, "rb", closefd=False)
        threading.Thread(target=read_commands, args=(source, inbox), daemon=True).start()
        serve(inbox, sink)
