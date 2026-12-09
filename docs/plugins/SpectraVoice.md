# SpectraVoice

**SunVox SpectraVoice (port).** Port of `psynths_spectravoice.cpp`.

Up to 16 harmonics, each a frequency (0..22050 Hz), a volume (0..255), a width (0..255) and a spectral type, are drawn into a spectrum with pseudo-random phases and turned into one looped wavetable by an inverse FFT. Resolution is 4096, 8192 (default), 16384, 32768, 65536 or 131072 samples. Up to 32 voices play that table. The base note is the table played at 44100 Hz. The right channel reads the same table half a table later. Each new note starts 333 samples further in.

Harmonic types: hsin, rect, org1..org4 (eight clones, org2..org4 widening), sin, random (eight spikes seeded by the width), triangle1, triangle2, overtones1..4 and overtones1+..4+ (sixteen clones at harmonic multiples), metal (sparse partials around the frequency).

Volume 0 means the harmonic is unused. A fresh SunVox SpectraVoice is H1 at 1098 Hz, volume 255, width 3, hsin, and H2..H16 off. This port gives every harmonic its own four sliders, so the sound is ordinary plugin state. SunVox edits one harmonic at a time through a selector.

Envelope: linear attack and release in 1/256 second, sustain on or off. Modes: HQ (linear interpolation), HQ mono, LQ, LQ mono, HQspline (4-point Catmull-Rom, the SunVox default).

74 sliders, so REAPER 6.74 or newer is required and 6.79 or newer is recommended.

The wavetable rebuild runs in `@slider`, on the audio thread. At the default 8192 samples the offline interpreter took about 0.05 s in the exact modes, doubling each resolution step up to about 1 s at 131072. Fast mode is roughly four times quicker. REAPER's JIT is faster than that interpreter, and a rebuild still blocks. Do not automate harmonics or the resolution during playback. The panel holds the rebuild until the gesture ends, then rebuilds once.

SunVox rebuilds on a worker thread, so a harmonic edit while notes sound is not sample-deterministic there either. Correct FFT is SunVox's hidden option. It uses a proper conjugate mirror instead of SunVox's default odd copy. Default off. The development notes list it as controller 126; the slider comment in the plugin says ctl 127.

## Sliders

All 74 are hidden.

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Volume | 0..256 (128) |
| 2 | Panning | shown −128..128 (0) |
| 3 | Attack | 0..512, in 1/256 s (1) |
| 4 | Release | 0..512, in 1/256 s (512) |
| 5 | Polyphony | 1..32 (8) |
| 6 | Mode | HQ, HQ mono, LQ, LQ mono, HQspline (default) |
| 7 | Sustain | off / on (on) |
| 8 | Spectrum resolution | 4096 .. 131072 (8192) |
| 9..72 | H1..H16 frequency, volume, width, type | four sliders each. H1 defaults 1098 Hz / 255 / 3 / hsin. Others volume 0 |
| 73 | Correct FFT | off / on (off) |
| 74 | Precision | source order / fast / official build (default) |

MIDI note N is SunVox note N. CC123 and CC120 are all notes off and all sound off.

## Panel

`@gfx 640 520`, scaled to the window, HiDPI. Ten main controls, then a 16-row table: frequency in Hz, volume, width, type, and a small spectrum picture (square-root Hz axis). Unused rows are dimmed. The status line describes the cell under the mouse.

On a frequency cell the right-click menu adds Double, Half, and "H1 frequency × harmonic number" for H2..H16. While a gesture is in progress the title says the wavetable will rebuild on release.

The official-build precision mode follows the x86_64 library's FFT and spectrum order, including the twiddle factors baked in at build time from glibc `sin` / `sinf`. The official binary itself still calls the host libm.
