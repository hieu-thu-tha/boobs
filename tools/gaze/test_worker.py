"""No camera, model, network or third-party imports, even on a configured host."""

import io
import json
import os
import queue
import subprocess
import sys
import unittest

import worker


def line(kind, seq=1, generation=1, **fields):
    data = dict(v=1, seq=seq, generation=generation, type=kind, t_ms=seq * 10, **fields)
    return json.dumps(data).encode() + b"\n"


class FakeEstimator:
    trained = False

    def extract_features(self, frame):
        return frame

    def train(self, samples, targets):
        self.train_rows = samples
        self.targets = targets
        self.trained = True

    def predict(self, samples):
        if not self.trained:
            raise AssertionError("prediction before training")
        return [(x + 0.03, y + 0.04) for x, y in samples]


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.sink = io.StringIO()
        self.estimator = FakeEstimator()
        self.tracker = worker.Tracker(self.estimator, worker.Output(self.sink, 1))

    def last(self):
        return json.loads(self.sink.getvalue().splitlines()[-1])

    def test_real_pipe_without_configuration(self):
        env = {k: os.environ[k] for k in ("SystemRoot",) if k in os.environ}
        for data in (b"", line("calibrate"), line("start", device=0)):
            result = subprocess.run([sys.executable, "-IBu", worker.__file__], env=env,
                                    input=data, capture_output=True, timeout=5, check=True)
            self.assertFalse(result.stderr)
            if data.startswith(line("start", device=0)):
                self.assertEqual(json.loads(result.stdout)["code"], "model")
            else:
                self.assertFalse(result.stdout)

    def test_bad_commands_cannot_open_devices(self):
        start = line("start", device=0)
        for raw in (b"not json\n", start[:-1], start.replace(b'"v": 1', b'"v": 1,"v": 1'),
                    line("start", device=True), line("start", device=100),
                    line("start"), line("target", target=10), line("start", device=2, extra=1)):
            with self.assertRaises(ValueError):
                worker.command(raw)

    def test_pause_stop_eof_permission_unplug_and_crash_release(self):
        for outcome in ("pause", "stop", "eof", "permission", "unplugged", "failed"):
            with self.subTest(outcome=outcome):
                released = []
                inbox = queue.Queue()
                inbox.put(worker.command(line("start", device=2)))
                if outcome in ("pause", "stop"):
                    inbox.put(worker.command(line(outcome, seq=2)))
                if outcome == "eof":
                    inbox.put(None)

                class Camera:
                    def read(self):
                        if outcome == "failed":
                            raise RuntimeError("private detail")
                        return False, None

                def devices(device, resources):
                    self.assertEqual(device, 2)
                    resources.callback(released.append, "estimator")
                    resources.callback(released.append, "camera")
                    if outcome == "permission":
                        raise PermissionError("private detail")
                    return Camera(), self.estimator

                worker.serve(inbox, self.sink, devices)
                self.assertEqual(released, ["camera", "estimator"])
                self.assertNotIn("private detail", self.sink.getvalue())
                expected = outcome if outcome in ("permission", "unplugged", "failed") else "ready"
                self.assertEqual(self.last()["code"], expected)

    def test_unstable_or_missing_features_retry_and_old_generation_is_ignored(self):
        t = self.tracker
        t.handle(dict(type="calibrate", generation=2), 0)
        t.handle(dict(type="target", generation=1, target=1), 0)
        self.assertEqual(t.code, "target")
        t.handle(dict(type="target", generation=2, target=1), 0)
        for i in range(15):
            t.frame(((i % 2, 0.4), False), 0.5)
        self.assertEqual(t.code, "collect")
        for frame in ((None, False), ((0.1, 0.2), True), ((float("nan"), 0.5), False)):
            t.frame(frame, 1)
            self.assertFalse(t.window)
        t.frame((None, False), 6)
        self.assertEqual(self.last()["code"], "retry")
        t.handle(dict(type="finish", generation=2), 7)
        self.assertFalse(self.estimator.trained)

    def test_nine_positions_holdout_loss_blink_and_recalibration(self):
        t = self.tracker
        t.handle(dict(type="calibrate", generation=2), 0)
        for index, point in enumerate(worker.POINTS, 1):
            self.assertEqual(self.last()["target"], index)
            t.handle(dict(type="target", generation=2, target=index), 0)
            for _ in range(worker.SAMPLES):
                t.frame((point, False), 1)
        self.assertEqual(self.last()["code"], "finish")
        self.assertFalse(self.estimator.trained)
        t.handle(dict(type="finish", generation=2), 2)
        self.assertEqual(self.last()["error_milli"], 50)
        self.assertEqual(len(self.estimator.train_rows), 7 * worker.SAMPLES)
        for point in ((0.5, 0.1), (0.5, 0.5)):
            self.assertNotIn(point, self.estimator.targets)
        t.frame(((0.5, 0.5), False), 3)
        self.assertTrue(self.last()["valid"])
        for frame in ((None, False), ((0.2, 0.4), True), ((1.0, 0.3), False)):
            t.frame(frame, 4)
            sample = self.last()
            self.assertFalse(sample["valid"])
            self.assertEqual((sample["x"], sample["y"], sample["blink"]), (None, None, frame[1]))
        t.handle(dict(type="calibrate", generation=3), 5)
        t.frame(((0.1, 0.2), False), 6)
        self.assertEqual((self.last()["target"], self.last()["generation"]), (1, 3))
        for expected_seq, message in enumerate(self.sink.getvalue().splitlines(), 1):
            self.assertEqual(json.loads(message)["seq"], expected_seq)


if __name__ == "__main__":
    unittest.main()
