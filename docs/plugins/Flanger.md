# Flanger

**SunVox Flanger (port).** Port of `psynths_flanger.cpp`.

A stereo effect: one delay line per channel of sample rate / 64 frames (689 frames at 44.1 kHz), read with linear interpolation (15-bit fraction). The output is delayed × Wet + input × Dry, and the line is fed with input + delayed × Feedback. The delay position (8..1000, in units of line/1024; the default 200 is about 3.05 ms) is the sum of Delay and an LFO, and the actual read position follows that target through a slew set by Response (delay units per frame, 19-bit fixed point). Response 0 freezes the delay.

The LFO has two waveforms: hsin (half sine from SunVox's table) and sin. Its frequency is given in one of seven units: Hz×0.05, ms (period), Hz, tick, line, line/2 and line/3. The tick and line units follow the song tempo. LFO pointer, tick counter, phase and the unit conversions are exact integer maths copied from the source.

MIDI is passed through. A MIDI note-on restarts the LFO at the phase set by "Set LFO phase", as in SunVox. Changing "Set LFO phase" also applies it.

## Sliders

All hidden and edited in the panel. Sliders 1–10 are SunVox controllers 0–9. Sliders 11–13 are extensions that are not in SunVox.

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Dry | 0..256 (256) |
| 2 | Wet | 0..256 (128) |
| 3 | Feedback | 0..256 (128) |
| 4 | Delay | 8..1000 (200) |
| 5 | Response | 0..256 (2). 0 freezes the delay |
| 6 | LFO freq | 0..512 (8) |
| 7 | LFO amp | 0..256 (32) |
| 8 | LFO waveform | hsin, sin (hsin) |
| 9 | Set LFO phase | 0..256 (0), one cycle |
| 10 | LFO freq unit | Hz*0.05, ms, Hz, tick, line, line/2, line/3 (Hz*0.05) |
| 11 | Tempo | 0..400 BPM (0). 0 follows the host tempo |
| 12 | Ticks per line | 1..31 (6, SunVox's default) |
| 13 | Precision | bit-exact (default), fast |

## Differences from SunVox

- **Tempo.** The tick and line units need the song speed, which only exists inside SunVox. Here the tempo is the host tempo (REAPER) unless the Tempo slider is set, and ticks per line come from a slider. A tick is 60 / (24 × BPM) seconds. At 125 BPM and 6 ticks per line the result is the same as a fresh SunVox project.
- **Phase and unit changed together.** "Set LFO phase" is converted with the LFO unit that is current when it is applied, so when both change at the same time the unit is applied first.
- **Not reproduced.** The inaudible denormal dither SunVox adds in the feedback path (±1.35e-20), and the rule that the module stays idle until the first non-silent input. Here the LFO runs from the start.
- **Sample rates below 44.1 kHz.** The official `sunvox.so` used for comparison renders those rates at 44.1 kHz, so at 22.05 and 32 kHz the port is compared with a strict build of the unmodified source instead.
- **Precision.** bit-exact emulates every float32 operation and is meant to match SunVox bit for bit. fast uses doubles and differs from SunVox by at most about 1.2e-7.

## Panel

`@gfx 640 400`, scaled to the window, HiDPI. All sliders are hidden and edited here.

- LFO sweep: the delay in ms over one LFO cycle, with the live LFO position and the current delay marked.
- Readout: current delay, sweep range, LFO rate and period, and the frequency of the first notch at the centre delay.
- Rows for mix / delay, LFO, and tempo units / precision.

Panel gestures are the usual ones (drag, fine drag with Shift or Ctrl, wheel, double-click restores the default, click steps an enum, right-click opens a menu), one undo point per gesture.

![Flanger panel render (offline render of the @gfx code, not a REAPER screenshot)](../../images/flanger_ui_mock.png)

Offline render of the panel, not a REAPER screenshot.

## Tests

`tests/run_tests_flanger.py` compares the port with the official `sunvox.so` and with a strict IEEE build of the unmodified source. Results are in [tests/results_Flanger.md](../../tests/results_Flanger.md).

- 89 of 89 cases bit-identical to the official `sunvox.so`. The cases cover all seven LFO units, both waveforms, phase, Response 0 and slewing, delay changes during the run, feedback up to 256, note-on restarts, tempo and ticks-per-line combinations, host tempo, unit changes during the run, sample rates from 44.1 to 192 kHz, and several host block sizes.
- 4 of 4 cases at 22.05 and 32 kHz bit-identical to the strict build of the source.
- The strict build agrees with the port in 88 of the 89 official cases. The one difference is a quirk of the reference driver at a note-on; the official library agrees with the port.
- Output does not depend on the host block size (1, 17, 64, 509, 1024), and all MIDI events are passed through.
- `tests/ui_test_flanger.py`: 29 of 29 panel checks pass.

CPU, from the offline EEL2 interpreter on one core: about 13× realtime for stereo at 44.1 kHz in both precision modes, roughly 7% of a core. REAPER's JIT is faster; this is not a measurement inside REAPER.

Rebuild and re-run: see [tests/README.md](../../tests/README.md).
