# Chorus

**SunVox Chorus (original).** An original module, not a port: an analog-BBD-style ensemble chorus in the spirit of late-80s Roland BBD choruses (Juno, JX-10). Built on the skeleton of the [Flanger](Flanger.md) port (rate units, tempo sync, Set LFO phase, Response, panel). New DSP, no third-party code.

The stereo input is summed to mono for the "BBD": a 4-pole low-pass, an optional compander compressor and gentle saturation feed a delay line. Two or three voices read it with cubic interpolation. Each voice's delay is a base plus a slow LFO sweep plus an optional fast vibrato, with the voices' LFOs spread in phase. The voice sum gets optional faint hiss, a second 4-pole low-pass, the compander expander and a wet high-pass. The outputs are dry L + wet and dry R − wet, so the wet signal cancels completely in mono. There is no feedback.

Depth is tapered (50 % is the mode's nominal sweep; 10 % is barely there) and the peak pitch deviation is soft-capped at about 21 cents, so high settings never get seasick. Depth 0 is the dry signal.

## Modes

| Mode | Voices | Base | Sweep | Slow LFO | Vibrato |
|---|---|---|---|---|---|
| Manual | 2 or 3 | Delay | Sweep | LFO freq + unit, tempo sync | Vibrato rate / depth |
| I | 2, 180° | 1.66 ms | 3.7 ms | 0.51 Hz | off |
| II | 2, 180° | 1.66 ms | 3.7 ms | 0.86 Hz | off |
| I+II | 2 | 1.66 ms | 3.0 ms | 0.51 Hz | 7.5 Hz, small |
| Ensemble | 3, 120° | 4.0 ms | 2.0 ms | 0.62 Hz | 6.2 Hz, small |

Depth, Mix, Output, Waveform, Set LFO phase, Response and the BBD colour controls apply in every mode.

## Sliders

All hidden; edited in the panel.

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Mode | Manual, I, II, I+II, Ensemble (I) |
| 2 | Depth | 0..100 % (50) |
| 3 | Mix | 0..100 % (50). 50 % = dry + wet at full level |
| 4 | Output | −24..+12 dB (0) |
| 5 | Delay | 0.50..20.00 ms (1.66). Manual |
| 6 | Sweep | 0..10.00 ms (3.70). Manual |
| 7 | Voices | 2, 3 (2). Manual |
| 8 | Vibrato rate | 3.0..12.0 Hz (7.0). Manual |
| 9 | Vibrato depth | 0..100 % (0). Manual |
| 10 | LFO waveform | triangle, rounded, sine (triangle) |
| 11 | LFO freq | 0..512 (10 = 0.49 Hz). Manual |
| 12 | LFO freq unit | Hz*0.05, ms, Hz, tick, line, line/2, line/3 (Hz*0.05). Manual |
| 13 | Set LFO phase | 0..256 (0). Also applied on every MIDI note-on |
| 14 | Tempo | 0..400 BPM (0 = host tempo, locked to the song position while playing) |
| 15 | Ticks per line | 1..31 (6) |
| 16 | Response | 0..256 (128). How fast changes glide |
| 17 | BBD low-pass | 4.0..16.0 kHz (9.0) |
| 18 | Wet high-pass | 20..200 Hz (80) |
| 19 | Saturation | 0..100 % (25) |
| 20 | Hiss | 0..100 % (off) |
| 21 | Compander | off, on (off) |
| 22 | Bypass | off, on (off). 20 ms crossfade |
| 23 | Restart on note | off, on (off). On: every MIDI note-on restarts the slow LFO at Set LFO phase, with an 8 ms crossfade. Off: the LFO free-runs, so the plugin can share a track with a MIDI-driven instrument |

## Panel

`@gfx 640 400`, scaled to the window, HiDPI. The display draws each voice's delay over one slow-LFO cycle with its vibrato range, the live taps on their curves, and a strip with the taps moving along the delay line. The readout shows every voice's delay, the sweep range, the LFO rates and the peak pitch deviation. Mode buttons select the mode; controls that only matter in Manual are greyed in the other modes.

![Chorus panel render (offline render of the @gfx code, not a REAPER screenshot)](../../images/chorus_ui_mock.png)

## Tests

`tests/test_chorus.py`, 25 checks, all passing ([results_Chorus.md](../../tests/results_Chorus.md)): stability and no subnormals at extreme settings, mono compatibility, depth 0 = dry, the depth taper and pitch cap, identical behaviour at 44.1 / 48 / 96 kHz, tempo sync, Set LFO phase and note-on, MIDI pass-through, bypass, block-size independence, smooth parameter changes. `tests/ui_test_chorus.py`: 29 panel checks. `tests/test_chorus_restart.py`: 10 checks of the restart toggle and the crossfade.

CPU estimate (offline, not measured in REAPER): about 1.3–1.7 % of one core at 44.1 kHz with the x86-64 EEL2 JIT, about 3 % at 96 kHz.
