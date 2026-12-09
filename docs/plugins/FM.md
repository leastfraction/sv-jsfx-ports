# FM

**SunVox FM (port).** Port of `psynths_fm.cpp`.

Two-operator FM instrument. Per voice, a modulator sine changes the phase of a carrier sine:

```
out = sin( sin(M phase [+ self-modulation]) * M volume(t) * 16π + C phase ) * C volume(t)
```

Both operators have a linear ADSR. Attack, decay and release are in 1/172 second steps (256 samples at 44.1 kHz). Sustain is 0..256. Frequency ratio 0 means half the note frequency. M.Scaling per key lowers the modulation depth on higher notes.

HQ modes interpolate the envelope tables between steps. LQ modes do not. Mono modes output one channel to both outputs. Stereo modes apply panning.

SunVox renders FM at 44100 Hz. Other host rates go through the ported 4-point spline resampler. Phases are 22-bit integers.

MIDI note N is SunVox note N, so MIDI 60 is C5, 523 Hz. There is no Relative note on this module. Velocity maps as `floor(midivel * 128 / 127) * 2` (0..256). CC123 releases all notes. CC120 is all sound off. Polyphony is 1..16, with SunVox's voice allocation.

The bit-exact modes include a port of glibc 2.41 `sinf`. The official SunVox binary's FM output depends on the host libm; this port bakes glibc 2.41's algorithm.

## Sliders

| Slider | Name | Range (default) |
|---|---|---|
| 1 | C.Volume | 0..256 (128) |
| 2 | M.Volume | 0..256 (48) |
| 3 | Panning | shown −128..128 (0) |
| 4 | C.Freq ratio | 0..16 (1). 0 = half |
| 5 | M.Freq ratio | 0..16 (1). 0 = half |
| 6 | M.Self-modulation | 0..256 (0) |
| 7–10 | C.Attack, Decay, Sustain, Release | 0..512, 0..512, 0..256, 0..512 (32, 32, 128, 64) |
| 11–14 | M.Attack, Decay, Sustain, Release | same ranges (32, 32, 128, 64) |
| 15 | M.Scaling per key | 0..4 (0) |
| 16 | Polyphony | 1..16 (4) |
| 17 | Mode | HQ, HQ mono (default), LQ, LQ mono |
| 18 | Precision | source order / fast / official build (default) |

Fast mode can reach about 1.2e-4 absolute error when self-modulation is high, because `16π·sin` amplifies a 1-ulp phase difference. Use the default precision for those patches if the match matters.
