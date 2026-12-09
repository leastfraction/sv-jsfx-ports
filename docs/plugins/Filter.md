# Filter

**SunVox Filter (port).** Port of `psynths_filter.cpp`.

Chamberlin state-variable filter. HQ runs two iterations per sample and outputs their average. LQ runs one. Roll-off is 1..4 cascaded stages; only the last stage has resonance, volume and mix. Cutoff, resonance and volume glide toward the sliders once per LFO tick, at a rate set by Response.

A MIDI note-on resets the LFO phase to "Set LFO phase". Tempo-synced LFO units use the host tempo, rounded to an integer BPM, and the Ticks per line slider (SunVox's default is 6).

The random LFO uses SunVox's `pseudo_random()` sequence starting at the library seed. In a full SunVox project other code consumes that state first, so the sequence will not match a running SunVox song.

## Sliders

| Slider | SunVox ctl | Name | Range (default) |
|---|---|---|---|
| 1 | 0 | Volume | 0..256 (256) |
| 2 | 1 | Freq | 0..14000 Hz (14000). The value is linear Hz. The slider widget is square-tapered |
| 3 | 2 | Resonance | 0..1530 (0) |
| 4 | 3 | Type | LP, HP, BP, Notch |
| 5 | 4 | Response | 0..256 (8) |
| 6 | 5 | Mode | HQ, HQ mono, LQ, LQ mono |
| 7 | 6 | Impulse | 0..14000 Hz (0). Acts when the value changes |
| 8 | 7 | Mix | 0..256 (256) |
| 9 | 8 | LFO freq | 0..1024 (8) |
| 10 | 9 | LFO amp | 0..256 (0) |
| 11 | 10 | Set LFO phase | 0..256 (0). Also applied on MIDI note-on |
| 12 | 11 | Exponential freq | off / on |
| 13 | 12 | Roll-off | 12, 24, 36, 48 dB |
| 14 | 13 | LFO freq unit | Hz·0.02, ms, Hz, tick, line, line/2, line/3 |
| 15 | 14 | LFO waveform | sin, saw, saw2, square, random |
| 16 | — | Ticks per line | 1..32 (6). For the tick and line LFO units |
| 17 | — | Precision | source order / fast / official build (default) |

The default precision mode follows the official x86_64 binary's operation order, which matches that binary. Source order matches a strict compile of the C. They differ by up to about 2.6e-6.
