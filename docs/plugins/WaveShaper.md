# WaveShaper

**SunVox WaveShaper (port).** Port of `psynths_waveshaper.cpp` plus the same DC blocker as Reverb.

Per channel: input volume, the 256-point curve, mix with the dry (pre-volume) input, output volume, optional 5 Hz DC blocker. HQ interpolates between curve points. LQ holds one point. Symmetric mirrors the curve around zero; otherwise the whole curve covers −1..+1. Mono modes use the left input only.

The default curve is the identity, `shape[i] = i * 256`.

The input is treated as always present, so SunVox's one-second silence auto-stop never runs. A curve that maps silence to a DC offset keeps producing it. SunVox's load/save of raw 16-bit curve files is not implemented.

## Sliders

All eight are hidden. The curve itself is not a slider. It is stored with `@serialize` as 256 unsigned 16-bit values, so the points are not individually automatable. Slider 8 is bumped when the curve changes so the edit still automates and makes an undo point.

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Input volume | 0..512 (256) |
| 2 | Mix | 0..256 (256) |
| 3 | Output volume | 0..512 (256) |
| 4 | Symmetric | off / on (on) |
| 5 | Mode | HQ (default), HQ mono, LQ, LQ mono |
| 6 | DC blocker | off / on (on) |
| 7 | Precision | source order / fast / official build (default) |
| 8 | Curve revision | 0..16777215 (0) |

## Panel

`@gfx 640 400`, scaled to the window, HiDPI. One row of the seven audible controls, Reset and Smooth, a 256-bar plot of the transfer (X input, Y output) with a faint identity line, and a status line.

Drag on the curve to draw. Points between mouse samples are interpolated, as in SunVox. Double-click or Reset restores the linear default. Smooth is SunVox's four-pass neighbour average.
