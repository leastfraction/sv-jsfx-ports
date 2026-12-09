# Generator

**SunVox Generator (port).** Port of `psynths_generator.cpp`.

SunVox's original generator: integer phase, integer envelope, SunVox's pitch table. Nine waveforms: triangle, saw, square, noise, drawn, sin, hsin, asin, psin. Square and psin follow the duty cycle.

MIDI note N is SunVox note N, so MIDI 60 is C5 at 523 Hz. Set Relative note to −12 for standard pitch. Velocity, CC123 (all notes off) and CC120 (all sound off) follow SunVox. The left input is the FM modulator when "Freq. modulation by input" is above 0. A waveform change applies to new notes only.

The sine-family waveforms are within about 2.4e-7 of SunVox, not bit-identical. SunVox calls `sinf`, and the official x86_64 build vectorizes it. Everything else in the strict tests matched.

## Drawn waveform

32 signed steps, −128..127, no interpolation, shared by all voices. Edit it from the waveform picture or the Edit cell: draw, Reset (SunVox's built-in default), Clear, Smooth, Normalize, Invert, Reverse, and copies of the other shapes from the right-click menu. A file on the wave-file slider (`.wav`, `.txt` or `.raw` in REAPER's `Data/FMXWaves`, one file = one cycle) is averaged down to 32 steps. The table is stored with `@serialize`. Projects saved before this feature have no wave data and keep the default, which matches the earlier build.

## Pitch bend

Not in SunVox. Per MIDI channel, 14-bit, range 0..24 semitones (default 2, and 0 disables it). It moves sounding voices, including ones in release, through a one-pole smoother of about 4 ms. CC121 glides the channel back to centre. At centre the bend code does not run and the output matches the build without bend.

## Sliders

Sliders 1–15 are hidden and edited in the panel. Slider 16, the file, is a normal REAPER file slider.

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Volume | 0..256 (128) |
| 2 | Waveform | triangle, saw, square, noise (sampler), drawn, sin, hsin, asin, psin |
| 3 | Panning | shown −128..128 (0) |
| 4 | Attack | 0..512, in 1/256 s |
| 5 | Release | 0..512, in 1/256 s |
| 6 | Polyphony | 1..16 (8) |
| 7 | Mode | stereo / mono (mono is SunVox's default) |
| 8 | Sustain | off / on (on) |
| 9 | Freq. modulation by input | 0..256 (0) |
| 10 | Duty cycle | 0..1022 (511) |
| 11 | Relative note | −128..128 (0) |
| 12 | Finetune | −256..256 (0) |
| 13 | Precision | bit-exact (default) / fast. There is no separate official-order mode. The sine family is the part that is not bit-exact |
| 14 | Bend range | 0..24 semitones (2) |
| 15 | Drawn wave revision | hidden dirty-flag. No sound of its own |
| 16 | Wave file | `Data/FMXWaves` |

## Panel

`@gfx 720 380`, scaled to the window, HiDPI.

- Title: name, Custom wave button and thumbnail, stereo/mono, bend in semitones when bent, active voices.
- Waveform: nine type buttons and one period of the current wave. Click the picture to edit. Square and psin follow Duty cycle.
- Envelope: attack, sustain and release, with the times.
- Controls for every slider above, including Bend range and Precision.

There is no save-to-file, no RPN for the bend range, and no aftertouch. Drawing stays 32 steps, including a wave loaded from a file or passed through Smooth. The audio thread and the panel share the table without a lock, as SunVox does, so a stroke in progress can be heard half-drawn.
