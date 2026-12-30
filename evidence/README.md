# Native verification

Host: macOS 26.7.1, Apple M5 arm64, Metal, 2880 × 1864 built-in display.
Pinned local Blood 0.0.28 (`43475fb3`) and OpenCode 2.7.0; SHA-256 checked
before extraction. The installed OpenCode 2.3.0 was not upgraded. Development
fixtures used Python 3.13; the separate camera environment used Python 3.12.12.

## Reproduction

From the project root, after [bootstrap](../README.md) with `--with-opencode`:

```sh
./blood check
./blood lint
./blood test --engine native
./blood build boobs.main --release -o .build/BOOBS
python3.13 tests/client_smoke.py --opencode .tools/opencode
./blood build boobs.verify.main --release -o .build/native-check
python3.13 tests/native_window.py
tools/gaze/.venv/bin/python3.12 -m unittest discover -s tools/gaze -v
./blood build boobs.measure.main --release -o .build/measure
python3.13 tests/startup.py
```

110/110 reference files verified. Blood check and lint passed. Native tests:
293 passed, none skipped, including the 253 unmodified document and Markdown
tests. The other Vlad packages are not workspace members. Five camera-free
worker tests passed. The isolated EyeTrax imports, signatures and `uv pip check`
passed; see the [resolved lock](../tools/gaze/macos-arm64.lock).

The standalone Python baseline and the independent Blood client both saw
Alpha interrupted after two deltas and Beta complete after 35. The Blood probe
also verified invalid credentials, repeated Stop and both histories after
reconnect. Permission rejection, stale approval and form handling used
fixtures. No real provider key or existing service was used.

The window test runs the native event loop with the stock server and a
deterministic model. It injects actions, including text input, Save, Stop,
switching and reconnect. It checks the file on disk. These are renderer
captures, not desktop screenshots or design mockups:

- [Two real streams, an edited file and synthetic gaze](streaming.png)
- [Public mode, working diff, Alpha interrupted and Beta completed](public.png)

macOS `set_logical_size` changed the drawable before the runner reported
the new dimensions. The harness pairs this with an explicit resize action,
then restores the original extent. This does not prove manual resizing,
multi-display movement or IME behavior.

## Performance samples

Five fresh release processes in Public with no project, service or helper:
first native timer turn in 1152.9, 227.0, 164.0, 242.6, 412.6 ms. This is
a startup proxy, not a measured keystroke. RSS after a further two seconds:
83696, 80144, 86240, 85904, 86528 KiB. `ps` CPU samples: 2.3, 1.9, 3.1,
5.5, 5.2%. These short samples include startup effects; no performance
comparison or sustained idle claim follows.

## Limits

- Live provider-driven editing and permission UX require an authorized
  provider. Shared service interoperability was tested against a disposable
  server, not a user's session. Stream recovery still needs soak tests for
  mid-snapshot disconnects, slow peers, pending requests and very long histories.
- Editor rows are virtualized. Transcript list virtualization, stable anchors
  on pagination, bottom-follow and 10,000-message testing remain unfinished.
  Large tab sets and long labels can exceed available width. Theme selection
  is deferred. Manual clipboard, physical Vietnamese input, 4K and secondary
  display behavior have not been validated.
- No camera was touched. Real calibration error, model provisioning, device
  denial and release on physical unplug require a consenting tester and a
  local face model. Worker tests simulate those failures.
- Ubuntu x64 and Windows x64 need separate runners. The [workflow](../.github/workflows/native.yml)
  has not run here. Linux live rendering needs Vulkan and wgpu-native v29;
  the CI headers alone cover headless tests. Windows desktop linkage and
  helper paths remain unverified. No Wayland or X11 display is on this host.
- OpenChamber comparison, component-level memory totals and p95 typing
  latency under streaming remain unmeasured.
