# Pitch Shifter

**SunVox Pitch Shifter (port).** Port of `psynths_pitch_shifter.cpp`.

Two read heads, half a grain apart, move through a circular buffer at (pitch ratio − 1) relative to the write head and crossfade with a triangular window. HQ interpolates between buffer samples. LQ does not. Feedback adds the output back into the buffer.

Pitch is shown as SunVox shows it: semitone = 10, octave = 120, range −600..+600. Pitch scale (0..200%) multiplies that. The ratio comes from SunVox's frequency table.

Grain size 0..256 maps up to a quarter of the sample rate (and at least sample-rate/5512).

"Bypass if pitch = 0": when the ratio is 1 and Feedback is 0, the effect crossfades to the dry input (slow is 1 second, fast is 0.25 second) and back when the pitch leaves zero.

A MIDI note-on sets Pitch from that note's interval relative to C5 (MIDI 60), divided by Pitch scale. Note-off is ignored.

Mono modes use the left input only. The input is treated as always present, so SunVox's stop-on-silence shortcut does not run.

On this module the official x86_64 binary matches source order, so the two bit-exact precision modes are the same.

## Sliders

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Volume | 0..512 (256) |
| 2 | Pitch | −600..600 (0). Semitone = 10 |
| 3 | Pitch scale | 0..200% (100) |
| 4 | Feedback | 0..256 (0) |
| 5 | Grain size | 0..256 (64) |
| 6 | Mode | HQ (default), HQ mono, LQ, LQ mono |
| 7 | Bypass if pitch = 0 | off, slow transition, fast transition |
| 8 | Precision | source order / fast / official build (default; identical to source order) |
