# Analog Generator

**SunVox Analog Generator (port).** Port of SunVox's Analog generator, `psynths_generator2.cpp` (internal name generator2).

Polyphonic subtractive instrument. No audio input.

Oscillator 1 has 17 waveforms: triangle, saw, square (with duty cycle), noise, drawn, sin, hsin, asin, drawn with spline, noise with spline, white / pink / red / blue / violet / grey noise, and harmonics. Oscillator 2 is the same waveform, with its own pitch offset in 1/64 semitone, volume, start phase, and one of nine combine modes: add, sub, mul, min, max, bitwise AND, bitwise XOR, min abs, max abs. Noise can be mixed in.

A linear or exponential attack/release envelope, with sustain. A state-variable filter — off, or LP, HP, BP, band-reject, each at 12 dB or 24 dB — with its own attack/release envelope. HQ is antialiased oscillators and a 2× oversampled filter. LQ is not. Stereo or mono.

The engine runs at 44100 Hz in 64-frame ticks and resamples with SunVox's 4-point spline at other host rates.

MIDI note N is SunVox note N, so MIDI 60 is C5 at 523 Hz. Relative note −12 is standard pitch. Velocity is `floor(v * 128 / 127) * 2`. CC123 releases notes. CC120 is all sound off. Polyphony is 1..32 with SunVox's voice allocation.

43 sliders. That is under the 64-slider line. The panel still uses `slider_automate`.

## Pitch bend

Not in SunVox. Per MIDI channel, range 0..24 semitones (default 2, and 0 is off). About 4 ms of one-pole smoothing, evaluated every 64 frames, sample-accurate. CC121 returns to centre. At centre the bend code does not run, in all three precision modes.

## Drawn wave and harmonics

One `int8` table of 32 values, shared. Drawn waveforms play it as steps (drawn spline interpolates). Harmonics use harmonic n at amplitude `(v/128)^4` with the sign of v; 127 counts as 128. The panel has two views of the same table. A file on the wave slider (REAPER `Data/FMXWaves`, `.wav` / `.txt` / `.raw`, one cycle) is resampled the same way as Generator and averaged 8:1 down to 32 steps. `@serialize` stores version, the file-slider value and the 32 values. A saved project wins over re-reading the file.

## Sliders

Sliders 1–42 are hidden. Slider 43 is the visible file slider. Sliders 1–22 are SunVox controllers 0–21. Sliders 28–42 are the 15 module options, in SunVox's menu order (option controllers 127 down to 113).

| Slider | Name | Default |
|---|---|---|
| 1 | Volume | 80 |
| 2 | Waveform | triangle |
| 3 | Panning | 0, shown −128..128 |
| 4 | Attack | 0 |
| 5 | Release | 0 |
| 6 | Sustain | on |
| 7 | Exponential envelope | on |
| 8 | Duty cycle | 512, range 0..1024. Matters for square |
| 9 | Osc2 pitch | 0, shown −1000..1000 (SunVox 0..2000). 64 = 1 semitone |
| 10 | Filter type | off |
| 11 | F.freq | 14000 Hz, range 0..14000 |
| 12 | F.resonance | 0, range 0..1530 |
| 13 | F.exponential freq | on |
| 14 | F.attack | 0 |
| 15 | F.release | 0 |
| 16 | F.envelope | off / sustain off / sustain on |
| 17 | Polyphony | 16, range 1..32 |
| 18 | Mode | HQ mono |
| 19 | Noise | 0 |
| 20 | Osc2 volume | 32768 |
| 21 | Osc2 mode | add |
| 22 | Osc2 phase | 0 |
| 23 | Relative note | 0 |
| 24 | Finetune | 0 |
| 25 | Precision | official build. 0 strict, 1 fast, 2 official |
| 26 | Bend range | 2 semitones, 0..24 |
| 27 | Table revision | hidden dirty-flag |
| 28 | Volume envelope scaling per key | off |
| 29 | Filter envelope scaling per key | off |
| 30 | Volume scaling per key | off |
| 31 | Filter freq. scaling per key | off |
| 32 | Filter freq. scaling per key (reverse) | off |
| 33 | Filter freq. = note freq. | off. Clears both filter key scalings |
| 34 | Velocity-dependent filter frequency | off |
| 35 | Velocity-dependent filter resonance | off |
| 36 | Frequency / 2 | off |
| 37 | Smooth frequency change | on. No audible effect from MIDI notes; kept because SunVox has it for pattern effects |
| 38 | Increased freq. computation accuracy | off |
| 39 | Retain phase | off. Excludes random phase |
| 40 | Random phase | off. Excludes retain phase |
| 41 | True zero attack/release | off |
| 42 | Always play Osc2 | off. Otherwise osc2 is silent when its pitch offset is 0 |
| 43 | Wave file | `Data/FMXWaves` |

Noise and random phase use SunVox's generators seeded as at time 0, so they repeat. SunVox seeds them from the clock.

In the exact modes the sine family (sin, hsin, asin, harmonics) goes through a port of glibc's libmvec `sinf` for groups of four frames and scalar `sinf` for the tail. Those results are memoised. The tables sit in a large block (`sv_memtop` is 5242880 slots, under REAPER's default 8M). Fast mode does not fill them.

## Panel

`@gfx 900 600`, scaled to the window (minimum scale 0.4), HiDPI.

- Title: Drawn wave and Harmonics buttons with a thumbnail, mode, bend, voice count.
- Osc 1: one period. Click it to open the table editor. Waveform, duty (dimmed unless square), volume, panning, noise.
- Osc 2: osc1 in grey, osc2 in orange (pitch, phase, volume), the combination in blue, over two periods. Pitch is shown as a semitone offset. The section says when osc2 is off.
- Amp envelope picture, with attack, release, sustain, exponential envelope.
- Filter: magnitude from 20 Hz to 22 kHz, +24..−24 dB, from SunVox's coefficient formula. With a filter envelope and voices playing, it follows the cutoff of the last voice rendered. Next to it, the filter envelope picture.
- Global: polyphony, mode, relative note, finetune, bend range, precision, the two edit buttons, a MIDI-note reminder.
- Options: the 15 switches. Retain phase and random phase exclude each other. "Filter freq. = note freq." clears both filter key scalings.

The table editor is modal. Esc, X, or a click outside closes it. Drawn view is 32 steps; strokes interpolate. Harmonics view is 32 bars with the real `(v/128)^4` amplitude drawn inside, and a dead zone around 0. Buttons: Harmonics/Wave view, Reset, Clear, Smooth, Normalize, Invert, Reverse, and the waveform cell. Right-click menus offer shapes (drawn) or saw / square / triangle / sine / first 8 / even series (harmonics). Double-click restores SunVox's table.

The panel does not call the audio functions. The filter curve's live cutoff is published by the audio code as `ui_fcur`.
