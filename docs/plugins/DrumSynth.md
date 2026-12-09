# DrumSynth

**SunVox DrumSynth (port).** Port of `psynths_drumsynth.cpp`, plus the resampler from `psynth_net.cpp`.

MIDI drum instrument. Note number N (any channel) is SunVox note N, clamped to 0..119. Octave is N/12. The pitch class picks the drum, the octave picks one of ten presets.

| Notes | Drum |
|---|---|
| C, C#, D, D# | Bass drum. Integer sine with pitch and amplitude envelopes. C#, D and D# add 50, 200 and 400 samples to the envelope |
| E, F, F# | Hi-hat. White noise, one or two high-pass stages. F# also shortens the envelope to a quarter |
| G, G#, A, A#, B | Snare. Noise through an integer state-variable filter. G# is high-pass, the others band-pass. A uses a higher Q. A# and B use the second noise generator |

Hits are one-shot. Note-off is ignored. Polyphony is 1..8; a new hit takes the next free voice or steals round-robin. Velocity scales the hit together with the per-drum volume. CC120 (all sound off) stops every voice.

The synth runs at 44100 Hz. At any other host rate the output goes through SunVox's 4-point spline resampler. Noise is deterministic: each voice has its own LCG, not a clock seed.

Host blocks longer than 65536 frames are not supported (the rest of such a block is silent). Render segments longer than 8192 frames are split. MIDI poly aftertouch is not mapped to SunVox's per-note velocity.

## Sliders

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Volume | 0..512 (256) |
| 2 | Panning | shown −128..128 (0) |
| 3 | Polyphony | 1..8 (4) |
| 4 | Bass volume | 0..512 (200) |
| 5 | Bass power | 0..256 (256) |
| 6 | Bass tone | 0..256 (64) |
| 7 | Bass length | 0..256 (64) |
| 8 | Hihat volume | 0..512 (256) |
| 9 | Hihat length | 0..256 (64) |
| 10 | Snare volume | 0..512 (256) |
| 11 | Snare tone | 0..256 (128) |
| 12 | Snare length | 0..256 (64) |
| 13 | Bass panning | shown −128..128 (0) |
| 14 | Hihat panning | shown −128..128 (0) |
| 15 | Snare panning | shown −128..128 (0) |
| 16 | Precision | source order / fast / official build (default). Only the resampler's float order differs, and only when the host rate is not 44100 Hz |
