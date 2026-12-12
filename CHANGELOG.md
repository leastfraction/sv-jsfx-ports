# Changelog

## 0.1.0-beta.3

Added the Chorus, an original BBD-style ensemble chorus (`SunVox_Chorus.jsfx`).

- `SunVox/SunVox_Chorus.jsfx`, "SunVox Chorus (original)": an original module, not a port. Modes Manual, I, II, I+II and Ensemble, tapered depth with a pitch cap, BBD-style colour, bypass, and "Restart on note" (off by default, with an 8 ms crossfade when on).
- Chorus tests (`tests/test_chorus.py`, `tests/ui_test_chorus.py`, `tests/test_chorus_restart.py`), the generator in `tools/`, the plugin page `docs/plugins/Chorus.md`, and a panel render `images/chorus_ui_mock.png`. The offline runner `tests/eel/jsfx_run.c` gained `play 0|1 [beat0]` (transport state and song position) for the tempo-sync checks.

## 0.1.0-beta.2

Added Flanger port.

- `SunVox/SunVox_Flanger.jsfx`, a port of the SunVox Flanger module, with a drawn panel. Tempo, ticks per line and precision are extensions.
- Flanger tests, reference driver and build script (`tests/run_tests_flanger.py`, `tests/ui_test_flanger.py`, `ref/build_flanger.sh`), the generator in `tools/`, the plugin page `docs/plugins/Flanger.md`, and a panel render `images/flanger_ui_mock.png`.

## 0.1.0-beta.1

First public beta.

- Fourteen REAPER JSFX ports in `SunVox/`, with `sunvox_lib/` and `FMXWaves/` beside them so the folder can be copied into REAPER's Effects directory.
- FMX in that folder is the 6-operator build: a DX-style 32-algorithm picker and De-click. SunVox's own FMX has five operators.
- `variants/SunVox_FMX_5op.jsfx` is the earlier 5-operator FMX, the one that matches the SunVox module. Its FX browser name is "SunVox FMX 5-op classic (port)".
- Reverb is the faithful port. Reverb+ adds pre-delay, tank modulation, Strymon-style shimmer with fade-in, low and high damping, hold and ducking. With those extensions neutral, Reverb+ is written to take the original Reverb path.
- Offline EEL2 comparisons against the SunVox library are in `tests/`. C reference harnesses are in `ref/`. Development notes are in `docs/NOTES.md`.
- Reverb+ generator, offline checks (`tests/test_reverbplus.py`), the frozen v2 baseline, and `tests/dbg/sv_table.py` are included. The Reverb+ identity check compares the two JSFX files and does not need a SunVox library checkout.
- The 5-operator FMX panel title matches its browser name.
- Panel renders (offline draws of each plugin's `@gfx` code, not REAPER screenshots) are in `images/`.
