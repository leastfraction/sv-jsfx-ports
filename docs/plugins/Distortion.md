# Distortion

**SunVox Distortion (port).** Port of `psynths_distortion.cpp`.

Per channel, in SunVox's order: bit-depth reduction, sample-and-hold down to Freq (active only when Freq is below 44100 Hz), the selected shaper with Power, volume, then multiplicative noise (`psynth_rand2`).

The input is treated as always present.

Noise is seeded from 0 at init so a render repeats. SunVox seeds it from the wall clock, so two SunVox runs do not match each other either.

## Sliders

| Slider | SunVox ctl | Name | Range (default) |
|---|---|---|---|
| 1 | 0 | Volume | 0..256 (128) |
| 2 | 1 | Type | clipping, foldback, foldback2, foldback3, overflow, overflow2, saturation+foldback, saturation+foldback(sin), saturation3, saturation4, saturation5 |
| 3 | 2 | Power | 0..256 (0) |
| 4 | 3 | Bit depth | 1..16 (16) |
| 5 | 4 | Freq | 0..44100 Hz (44100 = sample-and-hold off). Square-tapered slider, linear Hz |
| 6 | 5 | Noise | 0..256 (0) |
| 7 | — | Precision | source order / fast / official build (default) |

Type 7 (saturation+foldback(sin)) calls `sinf` in SunVox. This port uses `(float)sin()` and lands within about one float ulp, not bit-exact. Types 9 and 10 match the strict C build. The official x86_64 binary vectorizes those two with approximate reciprocals, so it can differ by about 2.4e-7, and the bits depend on the CPU.

SunVox's API cannot set every Freq value (the event scale is 0..32768). The slider itself accepts any integer 0..44100, as SunVox's own UI does.
