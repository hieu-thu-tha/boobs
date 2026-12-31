# Local preferences

[`boobs.settings.load()`](preferences.blood) needs `std.sys.Env` and
`std.sys.Fs`. Call it before opening the window. The file is
`boobs/settings.json` under `std.sys.config_dir()` (`XDG_CONFIG_HOME` or
`$HOME/.config` on POSIX, `APPDATA` first on Windows). Tests point both
`XDG_CONFIG_HOME` and `APPDATA` at a disposable native directory.
Startup never writes. Send changes via the
[workspace worker](../workspace/DOCUMENTATION.md), action `Preferences`.

Schema 1 is a JSON object with `version` and `prefs`. Only typed fields are
written. Keep absolute workspace paths, up to 16 distinct recent paths,
layout, theme, font and the selected device number. A device is never an
instruction to start gaze. `server` accepts only a bare HTTP loopback base
with an explicit port. Invalid URLs and credentials are not persisted.

Missing, unreadable, oversized (128 KiB), malformed or incompatible files
load defaults. Invalid individual values fall back to field defaults.
`save` uses `std.sys.write_text` for atomic replacement; it refuses to replace
an unreadable or incompatible document. Move the original aside to recover.
Run `./blood test src/settings` from the project root for restart, validation and
corruption cases using only temporary or in-memory files.
