"""Five process launches in Public, startup marker and an idle macOS ps sample."""
from pathlib import Path
import os
import subprocess
import tempfile
import time


def main():
    binary = Path(__file__).resolve().parents[1] / ".build" / "measure"
    with tempfile.TemporaryDirectory(prefix="boobs-startup-") as scratch:
        env = dict(HOME=scratch, PATH=os.defpath, TMPDIR=scratch, XDG_CONFIG_HOME=scratch)
        for index in range(5):
            before = time.monotonic_ns()
            with subprocess.Popen([binary], env=env, stderr=subprocess.PIPE) as app:
                try:
                    assert app.stderr.readline().strip() == b"FIRST_TURN"
                    ms = (time.monotonic_ns() - before) / 1e6
                    time.sleep(2)  # fixed idle measurement interval, not startup time
                    rss, cpu = subprocess.check_output(
                        ["ps", "-p", str(app.pid), "-o", "rss=,%cpu="], text=True
                    ).split()
                    print(f"{index+1}: first timer {ms:.1f} ms, RSS {rss} KiB, ps CPU {cpu}%")
                    assert app.wait(timeout=8) == 0
                finally:
                    if app.poll() is None:
                        app.terminate()


if __name__ == "__main__":
    main()
