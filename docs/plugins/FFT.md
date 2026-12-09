# FFT

**SunVox FFT (port).** Port of `psynths_fft.cpp`.

The input is cut into frames of 64..8192 samples. Hop is one frame, half a frame or a quarter frame for overlap off, 2× and 4×. Each frame goes through a forward FFT, a fixed chain of spectrum stages, an inverse FFT, and (with overlap) a Hann window plus overlap-add. Output is delayed by one frame.

Stage order, as in SunVox:

random frequency spread, noise reduction, phase gain, all-pass, random phase, random phase (lite), frequency shift, deform 1, deform 2, HP cutoff, LP cutoff, volume.

Feedback adds the previous inverse-FFT result to the next frame's input.

The module has its own sample rate (8000 Hz .. 192 kHz, default 44100). SunVox's spline resampler pair converts to and from the host rate, and is off when the rates match. The buffer length is in samples of the module rate.

Mono processes the left input only and copies it to both outputs. SunVox's default is mono. This port's default is stereo. That is deliberate.

The JSFX renders in internal blocks of 128 host frames, so it hears its input one block late. Total delay is 128 frames plus the frame length converted to the host rate. Report latency (default on) passes that to REAPER as plugin delay compensation. The input is treated as always present, so SunVox's silence auto-stop does not run.

## Precision

| Value | Name | Behaviour |
|---|---|---|
| 0 | Source order | Every float32 operation of the C source, including `sinf`, `cosf`, `atan2f` and `sqrtf`. Bit-identical to a strict build in the 130 published cases |
| 1 | Fast (default) | Doubles, plus REAPER's native `fft()`. Median error against the strict build is about 8e-7; the worst published case (Deform 1) is about 1.8e-4. This is the default because the bit-exact modes emulate the whole float32 FFT |
| 2 | Official build | Source-order emulation plus the x86_64 binary's butterfly order and its libmvec Hann window. 93 of 116 comparable cases matched `sunvox.so`. The misses are at or below about −120 dB, from vectorized `atan2` / `sincos` / `sqrt` that this port does not reproduce |

Random seed 0 takes the seed from the clock when playback starts, as SunVox does when the module is created. Any other value repeats.

HP and LP cutoffs are linear in frequency. 32768 is the Nyquist of the module rate. The square taper on those sliders only affects REAPER's own slider drawing; the panel shows hertz.

## Sliders

All hidden.

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Sample rate | 8000, 11025, 16000, 22050, 32000, 44100 (default), 48000, 88200, 96000, 192000 Hz |
| 2 | Channels | mono / stereo (stereo) |
| 3 | Buffer | 64, 128, 256, 512, 1024 (default), 2048, 4096, 8192 |
| 4 | Overlap | off / 2× (default) / 4× |
| 5 | Feedback | 0..32768 (0) |
| 6 | Noise reduction | 0..32768 (0). Bins under the level are zeroed |
| 7 | Phase gain | 0..32768 (16384 = unchanged, 0 = magnitudes only) |
| 8 | All-pass | 0..32768 (0). Rotates each bin's phase |
| 9 | Random frequency spread | 0..32768 (0) |
| 10 | Random phase | 0..32768 (0) |
| 11 | Random phase (lite) | 0..32768 (0) |
| 12 | Freq shift | 0..8192 (4096 = none). The panel shows it as −4096..+4096 bins. This is a frequency shift, not a pitch shift |
| 13 | Deform 1 | 0..32768 (0). Phase times bin number |
| 14 | Deform 2 | 0..32768 (0). Soft spectral compressor |
| 15 | HP cutoff | 0..32768 (0) |
| 16 | LP cutoff | 0..32768 (32768) |
| 17 | Volume | 0..32768 (32768) |
| 18 | Precision | source order / fast (default) / official build |
| 19 | Random seed | 0..4294967295 (0 = from the clock) |
| 20 | Report latency | off / on (on) |

## Panel

`@gfx 640 520`, scaled to the window, HiDPI. Extra height goes to the display.

The spectrum is log frequency from 20 Hz to Nyquist, 0..−96 dB, 200 bands. Dim blue is the input of the FFT stage. Orange is the output after the stages, before the inverse FFT. Release is 45 dB/s. The HP (red) and LP (blue) lines are draggable: grab within 6 pixels, double-click resets, dragging off the edge clears the cut.

The control grid is the twenty sliders. Freq shift is shown as `+40 bins` and the cutoffs in hertz. The title shows frame length, module rate and the reported latency.

The audio thread publishes 200 band peaks of the input and output spectrum about 25 times a second. Nothing heavy runs on the audio thread when a control changes: the Hann window is built in `@slider` and copied in at the next frame boundary.
