# SunVox Generator, Filter, Distortion, Reverb, DrumSynth, SpectraVoice, FM, Pitch Shifter, WaveShaper, FMX, Vocal Filter, FFT, Analog Generator, Flanger → JSFX (EEL2) ports

> Published with sv-jsfx-ports 0.1.0-beta.1. These are the development notes.
> In this repository the installable plugins are in `SunVox/` (the notes below say `out/` and `jsfx-release/`), panel renders are in `images/`, and this file is `docs/NOTES.md`.
> Paths and a content hash from the machines used while porting have been removed.
> Compile logs, the built EEL2 runner binary, and the scratch scripts under `tests/click_fmx/` are not included. `tests/click_test_fmx.py` is.
> The Reverb+ generator, `tests/test_reverbplus.py`, `tests/render_gfx_reverbplus.py`, `tests/baseline_reverbplus_v2/` and `tests/dbg/sv_table.py` are in the tree. `sv_table.py` reads the SunVox C sources from a checkout at `sunvox_lib/sunvox_lib/` (not shipped). `test_reverbplus.py` compares JSFX to JSFX and does not need that checkout.


Source: https://github.com/maks/sunvox_lib, cloned to `sunvox_lib/` (commit 5794fbd, 2026-09-11; library version 2.1.4).
Ported modules (all in `lib_sunvox/psynth/`): `psynths_generator.cpp` and `psynths_drumsynth.cpp` (instruments),
`psynths_filter.cpp`, `psynths_distortion.cpp` and `psynths_reverb.cpp` (+ `psynths_dc_blocker.cpp`) (effects), plus the
parts of `psynth_dsp.cpp` (renderbuf2output, psmoother) and `psynth_net.cpp` (resampler) that DrumSynth uses.
Third batch: `psynths_spectravoice.cpp` (+ `lib_dsp/dsp_functions.cpp` `fft()`), `psynths_fm.cpp` (instruments) and
`psynths_pitch_shifter.cpp` (effect).
Fourth batch: `psynths_waveshaper.cpp` (effect; the DC blocker is the same one already ported for Reverb).
Fifth batch: `psynths_fm2.cpp` = FMX (instrument, 5-operator FM) with `psynths_adsr.cpp` (its envelope) and the base
wavetables of `psynth_net.cpp` `psynth_get_base_wavetable()`; custom @gfx panel modelled on SpectraVoice's.
FMX update (2026-12-03): MIDI pitch bend (+ Bend range slider) and a saved, editable, file-loadable custom waveform; see
"FMX pitch bend" and "FMX custom waveform" below.
FMX update (2026-12-06): **6 operators** + a DX-style 32-algorithm picker; new slider layout (no back-compat, Jason's call).
See "FMX 6 operators + DX algorithms" below; it supersedes the 5-operator slider numbers in the FMX tables.
Generator update (2026-12-03): @gfx panel with the waveform / envelope pictures and an editor for SunVox's drawn waveform
(32 steps, saved with the project), MIDI pitch bend and a file slider; see "Generator user interface, drawn waveform and pitch bend" below.
Analog Generator (2026-12-03): `psynths_generator2.cpp` (SunVox "Analog generator", internal name generator2) as a polyphonic MIDI
instrument with all 22 controllers, the 15 module options, the drawn wave / harmonics table (editable, saved), pitch bend and a custom panel;
see "Analog Generator" at the end.

## License
`sunvox_lib/sunvox_lib/lib_sunvox/LICENSE` and `sunvox_lib/docs/license/sundog.txt` are both **MIT**:
Copyright (c) Alexander Zolotov / WarmPlace.ru. The source headers call it a "MINIFIED VERSION" of SunVox.
What that means for this port (a derivative work of that code):
- It may be used, modified, redistributed, sold, relicensed, or combined with closed or other-licensed code (e.g. BeatSushi).
- The copyright notice and the MIT permission notice must ship with "all copies or substantial portions". Every .jsfx
  file has it at the end; keep it there, or put it in a LICENSE/credits file when bundling.
- No warranty. "SunVox" is the author's product name, so don't present the port as an official SunVox product.
  The plugin names ("SunVox Generator (port)", "SunVox Filter (port)", "SunVox Distortion (port)", "SunVox Reverb (port)",
  "SunVox DrumSynth (port)", "SunVox SpectraVoice (port)", "SunVox FM (port)", "SunVox Pitch Shifter (port)", "SunVox WaveShaper (port)", "SunVox Analog Generator (port)", ...) make that clear.
- Other third-party code in the repo (e.g. FLAC, used by the prebuilt binary) is not part of the port.

## Files
| path | what |
|---|---|
| `out/SunVox_Generator.jsfx` | Generator (instrument; MIDI in incl. pitch bend, stereo out; left input = FM modulator; @gfx panel with a drawn-waveform editor saved with the project). Generated: edit `tools/generator_template.jsfx` / `tools/generator_ui.eel` / the slider table in `tools/build_generator.py`, then run `python3 tools/build_generator.py` |
| `out/SunVox_Filter.jsfx` | Filter (effect; MIDI note-on resets the LFO, as in SunVox) |
| `out/SunVox_Distortion.jsfx` | Distortion (effect) |
| `out/SunVox_Reverb.jsfx` | Reverb (effect) |
| `out/SunVox_DrumSynth.jsfx` | DrumSynth (instrument; MIDI in, stereo out, no audio input) |
| `out/SunVox_SpectraVoice.jsfx` | SpectraVoice (instrument; MIDI in, stereo out). Generated: edit `tools/spectravoice_template.jsfx`, then run `python3 tools/build_spectravoice.py` |
| `out/SunVox_FM.jsfx` | FM (instrument; MIDI in, stereo out) |
| `out/SunVox_PitchShifter.jsfx` | Pitch shifter (effect; MIDI note-on sets the pitch, as in SunVox) |
| `out/SunVox_WaveShaper.jsfx` | WaveShaper (effect; 256-point drawable curve in a custom @gfx panel; curve stored via @serialize) |
| `out/SunVox_FMX.jsfx` | FMX (SunVox internal name fm2; 5-operator FM instrument; MIDI in incl. pitch bend, stereo out, left input → operator / custom wave; custom wave editor, saved with the project; custom @gfx panel). Generated: edit `tools/fmx_template.jsfx` / `tools/fmx_ui.eel`, then run `python3 tools/build_fmx.py` |
| `out/sunvox_lib/sv_synth.jsfx-inc` | **new shared include** (FM, SpectraVoice): renderbuf2output + psmoother, the SunVox resampler, and an exact port of glibc's `sinf()`. The two older includes are unchanged in this batch |
| `out/sunvox_lib/sv_common.jsfx-inc` | float32 rounding emulation, FTZ, integer helpers, SunVox LCG, noise table, pitch → freq/delta. Extended (append-only) for the new modules: exact unsigned division, LCG with any increment, psynth_rand2, C float→int, uint32 multiply |
| `out/sunvox_lib/sv_tables.jsfx-inc` | tables extracted from the C source by `tools/gen_tables.py`: linear freq table (768), hsin table (256), Generator drawn wave (32) |
| `jsfx-release/` | copy of `out/` + this file (the box wipes folders named `out`; this copy is the one to keep) |
| `tools/drum_noteon_gen.py`, `tools/drum_template.jsfx` | DrumSynth is built from a template plus its 120 note presets, translated mechanically from the C `NOTE_ON` switch (every C `/` becomes `sv_idiv`) |
| `tools/build_spectravoice.py`, `tools/spectravoice_template.jsfx`, `tools/spectravoice_ui.eel` | SpectraVoice generator: adds the 64 harmonic sliders, the int16 FFT phase tables from the C source and the FFT twiddle factors (as exact float32 constants) to the template; since the UI update also the @gfx panel (`spectravoice_ui.eel`) and its generated slider-number dispatch functions |
| `jsfx-release/spectravoice_ui_mock*.png` | offline renders of the SpectraVoice panel (mockups, not REAPER screenshots) |
| `tools/build_fmx.py`, `tools/fmx_template.jsfx`, `tools/fmx_ui.eel` | FMX generator: 122 hidden sliders + the visible file slider 123, the 9 base wavetables of `psynth_get_base_wavetable()` as exact float32 constants (dumped by `ref/svref_fmx_strict --dump-basewaves`), the @gfx panel and its slider dispatch functions |
| `ref/build_fmx.sh`, `ref/svref_fmx.cpp`, `ref/official/svofficial_fmx.c` | FMX references, kept separate from `ref/build.sh` / `svref.cpp` / `svofficial.c` so the other ports' references are untouched: `svref_fmx_strict`, `svref_fmx_fast`, `official/svofficial_fmx` |
| `tests/run_tests_fmx.py`, `tests/ui_test_fmx.py`, `tests/render_gfx_fmx.py` | FMX accuracy tests (→ `tests/results_FMX.md/.csv`; since the bend / wave update also each case against `tests/baseline_fmx_v1/SunVox_FMX_v1.jsfx`), @gfx panel tests (97 checks), offline mockup render (`--editor`, `--bend`, `--mouse X,Y`) |
| `tools/build_generator.py`, `tools/generator_template.jsfx`, `tools/generator_ui.eel` | Generator generator: the slider table (13 original sliders unchanged + 14 / 15 / 16), the generated slider-dispatch functions of the panel, the DSP template (bend, drawn-wave state, @serialize) and the @gfx panel |
| `tests/test_features_generator.py`, `tests/ui_test_generator.py`, `tests/render_gfx_generator.py`, `tests/baseline_generator_v1/` | Generator pitch bend + drawn wave tests (65 checks, incl. "everything else is bit-identical to the previous build"), @gfx panel tests (147 checks), offline mockup render (`--editor`, `--bend`, `--mouse X,Y`, `--state typeN`), the previous Generator build (bit-identity baseline) |
| `jsfx-release/generator_ui_mock*.png` | offline renders of the Generator panel (mockups, not REAPER screenshots): `_mock` (demo), `_default`, `_hover`, `_hidpi`, `_small`, `_wide`, `_types` (all nine waveform pictures), and with the editor open `_editor`, `_editor_mouse`, `_editor_small`, `_editor_wide`, `_editor_hidpi` |
| `tests/test_features_fmx.py`, `tests/baseline_fmx_v1/`, `tests/eel/file_stub.h`, `tools/make_fmx_waves.py` | FMX pitch bend + custom wave tests (52 checks), the previous FMX build (the bit-identity baseline), the `file_*` / `@serialize` stub added to `jsfx_run.c` / `gfx_run.c`, generator of the example waves (`out/FMXWaves/*.wav`) |
| `jsfx-release/fmx_ui_mock*.png` | offline renders of the FMX panel (mockups, not REAPER screenshots); `fmx_ui_mock_editor*.png` show the custom wave editor |
| `out/FMXWaves/` | 8 example single-cycle .wav files + README for REAPER's `Data\FMXWaves` folder (the custom wave file slider) |
| `out/SunVox_FFT.jsfx` | FFT (effect; FFT frequency transformator with spectrum display, see the FFT section). Generated: edit `tools/fft_template.jsfx` / `tools/fft_ui.eel`, then run `python3 tools/build_fft.py` |
| `tools/build_fft.py`, `tools/fft_template.jsfx`, `tools/fft_ui.eel`, `tools/fft_ui_gen.py` | FFT generator (20 hidden sliders, FFT twiddles, libmvec Hann-window table, @gfx metadata) |
| `ref/build_fft.sh`, `ref/svref_fft.cpp` | FFT references (strict / -ffast-math build of the unmodified source, official `sunvox.so` driver `ref/official/svofficial_fft.c` is generated) |
| `tests/run_tests_fft.py`, `tests/ui_test_fft.py`, `tests/render_gfx_fft.py`, `tests/eel/jsfx_run_fft.c`, `tests/eel/gfx_run_fft.c` | FFT accuracy tests (-> `tests/results_FFT.md/.csv`), panel tests, mockup render, runners with native `fft()` |
| `jsfx-release/fft_ui_mock*.png` | offline renders of the FFT panel (mockups, not REAPER screenshots) |
| `out/SunVox_AnalogGenerator.jsfx` | Analog Generator (SunVox internal name generator2; polyphonic subtractive instrument; MIDI in incl. pitch bend, stereo out; drawn wave / harmonics table editor saved with the project; @gfx panel). Generated: edit `tools/analoggen_template.jsfx` / `tools/analoggen_ui.eel` / the slider table in `tools/build_analoggen.py`, then run `python3 tools/build_analoggen.py` |
| `tools/build_analoggen.py`, `tools/analoggen_template.jsfx`, `tools/analoggen_ui.eel` | Analog Generator generator: slider table (42 hidden + file slider 43), generated slider-dispatch / metadata functions of the panel, the DSP template, the @gfx panel |
| `ref/build_gen2.sh`, `ref/svref_gen2.cpp`, `ref/official/svofficial_gen2.c` | Analog Generator references (strict / -ffast-math build of the unmodified source, official `sunvox.so` driver), separate from the other ports' references |
| `tests/run_tests_analoggen.py`, `tests/test_features_analoggen.py`, `tests/ui_test_analoggen.py`, `tests/render_gfx_analoggen.py` | Analog Generator accuracy tests (135 cases -> `tests/results_AnalogGenerator.md/.csv`), pitch bend + table tests (73 checks), @gfx panel tests (122 checks), offline mockup render |
| `jsfx-release/analoggen_ui_mock*.png` | offline renders of the Analog Generator panel (mockups, not REAPER screenshots) |
| `tests/dbg/sv_table.py` | numpy float32 model of SpectraVoice's table build (source order), used while debugging |
| `tools/mit_footer.txt` | the MIT notice appended to each .jsfx |
| `ref/` | C reference renderers (unmodified SunVox sources, and the official prebuilt binary). See `ref/README.md` |
| `tests/` | EEL2 offline runner, test generator/comparator, results. See `tests/README.md` |

## Install in REAPER (not tested in REAPER: no REAPER on this box)
Copy the ten `SunVox_*.jsfx` files **and the `sunvox_lib/` folder** (three .jsfx-inc files) to e.g.
`%APPDATA%\REAPER\Effects\SunVox\` (macOS: `~/Library/Application Support/REAPER/Effects/SunVox/`).
The files use `import sunvox_lib/sv_common.jsfx-inc`. REAPER resolves imports relative to the importing file and to the
Effects root, so keeping the folder next to the .jsfx should work. Not checked in REAPER. If an import fails, put
the .jsfx-inc files next to the .jsfx and drop the `sunvox_lib/` prefix. SpectraVoice has 74 sliders and FMX 123, so they need
REAPER 6.74 or newer (6.79+ recommended: it fixed saving the state of plugins with more than 64 sliders).
FMX can load custom waveform files from `%APPDATA%\REAPER\Data\FMXWaves\` (create it; the example waves are in `out/FMXWaves/`).
The Generator and the Analog Generator read the same folder. The Analog Generator has 43 sliders (REAPER 6.74+, like FMX).

## Accuracy summary (details in `tests/results.md`, 419 cases + WaveShaper 60 in `tests/results_WaveShaper.md`, 1 s each)
There are three things to compare against:
1. **strict ref**: the unmodified C source compiled IEEE-strict (`-O2 -ffp-contract=off`, FTZ/DAZ on, as SunVox sets it).
2. **fast-math ref**: the same source compiled `-O3 -ffast-math -m64`, the flags of SunVox's own x86_64 release builds.
3. **official**: the prebuilt `sunvox_lib/linux/lib_x86_64/sunvox.so` from the repo, driven through its public C API
   (`ref/official/svofficial.c`). It is bit-identical to the fast-math ref in every comparable case
   (29/29 Generator, 150/151 Filter; the exception is the random LFO, see below). For Distortion, Reverb and DrumSynth
   the official binary is NOT always identical to my fast-math build (different gcc version / vectorization), so for
   those three the JSFX "official" mode was derived from the binary's own disassembly (`objdump -d sunvox.so`). So SunVox's real output is the
   -ffast-math one, and the strict ref only exists to check the plain source semantics.

| | vs strict ref | vs official binary |
|---|---|---|
| Generator, Precision = bit-exact | 42/52 bit-identical (31 original cases + 21 drawn-wave cases, all 21 new ones bit-identical). The 10 sine-family cases: max 2.4e-7, RMS ≤ 1.1e-8 | 39/49 bit-identical (all 20 drawn cases comparable; "relnote" is not comparable, as before). The 10 sine-family cases: max 2.4e-7 |
| Filter, Precision = "official build" (default) | (not this mode's target) | **150/151 bit-identical**, plus 151/151 vs the fast-math ref |
| Filter, Precision = "source order" | **151/151 bit-identical** | differs by ≤ ~2.6e-6 (float re-association) |
| Fast (double) mode | Generator max 4.8e-7 (RMS 8e-8); Filter max 2.4e-6 (RMS 5.5e-7) | similar |

What the Generator tests cover: all 9 waveforms, stereo/mono, panning and pan changes, attack/release envelopes,
sustain off (with and without an envelope), polyphony 4 with voice stealing, polyphony 16, duty cycle (square and psin),
extreme pitches (MIDI 0/120/127), FM by input (128, 256), volume changes, 48 and 96 kHz, relnote/finetune.
Since the drawn-wave update 21 more cases play a **drawn waveform** (set through the module curve API in `svofficial` / the strict and
fast references, and through the saved state in the JSFX): random, sine, saw, extremes (-128 / 127), zero, DC, alternating, stereo pan with an envelope,
voice stealing, polyphony 16, FM 256, sustain off, no envelope, relnote / finetune, 48 / 96 kHz, a volume change, the wave edited while notes sound (mono and poly),
switching the type, and a custom drawn wave loaded while a non-drawn type plays. All are bit-identical to the strict build, the fast-math build and the official `sunvox.so`.

What the Filter tests cover: LP/HP/BP/Notch × HQ/LQ, cutoff 300/2000/9000 × resonance 0/900/1500 on noise and saw,
roll-off 12–48 dB, mono modes, exponential freq, mix and volume, response glide, response 0, impulse, the cutoff-0
decay path, all 5 LFO waveforms and all 7 units, set-LFO-phase changes, MIDI note-on phase reset, 48 and 96 kHz.

### Distortion, Reverb, DrumSynth (65 + 38 + 24 cases)
| | vs strict ref (Precision = source order) | vs official binary (Precision = official build, the default) |
|---|---|---|
| Distortion | **61/65 bit-identical**. 4 × type 7 (sin): max 1.2e-7, RMS ≤ 3.6e-9 | **47/65 bit-identical**. 4 × type 7: max 2.4e-7, RMS ≤ 3.4e-8 (libmvec sinf). 9 × types 9/10: max 2.4e-7, RMS ≤ 6.1e-8 (rcpps/rsqrtps, see below). 5 noise cases: not comparable (clock-seeded noise) |
| Reverb | **38/38 bit-identical** | **38/38 bit-identical** |
| DrumSynth | **24/24 bit-identical** | **23/24 bit-identical**. The 22050 Hz case is not comparable (the library renders rates below 44.1k as 44.1k, see below) |
| Fast (double) mode | Distortion max 3.1e-5 (RMS ≤ 3.1e-6; overflow types near the wrap point, otherwise ≤ 1e-7); Reverb max 1.9e-6 (RMS ≤ 7.2e-7); DrumSynth max 1.0e-6 (RMS ≤ 5.3e-8) | similar |

What the Distortion tests cover: all 11 types at power 0/64/128/200/256 on a hot (±2) 20 Hz–20 kHz sweep and on ±1.5
noise, bit depths 1–16, sample-rate reduction (100 Hz … 44098 Hz and 44100 = off), noise 32/100/256, volume 0/64/200/256,
float32-subnormal input, controller changes mid-stream, 48 and 96 kHz.

What the Reverb tests cover: impulses, a 0.25 s noise burst with its tail, sweep and noise; every mode (HQ, HQ mono, LQ,
LQ mono) × every all-pass setting (off / on / improved); room size 0/1/64/128; random seed 1/12345/32768; freeze (static
and toggled); damp 0/256; feedback 0/128; width 0/100; dry 0/100 with wet 256/80; subnormal input; 48 and 96 kHz (incl.
room 128 + seed at 96 kHz = the largest buffers); a run of controller changes (room, seed, all-pass, mode, damp, width,
feedback) while playing.

What the DrumSynth tests cover: every note class (C … B) in every octave 0–9 (all 120 presets), a velocity-varied groove
at polyphony 1 (stealing), 4 and 8, repeated hits on one note, non-default tone/length/power/volume, global and per-drum
panning, controller changes during notes (exercises the 100 Hz volume smoother), volume 0, 48/96 kHz and 22050 Hz
(the resampler), controller changes at 48 kHz.

### SpectraVoice, FM, Pitch shifter (48 + 29 + 33 cases)
| | vs strict ref (Precision = source order) | vs official binary (Precision = official build, the default) |
|---|---|---|
| SpectraVoice | **48/48 bit-identical** | **46/48 bit-identical**. Not comparable: a harmonic edited mid-note (the official engine rebuilds the table in a worker thread, so the switch time is not deterministic: 512 frames differ) and 22050 Hz (library renders < 44.1k as 44.1k) |
| FM | **29/29 bit-identical** | **28/29 bit-identical**. Not comparable: 22050 Hz (same library behaviour) |
| Pitch shifter | **33/33 bit-identical** | **30/33 bit-identical**. Not comparable: 22050 Hz, and 2 cases where "bypass if pitch=0" is preset (the API can only send it as an event, so the official run starts with the processed→original crossfade); their twins with the same setting sent as an event at t=0 are bit-identical |
| Fast (double) mode | SpectraVoice max 9.2e-5 (RMS ≤ 3.7e-6: ±1 int16 step in the table); FM max 1.2e-4 (RMS ≤ 1.2e-5; self-modulation 256, where 16π·sin amplifies tiny phase differences); Pitch shifter max 2.4e-7 | similar |

The two SunVox builds really differ for SpectraVoice and FM: strict vs official max 1.7e-4 (SpectraVoice: the float FFT
lands ±1 int16 step differently in some table entries) and 1.9e-5 (FM). Each Precision mode matches its own target
bit-for-bit. My own `-O3 -ffast-math` build matches the official binary for FM (29/29) and the Pitch shifter, but not for
SpectraVoice (newer gcc vectorizes the FFT differently); the JSFX follows the official binary.

What the SpectraVoice tests cover: the default sound, all 5 modes, all 19 harmonic types (each paired with a second
harmonic of another type), all 6 spectrum resolutions (4096…131072, incl. a metal harmonic), Correct FFT on (twice),
all 16 harmonics in use (at 8192 and 65536), edge frequencies (0, 1, 21000, 22050 Hz, width 0/255), no envelope with
sustain on/off, envelopes, sustain off, polyphony 1 (stealing) and 32, pan/volume changes, extreme pitches, a mid-note
harmonic edit, 48/96/22.05 kHz.

What the FM tests cover: default, all 4 modes with panning, self-modulation 1/64/256, frequency ratios (0/1, 1/0, 2/3,
16/16, 1/7, 0/0), M.scaling 1–4, zero and long envelope times, sustain 0 with a hot modulator, M.volume 0, polyphony 1
(stealing) and 16, controller changes while playing (incl. mode), extreme pitches, 48/96/22.05 kHz (the resampler).

What the Pitch shifter tests cover: ±5/7/12/24 semitones and +0.1 semitone on a sweep, +7 on saw/noise/burst/impulses,
all 4 modes, pitch scale 0/50/200 %, feedback 128/256, grain size 0/16/256, the three "bypass if pitch=0" settings with
pitch changes through 0, volume changes, MIDI notes, 48/96/22.05 kHz.


### WaveShaper (60 cases)
| | vs strict ref (Precision = source order) | vs official binary (Precision = official build, the default) |
|---|---|---|
| WaveShaper | **60/60 bit-identical** | **59/60 bit-identical**. Not comparable: 22050 Hz (library renders < 44.1k as 44.1k) |
| Fast (double) mode | max 1.6e-5 (RMS ≤ 2.0e-6) | similar |

The official x86_64 binary is bit-identical to a `-ffast-math` build of the source in 59/60 cases (the 22050 Hz case
aside). Official mode follows that order: the DC blocker is `(y*pole - x[-1]) + x`, and HQ interpolation computes
`1-frac` as `(1-v)+iv` (not `1-(v-iv)`); the non-symmetric path subtracts 32768 from `res1*(1-frac)` before adding
`res2*frac`. Each Precision mode matches its own target bit-for-bit. Shared includes were not changed.

What the WaveShaper tests cover: the default linear curve on sweep / noise / saw / impulse / subnormal input; all 4
modes × Symmetric on/off; Input / Mix / Output volume including 0 and 512; DC blocker off; custom curves (invert, clip,
S-curve, all-max, all-zero, step, random, shape[0]≠0, shape[128]≠32768) in HQ symmetric and non-symmetric, plus LQ and
HQmono; DC-producing curves with the blocker on and off (burst + tail); mid-stream controller changes and a mid-stream
curve change; 48 / 96 / 22.05 kHz.

### FMX (92 cases, `tests/results_FMX.md`)
| | vs strict ref (Precision = source order) | vs official binary (Precision = official build, the default) |
|---|---|---|
| FMX | **92/92 bit-identical** | **88/88 bit-identical**. Not comparable: 3 noise cases (the official binary seeds the noise from the clock) and 22050 Hz (library renders < 44.1k as 44.1k) |
| Fast (double) mode | max 3.4e-5 without feedback / self-modulation changes; up to 1.1 (full scale) with feedback or phase+ self-modulation: operator feedback is chaotic, so a 1-ulp difference grows into a different (but equally valid-sounding) waveform. Use the default | similar |

After the pitch bend / custom wave update: with the bend at centre the output is **bit-identical to the previous FMX build**
in all three Precision modes over all 92 cases (92/92 exact, 92/92 fast, 92/92 official; `tests/baseline_fmx_v1/`), so every
number above is unchanged: exact vs strict 92/92, official vs official sunvox.so 88/88 (+ 89/92 vs the fast-math build),
fast mode max error 1.14 (the chaotic feedback cases). `tests/test_features_fmx.py` (52 checks) covers the new features.

The two SunVox builds differ for FMX in 17 cases (frequency modulation, add mode, phase+, any resampled rate, 48/96 kHz).
The official binary is NOT always the same as my `-ffast-math` build (89/92), so the official mode follows the binary's
own disassembly (`objdump -d sunvox.so`, `fm2_op_gen` is an exported symbol): frequency modulation computes
`(feedback·fbv + 1) + input` in the loops without smoothing but `(input + feedback·fbv) + 1` in the smoothing loop;
add mode is `(w0·(1−l) + buf) + w1·l`; phase+ self-modulation in the "empty input" loop is `v·(env·selfmod)`, everywhere
else `(v·env)·selfmod`. My fast-math build hoists `env·selfmod` in one more loop and reorders the smoothing-loop FM.
Inputs are tested with L = R and a silent first block, because the JSFX hears its input one host block late (REAPER
gives @block no input; tests feed the JSFX the input one block early).

What the FMX tests cover: the default patch; all 9 base waveforms; all 12 modulation types with feedback + self-modulation,
each also with feedback / self-modulation changes (the smoothing loops); complex and additive routings; all 12 envelope
curves (incl. sin, rect, bit curves); sustain repeat; pedal; envelope / volume key scaling and velocity sensitivity;
constant pitch and freq multipliers (0 and 32); live controller changes (phase, freq mul, volume, ADR, sustain, routing,
waveform, constant pitch, noise filter); polyphony 1 / 2 / 6 / 32 with stealing; stereo + panning; all 6 module sample
rates + changes (resampler); host 48 / 96 / 22.05 kHz; noise and the noise filter; audio input → operator 4 / 5; input
capture (continuous, single cycle, as a modulator); retriggered notes with all 4 ADSR smooth modes; envelope gain;
zero attack/decay/release; dense chords. 1 s each, 256-frame blocks.

### Why some cases are not bit-identical
- **Generator sine family (sin, hsin, asin, psin): sinf().** The source calls `sinf()`. A strict compile uses glibc's
  scalar `sinf`, which is not correctly rounded. EEL2 only has a double `sin()`, so the JSFX computes `(float)sin(x)`,
  which differs by 1 ulp on 27,180 of the 2^21 possible phase values. The official binary is different again: gcc's
  `-O3 -ffast-math` vectorizes the render loop and calls glibc **libmvec** `_ZGVbN4v_sinf` (4 lanes at a time, with a
  scalar tail whose length depends on the render-chunk size). `nm -D sunvox.so` shows that import. Emulating it exactly
  would mean porting libmvec's SSE sinf and knowing the host's block segmentation, so I didn't. Error ≤ 2.4e-7 (≈ 1–2
  float ulp, about −132 dBFS) in ≤ 3% of samples. The strict and fast-math refs differ from each other in exactly
  these cases. A side effect: the sine output of real SunVox depends on the platform's math library.
- **SpectraVoice official build: FFT and spectrum operation order** (from `objdump -d sunvox.so`, `fft(unsigned, float*,
  float*, int)` and the inlined `recalc_samples()`). gcc `-ffast-math` (a) narrows `(float)sin((double)theta)` to
  `sinf(theta)` for `wpi` (wtemp keeps the double `sin`), (b) evaluates the butterfly as
  `fr[j] = (fr[i] + wi·fi[j]) − wr·fr[j]`, `fr[i] = (fr[i] + wr·fr[j]) − wi·fi[j]` (the source forms `tr` first),
  (c) runs the twiddle recurrence as `wi = wi·(1+wpr) + wr·wpi`, (d) turns `x / 32767` into `x · (float)(1/32767)` and the
  metal fade-in `i / fadein` into `i · (1/fadein)`. Precision 2 does exactly that. The twiddle factors are baked into the
  .jsfx as exact float32 constants (computed with glibc's `sin`/`sinf` on this box by `tools/build_spectravoice.py`), so
  the JSFX does not depend on the host's math library. The official binary does: its `sinf()` comes from the host libm.
- **SpectraVoice table rebuilds are asynchronous in SunVox.** A harmonic/resolution change starts `recalc_samples()` in
  a worker thread (`spectravoice_recalc_proc`, polling every 100 ms). Audio rendered meanwhile still uses the old
  table, and in the render call where the rebuild finishes the switch point depends on thread timing. The JSFX
  rebuilds synchronously in @slider (the new table applies from the next block). It matches the refs, whose thread
  stub runs the rebuild immediately.
- **FM official build.** x86_64 = `-O3 -ffast-math` with `CPUMARK` 10, i.e. FM_HQ32: float envelope tables and four scalar
  `sinf@plt` calls per voice-sample (no libmvec in FM). The table builder is vectorized as a float induction (4 lanes
  started at y1, y1+d, (y1+d)+d, …, each stepping by 4d, leftovers restarting at y1 + (n&~3)·d), and the modulation is
  evaluated as `sin(sin(M)·(mvol·16π) + C)`, with self-modulation `sin(sin(M)·(selfmod·2π/32) + M)`. Precision 2
  reproduces both. `sinf()` itself is glibc 2.41's generic algorithm (`s_sinf.c`, `reduce_fast`, `__sincosf_table`),
  ported to EEL2 in `sv_synth.jsfx-inc` (constants written as integer mantissa × 2^e). A C transcription of that
  algorithm differs from this box's (FMA) glibc `sinf` in 2 of the 2.2·10^9 floats in [−60, 60); the EEL2 version was
  checked against the C transcription on 2M inputs. `(float)sin(double)` would differ in 0.12% of inputs. Like SpectraVoice, the official FM output depends on the host's glibc `sinf`.
- **Pitch shifter.** All three references are identical (integer / plain float code that `-ffast-math` leaves in
  source order), so "source order" and "official build" are the same mode here.
- **Filter -ffast-math order.** gcc evaluates `inp - low - q*d/1024` as `(inp - q*d/1024) - low` and folds the notch sum
  `high + low` back to `inp - q*d/1024`. The default Precision mode reproduces exactly that, which is why it matches the
  official binary bit-for-bit. "Source order" matches a strict compile. They differ by up to ~2.6e-6.
- **Filter random LFO vs official (1 case).** The random LFO uses lib_sundog's global `pseudo_random()` state. In the full
  engine, other code consumes that state before the Filter does, so the sequence starts at an unknown point. The JSFX
  (and the strict/fast refs) start at the library's seed (1). Same algorithm, different starting point.
- **Distortion type 7 (saturation+foldback(sin)): sinf().** Same story as the Generator's sine waves: strict glibc
  scalar `sinf` vs EEL2's double `sin()` (1 ulp on some inputs), and the official binary's vectorized libmvec `sinf`.
- **Distortion types 9 and 10 (saturation4/5) vs official: approximate reciprocals.** `-O3 -ffast-math` vectorizes these
  loops and replaces `x / y` and `sqrtf()` with `rcpps` / `rsqrtps` (+ one Newton–Raphson step) — visible in
  `objdump -d sunvox.so` and in my own fast build. The 12-bit hardware estimate those start from is not specified bit-exactly
  by Intel/AMD (it differs between CPU vendors), so the official output for these two types depends on the CPU it runs on.
  The JSFX keeps the exact division / square root: identical to the strict ref, within 2.4e-7 of the official binary.
- **Distortion noise vs official: wall-clock seed.** The noise LCG (`psynth_rand2`) is seeded at module creation from
  `stime_ns()` + module number·49157 + id·3079, so no two SunVox runs produce the same noise. The JSFX seeds with 0 (as
  the refs, whose `stime_ns()` stub returns 0) and consumes the sequence exactly as SunVox does (left channel's block, then
  the right's, per render call), so it matches the refs bit-for-bit. The official binary's noise is the same algorithm
  with an unknowable seed.
- **Distortion operation order.** The "official build" mode differs from "source order" only in the noise stage:
  gcc computes `out * (1 + r·noise/2^23)` instead of `out + r/32768·(noise/256)·out`.
- **Reverb operation order.** The official binary computes the 5 Hz DC blocker as `(y·pole − x[-1]) + x` (source:
  `x − x[-1] + y·pole`); everything else is in source order. My own `-O3 -ffast-math` build (newer gcc) additionally
  re-associates the "improved" all-pass chain, so it disagrees with the official binary in the all-pass = 2 cases, while
  the JSFX matches the official binary there.
- **DrumSynth operation order.** Only the resampler's 4-point spline is re-associated in the official binary
  (`((mu/2·(3(v1−v2) + (v3−v0)) − (5v1+v3)/2) + (2v2+v0))·mu …`); the drum synthesis itself is integer maths and
  matches in every mode.
- **DrumSynth at 22050 Hz vs official.** The official sunvox.so's output at 22050 Hz is sample-identical to its output at
  44100 Hz (checked), i.e. the library runs its engine at 44.1 kHz when asked for a lower rate. That is library behaviour
  outside the published module source (`sv_init` isn't in the repo). The module source resamples 44.1k → 22.05k, and the
  JSFX does that (bit-identical to both refs).
- **API reachability (Distortion Freq).** Controllers with more than 32768 steps can't take every value through the API:
  the event scale is 0..0x8000, so Freq 0..44100 can only be set to `44100·s >> 15`. 3000, 5000, 6000, 44099 are
  unreachable. The tests use the nearest reachable values (2999, 4999, 5999, 44098); the JSFX slider itself accepts any
  integer 0..44100 like SunVox's own UI.
- Not compared against official: the finetune case (finetune is a module property the API can't set), and extreme
  pitches (MIDI 127 → SunVox note 128, which the API reserves for note-off). Both are bit-identical vs the refs.

### How the official binary was driven (`ref/official/svofficial.c`)
`sv_init(OFFLINE|AUDIO_FLOAT32|ONE_THREAD)`, master volume 256, Generator → Output, or Input → Filter → Output with
`sv_audio_callback2` (Input at volume 256 is a pure float copy; it also needs `sv_update_input()`). Distortion and Reverb
are driven like the Filter (Input → module → Output); DrumSynth like the Generator. Events are sent
between `sv_audio_callback` calls, so they land on chunk starts. Pitfalls I found:
- `sv_set_module_ctl_value()` always round-trips through the 0..0x8000 event scale with truncation. Filter Freq 2000
  becomes 1999. The harness instead sends raw controller events with the smallest scaled value that maps exactly.
- A new note on a busy track cuts that track's note, so each sounding note gets its own track.
- The API can't create a module with preset controllers: they arrive as events, and the Filter then glides to them. For
  the Filter, the official binary, the fast-math ref and the JSFX therefore all render the same "API-mode" spec:
  defaults, initial controllers at t=0, 51200 silent frames, then the test, with the lead-in trimmed.
  Same-time controller events are applied in sending order. "Set LFO phase" depends on the LFO unit, and JSFX applies all
  simultaneous slider changes at once, so the harness sends ctl 10 last.
- SpectraVoice, FM: driven like the Generator; Pitch shifter like the Filter, but with direct renders (no API mode
  needed: nothing glides). SpectraVoice's harmonics are set the SunVox way, with events: ctl 8 selects the harmonic,
  9..12 write it, and the hidden ctl 126 "correct FFT" is a raw event. Because SpectraVoice builds its table in a worker
  thread, its official runs get `preroll 1024` (silent frames first) and `settle 300` (wait 300 ms after every callback
  that sent controller events). In the refs the thread stub runs the rebuild synchronously.
- "Bypass if pitch=0" (Pitch shifter) set before SETUP_FINISHED starts in bypass; sent as an event it crossfades
  there first. The API can only send events, so those two cases also have twins that send the setting at t=0 everywhere.

## Controller mapping (SunVox controller index → JSFX slider)
Generator (`SunVox_Generator.jsfx`)
| SunVox ctl | name | range (SunVox units) | slider |
|---|---|---|---|
| 0 | Volume | 0..256, default 128 | 1 `sv_vol` |
| 1 | Waveform | triangle, saw, square, noise, drawn, sin, hsin, asin, psin | 2 `sv_type` |
| 2 | Panning | 0..256, shown −128..128 | 3 `sv_pan_ui` −128..128 (internally +128) |
| 3 | Attack | 0..512 (1/256 s) | 4 `sv_attack` |
| 4 | Release | 0..512 (1/256 s) | 5 `sv_release` |
| 5 | Polyphony | 1..16, default 8 | 6 `sv_poly` |
| 6 | Mode | stereo / mono, default mono | 7 `sv_mode` |
| 7 | Sustain | off / on, default on | 8 `sv_sustain` |
| 8 | Freq. modulation by input | 0..256 | 9 `sv_fm` (modulator = left input) |
| 9 | Duty cycle | 0..1022, default 511 | 10 `sv_duty` |
| (module property) | Relative note | | 11 `sv_relnote` |
| (module property) | Finetune | | 12 `sv_finetune` |
| — | Precision | bit-exact / fast (double) | 13 `sv_prec` |
| — | Bend range (new) | 0..24 semitones, default 2 | 14 `sv_bendrange` (hidden: the panel shows it) |
| — | Drawn wave revision (new) | 0..16777215 | 15 `sv_cwrev` (hidden: bumped by every wave edit so REAPER sees a change / dirty project) |
| — | Wave file (new) | file slider on `Data/FMXWaves` | 16 (the one visible native slider row) |
| (curve) | Drawn waveform | 32 × int8 (-128..127; SunVox chunk 0, `float*127` in the curve API) | not a slider: saved with `@serialize` |

Filter (`SunVox_Filter.jsfx`)
| SunVox ctl | name | range | slider |
|---|---|---|---|
| 0 | Volume | 0..256 | 1 `sv_vol` |
| 1 | Freq | 0..14000 Hz | 2 `sv_freq` (sqr-shaped slider; value is linear Hz like SunVox) |
| 2 | Resonance | 0..1530 | 3 `sv_res` |
| 3 | Type | LP, HP, BP, Notch | 4 `sv_type` |
| 4 | Response | 0..256, default 8 | 5 `sv_resp` |
| 5 | Mode | HQ, HQ mono, LQ, LQ mono | 6 `sv_mode` |
| 6 | Impulse | 0..14000 Hz (acts on change) | 7 `sv_imp` |
| 7 | Mix | 0..256 | 8 `sv_mix` |
| 8 | LFO freq | 0..1024, default 8 | 9 `sv_lfo_freq` |
| 9 | LFO amp | 0..256 | 10 `sv_lfo_amp` |
| 10 | Set LFO phase | 0..256 (acts on change and on MIDI note-on) | 11 `sv_lfo_phase` |
| 11 | Exponential freq | off/on | 12 `sv_exp` |
| 12 | Roll-off | 12/24/36/48 dB | 13 `sv_rolloff` |
| 13 | LFO freq unit | Hz·0.02, ms, Hz, tick, line, line/2, line/3 | 14 `sv_lfo_unit` |
| 14 | LFO waveform | sin, saw, saw2, square, random | 15 `sv_lfo_wave` |
| (project setting) | Ticks per line | default 6 | 16 `sv_tpl` (BPM comes from the host tempo, rounded to an integer) |
| — | Precision | source order / fast (double) / official build (default) | 17 `sv_prec` |

Distortion (`SunVox_Distortion.jsfx`)
| SunVox ctl | name | range (SunVox units) | slider |
|---|---|---|---|
| 0 | Volume | 0..256, default 128 | 1 `sv_vol` |
| 1 | Type | clipping, foldback, foldback2, foldback3, overflow, overflow2, saturation+foldback, saturation+foldback(sin), saturation3, saturation4, saturation5 | 2 `sv_type` |
| 2 | Power | 0..256, default 0 | 3 `sv_power` |
| 3 | Bit depth | 1..16, default 16 | 4 `sv_bits` |
| 4 | Freq (sample-and-hold rate) | 0..44100 Hz, default 44100 (= off) | 5 `sv_freq` (sqr-shaped slider, linear Hz) |
| 5 | Noise | 0..256 | 6 `sv_noise` |
| — | Precision | source order / fast (double) / official build (default) | 7 `sv_prec` |

Signal chain per sample: bit-crush (`(int)(x·32768)`, clamp, arithmetic shift by 16 − bits) → sample-and-hold
(32-bit phase, `delta = (freq<<32)/srate`, active when Freq < 44100) → type shaping with
`limit = ((256 − min(power,255))<<7)/32768`, types 6–10 mixed with power/256 → volume/128 → noise
(`out += out·r/32768·noise/256`, r from psynth_rand2). SunVox engine ≥ 2.1.0.2 rules (max_val = 1.0).

Reverb (`SunVox_Reverb.jsfx`)
| SunVox ctl | name | range | slider |
|---|---|---|---|
| 0 | Dry | 0..256, default 256 | 1 `sv_dry` |
| 1 | Wet | 0..256, default 40 | 2 `sv_wet` |
| 2 | Feedback | 0..256, default 256 | 3 `sv_fb` (comb feedback = (179 + 71·fb/256)/256) |
| 3 | Damp | 0..256, default 128 | 4 `sv_damp` (one-pole LP in the combs, cutoff (256−damp)·128+128 Hz) |
| 4 | Stereo width | 0..256, default 256 | 5 `sv_width` |
| 5 | Freeze | off / on | 6 `sv_freeze` (feedback 1, no damping) |
| 6 | Mode | HQ, HQ mono, LQ, LQ mono | 7 `sv_mode` |
| 7 | All-pass filter | off, on, on (improved); default on | 8 `sv_allpass` |
| 8 | Room size | 0..128, default 16 | 9 `sv_room` (delay lengths × max(1,room)/16) |
| 9 | Random seed | 0..32768, default 0 | 10 `sv_seed` (0 = classic Freeverb lengths) |
| — | Precision | source order / fast (double) / official build (default) | 11 `sv_prec` |

Structure: 8 combs + 4 all-passes per channel, base lengths 1116 1188 1277 1356 1422 1491 1557 1617 / 556 441 341 225
(right channel +23), each `((base·max(1,room))·delta >> 11)/16` with `delta = (srate<<11)/44100` (= 2048 at 44.1 kHz).
Seed > 0: base = base/2 + rand % base, from lib_sundog's LCG seeded with the controller value (combs L, combs R,
all-passes L, all-passes R, in that order). Wet gain = wet/256, ×2 in LQ, ×4 when the all-pass is off or "improved".
The stereo-width mix updates the left output before computing the right one from it; that SunVox quirk is kept.

DrumSynth (`SunVox_DrumSynth.jsfx`)
| SunVox ctl | name | range | slider |
|---|---|---|---|
| 0 | Volume | 0..512, default 256 | 1 `sv_vol` |
| 1 | Panning | 0..256, shown −128..128 | 2 `sv_pan_ui` |
| 2 | Polyphony | 1..8, default 4 | 3 `sv_poly` |
| 3 | Bass volume | 0..512, default 200 | 4 `sv_bd_vol` |
| 4 | Bass power | 0..256, default 256 | 5 `sv_bd_power` |
| 5 | Bass tone | 0..256, default 64 | 6 `sv_bd_tone` |
| 6 | Bass length | 0..256, default 64 | 7 `sv_bd_len` |
| 7 | Hihat volume | 0..512, default 256 | 8 `sv_hh_vol` |
| 8 | Hihat length | 0..256, default 64 | 9 `sv_hh_len` |
| 9 | Snare volume | 0..512, default 256 | 10 `sv_sd_vol` |
| 10 | Snare tone | 0..256, default 128 | 11 `sv_sd_tone` |
| 11 | Snare length | 0..256, default 64 | 12 `sv_sd_len` |
| 12 | Bass panning | 0..256, shown −128..128 | 13 `sv_bd_pan_ui` |
| 13 | Hihat panning | 0..256, shown −128..128 | 14 `sv_hh_pan_ui` |
| 14 | Snare panning | 0..256, shown −128..128 | 15 `sv_sd_pan_ui` |
| — | Precision | source order / fast (double) / official build (default; affects only the resampler at rates ≠ 44.1k) | 16 `sv_prec` |

Note mapping (SunVox note n = MIDI note, clamped 0..119; octave = n/12, nn = n%12):
| nn | sound | what changes |
|---|---|---|
| 0–3 (C, C#, D, D#) | bass drum | octave 0–9 = 10 oscillator/envelope presets; C#/D/D# add 50/200/400 samples to the envelope |
| 4–6 (E, F, F#) | hi-hat | white noise; octave = envelope preset; E: 1 highpass stage, F: 2 stages, F#: 2 stages and a ¼-length envelope |
| 7–11 (G, G#, A, A#, B) | snare | noise through an integer state-variable filter: G# high-pass output, G/A/A#/B band-pass; A uses Q 40000 (others 20000); A# / B use the 2nd noise generator (LCG + 12, `& 32767`) restarted from 0 / 1 on every hit; octave = filter/envelope preset |
Velocity: `vol = ctl_volume · (midivel→0..256 · drum volume / 256) / 2`, then SunVox's per-voice volume/pan with the
100 Hz smoother (psynth_renderbuf2output). Note-off is ignored (SunVox's DrumSynth has no NOTE_OFF handler).

SpectraVoice (`SunVox_SpectraVoice.jsfx`)
| SunVox ctl | name | range (SunVox units) | slider |
|---|---|---|---|
| 0 | Volume | 0..256, default 128 | 1 `sv_vol` |
| 1 | Panning | 0..256, shown −128..128 | 2 `sv_pan_ui` −128..128 |
| 2 | Attack | 0..512 (1/256 s), default 1 | 3 `sv_attack` |
| 3 | Release | 0..512, default 512 | 4 `sv_release` |
| 4 | Polyphony | 1..32, default 8 | 5 `sv_poly` |
| 5 | Mode | HQ, HQmono, LQ, LQmono, HQspline (default) | 6 `sv_mode` |
| 6 | Sustain | off/on, default on | 7 `sv_sustain` |
| 7 | Spectrum resolution | 0..5 = 4096…131072 samples, default 1 (8192) | 8 `sv_res` |
| 8 + 9..12 | Harmonic selector + freq (0..22050 Hz) / volume (0..255) / width (0..255) / type (0..18) of the selected harmonic, stored in hidden data chunks | sliders 9..72: `hN_freq`, `hN_vol`, `hN_width`, `hN_type` for N = 1..16 (H1 defaults 1098 Hz / 255 / 3 / hsin; H2..H16 volume 0 = unused) |
| 126 (hidden) | Correct FFT (proper conjugate mirror instead of SunVox's default odd copy) | off (default) / on | 73 `sv_correct_fft` |
| — | Precision | source order / fast (double) / official build (default) | 74 `sv_prec` |

Harmonic types (slider value = SunVox value): 0 hsin, 1 rect, 2 org1, 3 org2, 4 org3, 5 org4 (organ: 8 clones at
harmonic multiples, org2–4 widening by 2/4/8 per clone), 6 sin, 7 random (8 random spikes seeded by the width),
8 triangle1, 9 triangle2, 10–13 overtones1–4 (16 clones, volume ×0.8/0.6/0.5/0.25 per clone), 14–17 overtones1+–4+
(same, widening by 8/9/10/11), 18 metal (sparse random partials around the frequency, fade-in at the bottom of the
spectrum). Why one slider per value instead of SunVox's selector: the whole sound becomes ordinary plugin state
(saved, recalled, automatable) without @serialize, and nothing depends on the order in which sliders are restored.

FM (`SunVox_FM.jsfx`)
| SunVox ctl | name | range (SunVox units) | slider |
|---|---|---|---|
| 0 | C.Volume | 0..256, default 128 | 1 `sv_cvol` |
| 1 | M.Volume | 0..256, default 48 | 2 `sv_mvol` |
| 2 | Panning | 0..256, shown −128..128 | 3 `sv_pan_ui` |
| 3 | C.Freq ratio | 0..16, default 1 (0 = half) | 4 `sv_cmul` |
| 4 | M.Freq ratio | 0..16, default 1 | 5 `sv_mmul` |
| 5 | M.Self-modulation | 0..256, default 0 | 6 `sv_selfmod` |
| 6–9 | C.Attack / Decay / Sustain / Release | 0..512 / 0..512 / 0..256 / 0..512, defaults 32/32/128/64 | 7–10 `sv_ca` `sv_cd` `sv_cs` `sv_cr` |
| 10–13 | M.Attack / Decay / Sustain / Release | same ranges and defaults | 11–14 `sv_ma` `sv_md` `sv_ms` `sv_mr` |
| 14 | M.Scaling per key | 0..4, default 0 | 15 `sv_mscale` |
| 15 | Polyphony | 1..16, default 4 | 16 `sv_poly` |
| 16 | Mode | HQ, HQmono (default), LQ, LQmono | 17 `sv_mode` |
| — | Precision | source order / fast (double) / official build (default) | 18 `sv_prec` |

Pitch shifter (`SunVox_PitchShifter.jsfx`)
| SunVox ctl | name | range (SunVox units) | slider |
|---|---|---|---|
| 0 | Volume | 0..512, default 256 | 1 `sv_vol` |
| 1 | Pitch | 0..1200, shown −600..600 (semitone = 10), default 0 | 2 `sv_pitch_ui` −600..600 (internally +600) |
| 2 | Pitch scale | 0..200 %, default 100 | 3 `sv_scale` |
| 3 | Feedback | 0..256, default 0 | 4 `sv_fb` |
| 4 | Grain size | 0..256, default 64 | 5 `sv_grain` |
| 5 | Mode | HQ (default), HQmono, LQ, LQmono | 6 `sv_mode` |
| 6 | Play original if pitch = 0 | off, slow transition, fast transition | 7 `sv_ret` |
| — | Precision | source order / fast (double) / official build (default; identical to source order here) | 8 `sv_prec` |

WaveShaper (`SunVox_WaveShaper.jsfx`). All 8 sliders are hidden in REAPER's default panel and edited in the @gfx
panel (see below). The 256-point curve is not a slider: it is stored with the project via `@serialize` (`file_mem` of
256 uint16 values). A hidden `sv_curve_rev` slider is incremented on curve edits so `slider_automate` / undo still fire.
| SunVox ctl | name | range (SunVox units) | slider |
|---|---|---|---|
| 0 | Input volume | 0..512, default 256 | 1 `sv_invol` |
| 1 | Mix | 0..256, default 256 | 2 `sv_mix` |
| 2 | Output volume | 0..512, default 256 | 3 `sv_outvol` |
| 3 | Symmetric | off / on, default on | 4 `sv_sym` |
| 4 | Mode | HQ (default), HQmono, LQ, LQmono | 5 `sv_mode` |
| 5 | DC blocker | off / on, default on | 6 `sv_dc` |
| — | Precision | source order / fast (double) / official build (default) | 7 `sv_prec` |
| — | Curve revision (hidden; bumped on curve edits) | 0..16777215 | 8 `sv_curve_rev` |

### FMX (`SunVox_FMX.jsfx`, SunVox internal name fm2)
**Since 2026-12-06 the layout is the 6-operator one (see "FMX 6 operators + DX algorithms"): 9 + 6p + (op−1) per operator
parameter, output masks 135..139, env gain 140, sliders 142 precision / 143 bend / 144 revision / 145 file; the table
below is the old 5-operator (= SunVox) numbering, still used by the SunVox references and the 5-op baseline.**
Slider n = SunVox controller n−1, so SunVox's own numbering carries over. Sliders 1..122 are hidden (edited in the @gfx
panel) but are normal sliders: saved with the project and automatable. Sliders with a signed display store SunVox's raw
value minus the offset (Panning −128..128 = raw 0..256; Env/Vol scaling and Velocity sens. −128..128 = raw 0..256;
Constant pitch −8192..8192 = raw 0..16384, 64 per semitone).
| SunVox ctl | slider | name / range (default) |
|---|---|---|
| 0 | 1 `sv_vol` | Volume 0..32768 (16384) |
| 1 | 2 `sv_pan_ui` | Panning −128..128 (0) |
| 2 | 3 `sv_srate` | Sample rate: 8000 / 11025 / 16000 / 22050 / 32000 / 44100 (default) / native |
| 3 | 4 `sv_poly` | Polyphony 1..32 (4) |
| 4 | 5 `sv_stereo` | Channels mono (default) / stereo |
| 5 | 6 `sv_in2op` | Input → Operator: off / 1..5 |
| 6 | 7 `sv_capture` | Input → Custom waveform: off / single cycle / continuous |
| 7 | 8 `sv_smooth` | ADSR smooth transitions 0..3 (2) |
| 8 | 9 `sv_nfilter` | Noise filter 0..32768 (32768 = off) |
| 9 + 5p + (op−1) | 10 + 5p + (op−1) | operator op (1..5), parameter p: 0 volume, 1 attack ms, 2 decay ms, 3 sustain level, 4 release ms, 5/6/7 A/D/R curve, 8 sustain (off/on/repeat; op 5 default on), 9 pedal, 10 env scaling, 11 vol scaling, 12 velocity sens. (64), 13 waveform (custom, triangle, triangle³, saw, saw³, square, sin (default), hsin, asin, sin³), 14 noise, 15 phase, 16 freq mul (1/1000, default 1000), 17 constant pitch, 18 self-mod, 19 feedback, 20 mod type (phase, freq, mul, add, sub, min, max, AND, XOR, phase+, min abs, max abs), 21 output mode (ops 1..4 only; bit 0 = out, bit b = operator 6−b; op 4 default 2 = → op 5). Variables `o<op>_vol`, `_a`, `_d`, `_s`, `_r`, `_ac`, `_dc`, `_rc`, `_sus`, `_ped`, `_escl`, `_vscl`, `_vel`, `_wave`, `_noise`, `_phase`, `_fmul`, `_cpitch`, `_self`, `_fb`, `_mod`, `_out` |
| 118 | 119 `sv_envgain` | Envelope gain 0..8000 (1000 = ×1) |
| — | 120 `sv_prec` | Precision: source order / fast (double) / official build (default) |
| — | 121 `sv_bendrange` | Bend range 0..24 semitones (2), not in SunVox; header cell of the panel |
| — | 122 `sv_cwrev` | hidden revision counter of the custom wave: only there so wave edits can call `slider_automate()` (dirty flag, undo); no sound effect |
| — | 123 `/FMXWaves:none:Custom wave file` | file slider (visible in REAPER's slider panel; no variable name needed): picks a file in `Data/FMXWaves`, see "FMX custom waveform" |

FMX engine details ported: SunVox's controller-event order (the module handler runs before the new value is stored,
which matters for the phase reset), per-render change flags, 64-frame operator chunks, the "simple mode" shortcut,
envelopes that run even when an operator is silent, channel shutdown when no main-output operator plays, feedback /
self-modulation smoothers copied per voice, noise (`psynth_rand2` per voice, catmull-rom int16 noise filter with int32
wrap), the capture buffer of `(int)(srate·0.02F)` frames, the resampler at non-native module rates, voice search and
stealing, CC123 / CC120. Noise seeds: `stime_ns()` is taken as 0 (SunVox seeds from the clock; the JSFX is
deterministic: the noise of voice c depends only on how many noise samples it has played since @init).

## MIDI and engine behaviour reproduced
- MIDI note N → SunVox note N (pitch = 30720 − 256·N − finetune − 256·relnote, SunVox's linear frequency table and
  `delta = ((freq<<16)/srate) & ~3`). **MIDI 60 = SunVox C5 = 523 Hz**, an octave above standard. Set relnote −12 for
  standard pitch. Velocity: `vel = floor(midivel·128/127)·2` (0..256).
- Voice search/steal for Generator (engine version ≥ 2.1.3.1 rules), note-off by note id (channel·128 + note),
  CC123 all notes off, CC120 all sound off. MIDI passes through both plugins.
- SunVox splits renders at event offsets, and the Generator checks "no active channels" and its no-envelope state per
  render call. The JSFX starts a new segment at block start and after each MIDI event. Voice allocation is equivalent
  when the host's block segmentation matches SunVox's. The tests use 256-frame blocks.
- **DrumSynth noise / RNG.** Each of the 8 voices has its own 32-bit state `ht_random`. It is 0 after INIT, and every
  new hit on that voice first multiplies it by 328753 (in `drumsynth_reset_channel`); notes A# and B then overwrite it
  with 0 or 1. The noise is `psynth_rand` (state·1103515245 + 12345, bits 16..30) or, for A#/B, state·1103515245 + 12
  (bits 0..14). Nothing is seeded from the clock and nothing is shared between voices, modules or the global lib_sundog
  RNG, so an exact match is possible and achieved (all 24 cases bit-identical, incl. the official binary at ≥ 44.1 kHz).
  Consequence: the noise of a hit depends on how many hits that voice has played since the plugin was initialised
  (REAPER re-runs @init on playback start, which resets it, like a freshly loaded SunVox project).
- **DrumSynth engine.** Runs at 44100 Hz internally. At other rates it uses SunVox's resampler (mode 0, 4-point spline,
  tail 4, `ratio = 44100·65536/srate`), including its quirk of resetting when a render call has no playing voice.
  Voice search/steal, the per-render "no active channels" flag, voices beyond the polyphony setting freezing (not
  stopping) when polyphony is lowered, and the per-voice volume/pan smoother (re-checked every 64 samples of a render
  call) are ported. CC120 = SunVox "clean" (stops all voices, resets the resampler; each voice's noise state still
  advances, as in SunVox). Like the Generator, the JSFX renders in segments split at MIDI
  events and host block starts, so its smoothing/resampler segmentation equals SunVox's when the block sizes match.
- **Distortion.** The sample-and-hold holds both channels' first value from the left channel's first crushed sample
  (SunVox's `smp_clean` init). The noise state advances per render call: all left samples, then all right samples, so
  the JSFX precomputes the two channels' LCG positions per block.
- **Reverb.** Any controller change requests a re-init at the next render call (parameters + delay lengths, applied at
  the start of the next host block). Buffers keep their contents when lengths change (SunVox only grows them, without
  clearing); the JSFX uses fixed worst-case regions, which is equivalent. A 5 Hz DC blocker runs on the input before the
  combs (dry uses the raw input). Mono modes process the left input only and output to both channels.
- **SpectraVoice.** Table build = `recalc_samples()` (harmonic shapes, clones, pseudo-random phases from one LCG
  restarted at 0 per build, mirror, forward `fft()` with Numerical-Recipes bit reversal and twiddle recurrence,
  normalisation to ±32767 int16), then 32 integer voices: 16.16 phase (`delta & ~3`), right channel half a table later,
  each new note 333 samples further into the table, linear 30-bit envelope, HQ (linear), LQ (none) and HQspline
  (`catmull_rom_spline_interp_int16`, int32 wrap kept). Runs at the host rate (no resampler; SunVox does the same).
  Voice search/steal, renderbuf2output (anticlick, 100 Hz smoother at the host rate) as in SunVox. The table is rebuilt
  only when a harmonic slider, the resolution, Correct FFT or Precision change; voices keep playing while it happens.
  `ext_noinit = 1`, so transport start doesn't reset voices or rebuild the table. Not ported: SET_FREQ / SET_VELOCITY /
  local controllers (no MIDI source), the GUI preview, and the 16-bit build's template resolution override.
- **FM.** Two 22-bit phase accumulators per voice, float envelope tables (1550 entries, rebuilt on any controller change,
  as SunVox), HQ table interpolation, M.scaling, SunVox voice steal (≥ 2.1.3.1), CC123/CC120. Renders at 44100 Hz and
  goes through SunVox's resampler at other rates (like DrumSynth); renderbuf2output with SunVox's 44.1k anticlick step.
- **Pitch shifter.** Two read heads half a grain apart in a power-of-two ring buffer, triangular crossfade, 32.15 fixed
  point read offset from SunVox's frequency table, feedback into the buffer, mono modes = left input to both outputs,
  bypass crossfade 1 s (slow) or 0.25 s (fast). Controller changes request a delta recalculation at the next render
  call (= next block); a MIDI note-on sets Pitch (relative to C5, divided by Pitch scale) and moves the slider.
- **Input "empty" logic (Distortion, Reverb).** SunVox decides emptiness from module return values, not signal content,
  and its Input module always reports a signal, so in a project fed from the Input module these modules never switch
  off. The JSFX behave the same way: always processing (the Reverb tail-stop after 5 s of silence never triggers).
- Quirk kept from SunVox: Generator with attack = release = 0 and sustain off is silent.
- Filter: if the input is silent for 2 s the module stops processing, as SunVox does. The JSFX approximates the
  engine's "input empty" flag by counting exact-zero input samples.
- FTZ/DAZ (denormals flushed) as on x86_64 with SSE. In the exact modes the host's 64-bit input samples are first
  rounded to float32 (denormals flushed), i.e. what SunVox would receive. Bit-exactness is against SunVox fed with those
  float32 samples. Output is written as those float32 values.

## SpectraVoice user interface (@gfx panel; added after the first REAPER test)
Problem: with 74 sliders the bottom of REAPER's default slider panel was off screen (it can't scroll or use columns).
Fix: all 74 sliders are now **hidden** in the default panel (a `-` at the start of the slider's name: `slider9:h1_freq=1098<0,22050,1>-H1 freq (Hz)`)
and edited in a custom `@gfx 640 520` panel. Hidden sliders are still real sliders: **same numbers (1..74), same variables, defaults and ranges**,
saved in the project / preset state and still automatable (they stay in the track's parameter list; whether REAPER shows the names with or without the leading `-` could not be checked here), so **existing projects load unchanged**.
`tests/ui_test.py` compares the slider lines with the pre-UI build (`tests/ref_sliders_before_ui.txt`).
No DSP changed (the SpectraVoice test cases are bit-identical before and after, see below).

**Layout** (logical 640 x 520, scaled by `min(w/640, h/520)`; reflows to a single row of 10 controls above ~1000 logical px of width; HiDPI via
`gfx_ext_retina = 1`, on macOS gfx_w is doubled and the scale follows): title bar; the 10 main controls (Volume, Panning, Attack, Release, Polyphony,
Mode, Sustain, Spectrum resolution, Correct FFT, Precision); a 16-row harmonic table with the columns `#`, Frequency (Hz), Volume, Width, Type and a small
spectrum picture of each harmonic (sqrt-Hz axis with 1k/5k/10k/20k ticks; bar height = volume, bar width = bandwidth, clones for the organ / overtone types);
rows with volume 0 (unused harmonic) are dimmed; a status line shows a description of the hovered control. Values are in SunVox units (Hz, 0..255, ...).
Every cell is editable:
| gesture | numeric cells | enum cells (Type, Mode, Sustain, Spectrum resolution, Correct FFT, Precision) |
|---|---|---|
| drag (left button) | right / up = more; full cell travel ~ range/250 per pixel | (click only) |
| Shift or Ctrl while dragging | fine: x0.1 (Shift + Ctrl: x0.01); can be pressed mid-drag | |
| mouse wheel | one step (frequency 10 Hz, others range/64, i.e. 4; Shift/Ctrl: 1) | one entry |
| double-click | reset to the SunVox default (Frequency 0 / H1 1098 Hz, Volume 0 / H1 255, Width 0 / H1 3, Type hsin) | reset to default |
| click | | next entry (wraps); Shift+click: previous |
| right-click | menu: Reset, Minimum, Maximum; frequency also: Double, Half, "H1 frequency x harmonic number" (H2..H16) | menu with all entries, current one ticked |
(A drag starts on the first click of a double-click; the second press within 0.35 s resets the value.)

**Automation, undo and the rebuild policy.** Each value change inside a gesture calls `slider_automate(<slider variable>)` (REAPER 6.74+; records automation / touch
automation live); when the gesture ends (mouse release, or 0.4 s after the last wheel step) the touch is ended with `slider_automate(var, 1)`, then `sliderchange(var)` for every
slider touched and `sliderchange(-1)` (one undo point per gesture). The expensive part, the wavetable rebuild (50 ms at 8192 samples, up to ~1 s at 131072 in
the bit-exact modes), is **held back while a gesture is in progress** (`ui_drag`): `@slider` / `sv_apply()` still maps the cheap controls (volume, envelope, mode...) immediately, but does not rebuild.
When the gesture ends the panel sets `ui_commit`, and the audio thread's `@block` runs `sv_apply()` once, so one gesture = one rebuild, whether or not the host also
re-runs `@slider` after `slider_automate()` / `sliderchange()` (a rebuild only happens if a table input differs from the last build, so a second call is a no-op).
Edits that don't come from the panel (automation playback, preset load, host edits) run `@slider` as before and rebuild immediately.
The title bar shows "editing: wavetable rebuild on release" while the gate is closed. The @slider body became the function `sv_apply()` in @init (same code, plus the gate and a rebuild counter `ui_rb` used by the tests).
Code layout: `tools/spectravoice_ui.eel` (the panel; hand-written) + generated per-slider metadata arrays in UI memory (min, max, default, wheel step, label set, unit, harmonic number, field) and the
dispatch functions `ui_read / ui_write / ui_notify / ui_chg / ui_lbl / ui_hlabel / ui_desc` (EEL2 can't index sliders by number with a variable, so these are generated from the slider lines by `build_spectravoice.py`).
Enum labels in the panel are shortened for Precision ("bit-exact (strict)", "fast (double)", "bit-exact (official)") and Correct FFT ("off"/"on").

**Verification without REAPER** (all in `tests/`): `eel/gfx_run.c` runs the real @init/@slider/@block/@gfx code on WDL's EEL2 with a scripted mouse and a recording
implementation of `gfx_set/gfx_rect/gfx_drawstr/gfx_setfont/gfx_showmenu`, `strcpy/strcat/sprintf`, `time_precise`, `slider_automate`, `sliderchange` (it identifies the slider by the variable passed);
`ui_test.py` (56 checks: slider compatibility, drag / fine drag / wheel / double-click / enum click / menus for every kind of cell, all 16 rows and the header, automation + undo events,
"no rebuild during a gesture, exactly one afterwards", both host behaviours (host does / doesn't run @slider on slider_automate), clamping, 5 window sizes incl. 2x HiDPI and a tiny and a wide window);
`render_gfx.py` replays the recorded draw list with PIL (Liberation Sans instead of REAPER's font) into `jsfx-release/spectravoice_ui_mock.png` (demo patch, window drawn at 2x pixels, one cell hovered),
`_default.png` (a fresh instance, 1x) and `_wide.png` (1100 x 560 window, 10 controls in one row). **These are mockups, not REAPER screenshots.**
Not verifiable here (no REAPER): the REAPER font / text metrics (no text measuring is used; strings are centred in boxes with `gfx_drawstr` flags), the exact behaviour of `slider_automate()` /
`sliderchange()` called with a *named* slider variable inside a function (documented for `sliderN` variables, same storage), whether REAPER re-runs `@slider` after them (both cases are handled), and
`mouse_cap` modifiers on macOS (Ctrl = Cmd there). If automation recording does not work in REAPER, the hidden sliders can be unhidden by deleting the `-` prefixes (the panel still works).
Needs REAPER 6.74+ (`slider_automate` end_touch, more than 64 sliders), as before.


## WaveShaper user interface (@gfx panel)
All 8 sliders are hidden in REAPER's default panel (leading `-` on the name) and edited in a custom `@gfx 640 400`
panel in the same style as SpectraVoice (dark chrome, HiDPI via `gfx_ext_retina`, scale `min(w/640, h/400)`). Layout:
title bar; one row of the 7 controls (Input volume, Mix, Output volume, Symmetric, Mode, DC blocker, Precision);
Reset and Smooth buttons; a 256-bar plot of the transfer curve (X = input, Y = output) with a faint identity guide;
a status line. Gestures match SpectraVoice for the controls (drag / wheel, Shift or Ctrl for fine, double-click =
default, right-click menu). On the curve: drag to draw (points between mouse samples are interpolated, as in SunVox);
double-click or Reset restores the default linear curve `shape[i] = i * 256`; Smooth is SunVox's 4-pass neighbour
average (`shape[i] = (shape[i-1] + shape[i+1]) / 2` for i = 1..254, four times). Load/Save of raw 16-bit curve files
is not implemented (no file dialog in this port). Edits call `slider_automate()` on every change and
`sliderchange(-1)` at the end of the gesture (one undo point). The 256 curve points themselves are saved with
`@serialize`, not as sliders, so they are not individually automatable.

## FMX user interface (@gfx panel)
`@gfx 780 560`; everything is laid out in 780×560 logical units and scaled by `min(w/780, h/560)`, so the whole panel is
always visible (tested at 500×700 … 2340×1680; HiDPI via `gfx_ext_retina`). Layout: title bar (rate, active voices);
header with the 12 global controls (Volume, Panning, Sample rate, Polyphony, Channels, Input > Op, Input > Wave, ADSR
smooth, Noise filter, Env gain, Precision, Bend range), a "Custom wave" button with a thumbnail in the title bar and a routing diagram (boxes 1..5 + OUT, links, feedback loops, operators
lit while they produce sound); an Envelope table (one row per operator: volume, A, D, S, R, 3 curves, sustain, pedal,
env/vol scaling, velocity sens. + an envelope shape picture) and an Oscillator table (waveform, noise, phase, freq mul,
fixed pitch shown as a note name, self-mod, feedback, mod type, "Output to" toggle boxes 2..5 / Out for the higher
operators only + a one-cycle waveform picture); status line with help for the control under the mouse. Operators that
are not routed anywhere are dimmed (SunVox does not render them).
Editing: drag (up/right = more, Shift or Ctrl = ×0.1, both = ×0.01), mouse wheel (per-parameter step; Shift/Ctrl = 1),
double-click = SunVox default, click / Shift-click steps enum cells, right-click = menu (enum: pick a value; number:
default / min / max / ×2 / ÷2), click toggles a routing box, right-click an operator number = reset / copy / paste the
whole operator (routing is not pasted). Every edit writes the slider, calls `slider_automate()` (touch automation) and
is applied in the next @block (heard while dragging); the end of a gesture (mouse up, or 0.4 s after the last wheel step)
ends the touch, calls `sliderchange()` and sets one undo point (`sliderchange(-1)`). Draws only rectangles and text
(pictures are 1-pixel columns), about 1,150 rectangles per frame at 780×560 (2,100 at 2×). Tests: `tests/ui_test_fmx.py` (97 checks, all pass);
mockups: `jsfx-release/fmx_ui_mock.png` (demo patch), `fmx_ui_mock_default.png`, `fmx_ui_mock_small.png` (600×431),
`fmx_ui_mock_wide.png`, `fmx_ui_mock_hover.png`, `fmx_ui_mock_hidpi.png`, and with the wave editor open `fmx_ui_mock_editor.png`,
`_editor_small`, `_editor_wide`, `_editor_hidpi`.

## FMX 6 operators + DX algorithms (2026-12-06; not in SunVox)
- **Operators**: 6. SunVox's ops 1..5 are ops **2..6** here; op 1 is the extra one (bottom of the upward routing). Op 6 is
  the top and always goes to the output. Ops 1..5 route to Out and/or any higher op (mask bit 0 = Out, bit b = op 7−b;
  ranges 63/31/15/7/3). Default patch = SunVox's default sound: op 5 → op 6 → out, op 6 sustain on, ops 1..4 off (routed
  nowhere = not rendered, no CPU).
- **Slider layout** (controller c = slider c+1): 0..8 globals (Input → Operator now off/1..6), 9 + 6p + (op−1) for
  parameter p 0..20 of op 1..6 (126 sliders), 135..139 output masks of ops 1..5, 140 env gain; slider 142 Precision,
  143 Bend range, 144 custom wave revision, 145 file slider (visible). Variables keep the names `o<op>_<par>` (op 1..6).
- **Engine**: generalized to `NOP = 6`: `par(opn,p) = CTL[9 + 6p + opn]`, `opmode(5) = 1`, op_copy targets 6 − b
  (6 = main out), opbits bit 6 = main buffer, smoother copies 12 values, op buffers 6×64 (OPB..OPB+384 = TMPB), voice
  stride unchanged (ops at 64 + 40·opn, op 5 ends at 304 < 320). CTL/CTLN moved (4608 / 4800, 141 each), PW2 at 4960,
  UI arrays stride 256 (PBC at UI + 4096). Noise seeds: SunVox's ops (2..6) draw from the voice seed in SunVox order; op 1
  draws from a copy, so the voice seed (used by white noise) stays SunVox's.
- **Bug fixed on the way**: `UCLIP` (operator copy/paste clipboard) was never allocated, so "Copy operator" wrote 22 values
  over the frequency table at address 0 (could detune notes after a copy until the plugin re-initialised). Now UI + 3200.
- **DX algorithm picker** (title line of the routing diagram: `<` / `>` / wheel = step, click the name or right-click =
  list of 32; status-bar help). The 32 classic 6-op routing diagrams, implemented from the published diagrams in
  `tools/build_fmx.py` (`ALGS`: chains in DX numbering, carriers, feedback op). Mapping DX op k → FMX op 7−k (DX op 1, the
  bottom carrier, = FMX op 6, which is always a carrier in all 32). Picking one sets the 5 output masks and moves the
  feedback amount (the largest currently set) onto the algorithm's feedback op, zeroing the others, as ONE undo point.
  The picker shows the matching algorithm or "custom" (match = masks equal + no feedback on any other op; ties between
  algorithms that differ only in the feedback op go to the last picked one). Its feedback op's loop is drawn dimmed in
  the diagram while that op's feedback is 0. No Yamaha patch data; "DX" only in the picker labels, not the plugin name.
  Approximation: algorithms 4 and 6 have a feedback loop through several ops (4: op 4 → op 6, 6: op 5 → op 6); FMX has
  only self-feedback, so they use self-feedback on the loop's source op (DX op 4 / 5) – keeps all 32 distinct.
  Build-time checks: every edge goes upward in FMX (valid DAG), every op used, carrier/modulator disjoint, DX op 1 a
  carrier, mask ranges, 32 distinct (routing, feedback op) pairs.
- **Panel**: `@gfx 780 620` (scale `min(w/780, h/620)`), 6 rows in both tables, routing column 6 boxes (2..6 / Out),
  diagram 290 wide with 6 boxes + OUT, title "6-operator FM". Mockup `jsfx-release/fmx6_ui_mock.png` (demo = algorithm 5).
- **Tests (2026-12-06)**: `tests/run_tests_fmx.py` maps the SunVox patches onto the 6-op layout (shift 1: SunVox op k =
  op k+1, op 1 unused; plus 15 `_op1` cases with shift 0: SunVox ops 1..4 = ops 1..4, op 5 = op 6, op 5 unused, which
  exercises op 1 and routing into op 6): **107/107 bit-identical to the strict build; 103/103 comparable bit-identical to
  the official sunvox.so; 107/107 bit-identical to the last 5-op build (`tests/baseline_fmx_v2/`) in all 3 precision
  modes.** `tests/ui_test_fmx.py` 106/106 (incl. 9 picker checks), `tests/test_features_fmx.py` 52/52 (bend + wave),
  `tests/test_fmx6.py` 8/8 (all 32 algorithms finite with sensible peaks in official + fast mode, op 1 audible in each,
  alg 32 = 6 harmonics, routing/mute, feedback, op 6 alone). No strict 6-op reference (SunVox has none).
- **CPU** (offline interpreter, 16 dense stereo voices): 6 ops sounding ≈ 1.22–1.25× a 5-op patch and ≈ 3.2× the default
  2-op patch; the default patch costs the same as the 5-op build. In REAPER: roughly +25% over an equivalent 5-op patch.
- `@serialize` version 2 (same layout; version 1 still loads), file slider is now `slider145`.

## FMX de-click v2: repeated notes / retriggered chords (2026-12-06; not in SunVox)
- **Report** (Jason, de-click v1): playing an 8-note chord and then the same chord right away gave a "crunch" and a level
  jump, at any Polyphony.
- **Root cause** (what the tests show): in SunVox a note that is struck again while it still sounds is released and gets a
  **second voice**: the old one keeps ringing in its release, so fast repeated chords stack 2-4 copies of each pitch
  (louder; the phase-shifted copies of the bright 14:1 tine operator beat / comb = "crunch"). De-click v1 only handled
  steals and left this path alone, and on a steal its 5 ms ghost ran at full level while the new note's 1 ms attack rose,
  so onsets overshot (live-like stress test: 100 ms window peaks up to 1.7x the SunVox render). No state corruption was
  found: ghost/tail state is a separate copy, note->voice ownership is correct, no NaN; offline renders with the portable
  EEL2 VM, with REAPER's x86-64 JIT EEL2 (`tests/eel/jsfx_run_jit`, bit-identical) and with the real `ui_frame()` running in
  a 2nd thread are all identical. A sustained corrupted-state crunch could not be reproduced offline.
- **Fix (de-click v2, default on)**: (1) a note struck again restarts **its own voice** (like WTFM and a real piano: no
  stacking, no extra voice taken); (2) every restart of a sounding voice (same note or steal) is a real **4 ms crossfade**:
  the old sound is copied into a tail slot (16 slots, `GHV`, own pool, never takes a sounding voice; full pool -> the most
  faded tail is reused) that fades out (raised cosine) while the restarted voice fades in with the complementary curve
  (`F_fi`/`F_gi`, sum = 1). The restart itself is SunVox's (envelopes restart from their current level), so the level
  stays put. At most Polyphony + 16 voices render. Off = SunVox, bit-identical (all new code is behind `sv_declick`).
- **Measured** (`tests/click_fmx/chord_test.py`, Jason's patch, 8-note chord struck, then struck 3 more times 150 ms
  apart in 5 MIDI orders, incl. CC64): retrigger peak, SunVox / v1 / v2: poly 8 0.464 / 0.464 / 0.464, poly 16 up to
  0.498 / 0.498 / 0.464, poly 32 up to 0.513 / 0.513 / 0.464; one single strike of the chord peaks at 0.464, so v2 is
  never louder than one chord and the same at every Polyphony. HF (>6 kHz, 150 ms after each retrigger): v2 0.96x the
  first strike vs SunVox/v1 up to 1.03x. Clicks: 0 in all builds. Live-like stress (`stress.py`, 16 s random rolled /
  repeated chords, random velocities and MIDI orders, 44.1/48 kHz, blocks 128/512, poly 8/16/32): worst 100 ms window vs
  SunVox v1 1.49-1.71x -> v2 1.10-1.30x; overall peak at poly 32 SunVox 0.905-0.955 -> v2 0.774. 60 s dense epiano
  (`click_test_fmx.py`): v1 0 clicks peak 0.82, v2 0 clicks peak 0.77.
- Sustain pedal: FMX (like SunVox's FMX) ignores CC64; the pedal scenario behaves like plain key-up.
- WAVs: `tests/click_fmx/chord_A_sunvox_declick-off_*`, `chord_B_declick1_previous_*`, `chord_C_declick2_new_*`.
- Tests (`sv_declick 0`): run_tests_fmx 107/107 strict, 103/103 official .so, 107/107 vs the 5-op build; ui_test_fmx 109/109;
  test_features_fmx 52/52; test_fmx6 8/8.

## FMX voice-steal de-click v1 (2026-12-06; superseded by v2 above)
- **Symptom** (Jason): random pops every 10–15 s, more with many voices, any buffer size, low CPU, both 5- and 6-op builds.
- **Root cause**: voice stealing. With Polyphony 16 and long decays (epiano: decays up to 10 s, sustain on), all voices are
  often busy, so a new note takes a sounding voice. SunVox cuts it and cross-fades from its LAST OUTPUT SAMPLE held as
  DC to the new note over 32 samples (0.7 ms; `RB_ANTICLICK` in `svs_rb2out`), and with "restart2+vol" the reused envelopes
  restart from their old level. That step + short ramp is a pop. **SunVox itself does exactly this**: the port is
  bit-identical to the official sunvox.so in the stealing cases (`poly2_steal`, `dense_poly6_steal`, ...).
- **Ruled out**: @gfx/audio thread races (only `crv()` is shared; a 2-thread render with the real `ui_frame()` running
  continuously in a second thread, `tests/click_fmx/jsfx_run_mt.c` + `mt.py`, is bit-identical to the single-thread render),
  64-frame chunks, resampler, block size, pitch bend, file loader (no clicks offline without steals).
- **Fix**: option **De-click** (slider 146 `sv_declick`, title-bar button, **default on**). A stolen voice is copied into one
  of 8 ghost slots (`GHV`, after `LDB`) that keeps rendering and fades out over 5 ms (raised cosine, module rate); the new
  note starts on a reset voice (envelopes from 0, no SunVox anticlick). The per-voice render body is now
  `fm2_voice()` (pure code motion). Off = SunVox, bit-identical.
- **Measured** (`tests/click_fmx/`: Jason's patch, 60 s dense epiano MIDI, 44.1 kHz, block 512, official precision,
  341 steals): clicks at steals (step > 3x the local motion of the steal artifact vs a no-steal poly-32 render):
  **off (SunVox) 110, on 0** (max ratio 953 → 1.4). With it off the output equals the previous build bit for bit.
- Tests run with `sv_declick 0`: run_tests_fmx 107/107 strict, 103/103 official .so, 107/107 vs the 5-op build;
  ui_test_fmx 109/109; test_features_fmx 52/52; test_fmx6 8/8.

## FMX pitch bend (added 2026-12-03; not in SunVox)
- MIDI status 224 (14 bit, 8192 = centre), **per MIDI channel** (16 independent bends); the range is the **Bend range** slider
  (header, 0..24 semitones, default 2; 0 = bend off). It is a slider, not RPN 0: bend range RPN messages are ignored.
  It moves every sounding voice of that channel (also voices in release) and the notes started afterwards.
- Sample-accurate: the event is queued with its `midirecv` offset like the other MIDI, so the render is split there.
  FMX renders operators in 64-frame chunks, so the bend acts from the chunk that contains the event (tested: bend at frame
  12345 changes nothing before it and the output first differs at 12346).
- No zipper noise: per channel the applied bend follows the target through a one-pole smoother (time constant about 4 ms,
  evaluated once per 64-frame chunk; a +2 semitone jump settles within 1 cent in 19.6 ms, glides monotonically, 2nd difference
  of the output 9.8e-4 = no click; sweeping +4 st: rms pitch deviation from the ideal ramp 2.8 cents). The oscillator
  deltas are recomputed from the exact `2^(bend/12)` (finer than SunVox's 1/64 semitone pitch table); constant-pitch operators
  ("Fix pitch") ignore the bend, as in SunVox they ignore the note. CC121 (reset all controllers) glides the channel to centre.
- **Bit-identical at centre**: while every channel is at centre no bend code runs and a bend of exactly 0 uses the original
  pitch expression (`ch[F_pbapp] !== 0` selects the new path), so the output equals the previous version in the exact, fast and
  official modes (tested: 92/92 cases each, plus bend events at 8192 and CC121 at centre). Once a bent voice has finished,
  new notes are bit-identical to a clean render again.
- CPU: no bend = unchanged (offline runner, dense 32-voice case: 1.20x vs 1.20x realtime before); three channels bending
  continuously: 1.10x. Frequencies tested: +1 st ratio 1.05946, -6 st 0.70711, +24 st 3.99933 (the smoother has not quite
  arrived at the end of the test), 16 kHz / 48 kHz host / native 96 kHz module rates 100 cents for +1 st.

## FMX custom waveform (added 2026-12-03)
- **Saving (@serialize, version 1)**: `[1][file slider value][256 points]` = 258 float32 values, written for the project,
  presets (.rpl / FX chain) and undo states. Reading: no data, a truncated record or a version other than 1 is ignored
  (the wave stays silent, as before the update), points are clamped to -1..1 (NaN → 0). So **projects saved with older
  versions still load** and sound bit-identical to the previous FMX. A non-empty @serialize makes REAPER stop zeroing
  memory / variables in @init, and @init may even run after @serialize, so @init clears everything except the wave
  (`memset(0,0,CW)` and the memory after it). Tested: re-running @init mid-session = fresh instance; transport start keeps the wave.
- **Editor**: the title-bar button "Custom wave" (or a click on the one-cycle picture of an operator whose waveform is
  "custom") opens a modal panel: draw with the left mouse button (gaps between mouse positions are interpolated), double-click
  = reset to a sine, right-click = menu; buttons Reset, Clear, Smooth, Normalize, Invert, Reverse, and the capture mode
  (Input → Custom waveform). Esc, the X button or a click outside closes it. The base panel is inert while it is open.
  All GUI work runs in @gfx; the audio thread only sees the 256 values.
- **Dirty flag + undo**: each edit writes the hidden slider 122 (revision counter) and calls `slider_automate()` (touch
  automation, marks the project dirty); at the end of the gesture (mouse up) `sliderchange()` + `sliderchange(-1)` give **one
  undo point per gesture**.
- **Loading from a file**: the visible slider "Custom wave file" lists `REAPER\Data\FMXWaves\*` (create that folder; example
  waves are in `out/FMXWaves/`). .wav (first channel of any bit depth REAPER's `file_riff` reads), .txt (one number per line
  between -1 and 1, **end the file with a newline**: the last value of a file without one is dropped) and .raw (experimental,
  read with `file_mem`). The whole file = one cycle, resampled linearly to 256 points (exact when it has 256), peaks above 1 are scaled
  down, values rounded to 16 bit like SunVox's wave data. Loading runs in @slider, the only place besides @serialize where JSFX
  may `file_open`. A project / preset that is loaded does not re-read the file: the saved wave wins (the saved slider value
  makes the next @slider a no-op).
- **Save to a file is not possible**: JSFX can only read files (`file_open` is read-only; writing exists only inside @serialize
  into the project). The wave travels with the project / presets; to share a wave as a file, use an FX chain preset.
- Recapture from input still works (capture writes the same table; the editor shows it live). Sounding voices read the table
  live, so edits and captures are heard at once by notes that use the custom wave.

## Generator user interface, drawn waveform and pitch bend (added 2026-12-03)
Slider numbers 1..13 are exactly the old ones (number, variable, default, range, labels; `tests/test_features_generator.py` compares them with the
previous build), so old projects, presets and automation still map. New: 14 `sv_bendrange`, 15 `sv_cwrev`, 16 the wave file slider.

**Drawn waveform (exact port).** SunVox's Generator keeps `int8_t drawn_wave[32]` (-128..127); playback reads the *nearest step, no interpolation*; one cycle is
32 steps × 2^18 phase units (2^23) of the voice's phase accumulator, against 2^20 for triangle / saw and 2^21 for square / sin / hsin, so for the same MIDI note the drawn wave sounds
three octaves below the triangle (and two below sin). That is SunVox's own behaviour (the comparison with the official build is bit-exact), not something the port added. The JSFX plays the same table the same way (bit-identical to the strict build, the fast-math build and the official `sunvox.so`, see above), so
what you draw is what SunVox plays. The default table is SunVox's own. A wave change applies to new notes and to sounding ones (SunVox reads the table
live); the test "wave changed mid-note" compares both with the references.
- Editor: opened from the "Custom wave" button in the title bar, the "Edit..." cell, or by clicking the waveform picture. Draw with the left mouse button
  (the stroke interpolates between mouse positions; the value is `((h/2 - y) * 256) / h`, truncated and clamped to ±127, SunVox's own editor formula), double-click =
  SunVox's default wave, right-click = menu (Reset, Clear, Smooth, Normalize, DC removal, Invert, Reverse, and copies of sine / triangle / saw / square / noise / half sine shapes), buttons Reset / Clear / Smooth /
  Normalize / Invert / Reverse, a "Waveform type" cell to select `drawn` without leaving. Esc, X or a click outside closes. Same feel as FMX's editor.
  One gesture = one undo point.
- Saved: `@serialize` writes `[version 1][file slider value][32 values]` (34 floats), so the wave goes into the project, presets and undo states. Old
  projects (no extended state) load with the default wave and sound bit-identical; unknown versions / truncated data / NaN are ignored or clamped.
  Slider 15 is a hidden revision counter bumped by each edit (dirty flag). `@init` keeps the wave across re-runs (transport start / sample-rate change),
  with a sentinel flag, like FMX.
- Wave file: the visible slider 16 lists `REAPER/Data/FMXWaves` (the folder FMX uses, so the same example waves work in both). A .wav / .txt / .raw cycle is
  resampled to 256 points (linear), scaled down if it peaks above 1, averaged 8:1 into 32 steps, ×127 and rounded. The test `file slider -> drawn wave` compares
  six file kinds with an independent model (max error 0). If a project / preset loads, its saved wave wins over re-reading the file.

**Pitch bend (not in SunVox).** MIDI status 224 per channel, range = slider 14 (default 2 st, 0 = off, no RPN 0), CC121 resets, the same as FMX. Bend moves
sounding voices of that channel (also in release) and new notes. Sample-accurate (the event is queued with its offset; the first changed sample is the one after
the event: tested at frame 12345 → 12346). Smoothed per channel with a one-pole (about 4 ms): a +2 st jump settles within 1 cent after about 21 ms, glides monotonically,
no click (2nd difference 1.9e-3 on a 0.39 peak signal); a +4 st sweep follows the ideal ramp within 5.7 cents rms (ripple 0.26 cents rms). While bent the voice
delta is exact `freq * 2^(bend/12) * 65536 / sr` without SunVox's `& ~3` rounding (that rounding would give audible steps while sweeping; 0.33 cent max error at +24 st). **At centre
(and with Bend range 0) the original integer path runs, so the output is bit-identical to the previous build**, tested for 5 waveforms × both precisions, also with 8192 / CC121 events mixed in.
Cost: one small per-sample step only while a channel is moving; the offline CPU test measured 1.5x realtime without bend (1.6x before) and 1.4x with three channels bending
(portable interpreter; REAPER's JIT is faster).

**Panel.** `@gfx 720 380`, laid out in 720×380 logical units and scaled by `min(w/720, h/380)` (everything always visible; HiDPI via `gfx_ext_retina`; tested at 360×190 ... 1000×420 and 2×).
Title bar: name, "Custom wave" button + thumbnail, state (stereo / mono, bend in semitones when bent, active voices). WAVEFORM (left): nine type buttons and a picture of one period of the
selected waveform (the drawn wave = its 32 bars; square / psin follow the Duty cycle; click it to edit). ENVELOPE (right): a picture of attack / sustain / release with the times. CONTROLS: Volume, Waveform,
Panning, Polyphony, Mode, Attack, Release, Sustain, FM by input, Duty cycle, Relative note, Finetune, Bend range, Precision and the Drawn waveform "Edit..." cell. Editing as in the other panels: drag (Shift or Ctrl = fine), wheel,
double-click = default, click / Shift-click steps an enum, right-click = menu; each edit calls `slider_automate()`, is applied in the next @block (heard while dragging) and ends with one undo point
(`sliderchange(-1)`). Status line: help for the control under the mouse. The pictures are drawn from rectangles and text only. The picture code uses its own copy of the waveform
formulas (`ui_gwave`): EEL2 function locals are shared by all callers, so the @gfx thread must not call functions the audio thread runs.
Tests: `tests/ui_test_generator.py` (147 checks, all pass); mockups listed in the Files table.

**Not in this update / uncertain.** Not seen in REAPER (no REAPER on this box): the panel is checked with the offline @gfx runner and mockups (Liberation Sans instead of REAPER's font), the
file loading (`file_open` / `file_riff` / `file_text` / `file_mem`) only against my stub, and the visible file slider row is native REAPER UI above the panel. There is no Save to file, no RPN 0 for the bend range, no aftertouch;
drawing is 32 steps like SunVox (no interpolation), so a smooth wave from a file or the Smooth button is still steps. The audio and the panel share the drawn table without a lock, as FMX does (a stroke in progress can be heard half-drawn, which is also true in SunVox).

## JSFX memory (peak = `sv_memtop`, reported by the runner)
| plugin | layout | peak slots (× 8 bytes) |
|---|---|---|
| Reverb | `freembuf(sv_memtop)`. 0..63: per-filter length/pointer/filterstore; then 24 delay regions (16 combs, 8 all-passes) of one fixed stride, sized for the worst case at the current rate (room 128 + seed: 2447 samples × 128/16 × srate/44100, + 8 guard) | 470,080 @ 44.1k, 511,600 @ 48k, 939,904 @ 88.2k, 1,022,944 @ 96k, 2,045,632 @ 192k (3.8 / 4.1 / 7.5 / 8.2 / 16.4 MB) |
| DrumSynth | voices 0..511 (8 × 64 fields), voice render buffer, 2 resampler input buffers (65,536 + tail each), block output L/R (65,536 each), MIDI queue | 345,120 (2.8 MB) at any rate |
| Distortion | scalars only | < 100 |
| SpectraVoice | tables 0..2047 (freq table, hsin, shape, FFT phase tables, twiddles, harmonics), 32 voices × 64, voice buffers 2 × 8192, block output L/R (65,536 each), MIDI queue, int16 table + FFT real/imaginary (131,072 each = worst-case resolution), 1,000 slots of UI metadata (@gfx) | 566,248 (4.5 MB) at any rate (565,248 before the UI) |
| FM | freq table, 2 envelope tables, 16 voices × 64, voice buffer, 2 resampler buffers, block output, MIDI queue | 352,288 (2.8 MB) at any rate |
| Pitch shifter | 2 ring buffers of round_up_pow2(2·floor(srate/4)) | 33,792 @ 22.05k, 66,560 @ 44.1/48k, 132,096 @ 96k (0.26 / 0.53 / 1.06 MB) |
| WaveShaper | 256 curve points + 128 slots of UI metadata; DC state is scalars | 384 (3 KB) at any rate |
| Generator | freq table, hsin table, noise table, 16 voices, drawn wave + default, bend state (16 channels), UI metadata, file loader buffers (32,768) | 77,424 (0.6 MB) at any rate |
| FMX | freq table, 9 base wavetables + custom wave, operator / envelope buffers, sin-curve table (32,769), 32 voices × 320, voice buffer, 2 resampler buffers, module-rate input, capture buffer, block input / output, MIDI queue, UI metadata, pitch bend state (16 channels + 16 × 512 per-chunk values), file loader buffers | 522,944 (4.2 MB) at any rate (481,408 before the bend / wave update) |
All are well under REAPER's default JSFX memory (8M slots). Delay regions are fixed per sample rate, so controller changes
never reallocate or move memory; a sample-rate change re-runs @init.

## Not covered / uncertain
- Not run inside REAPER (no REAPER here). Checked only with WDL's EEL2 in the portable target: compile check of every
  section plus the offline runner. The ports avoid `<<`/`>>`, which behave differently between REAPER's x64 JIT and
  the portable target. Integer maths uses floor division and `&` instead.
- Speed (portable interpreter, single core, so REAPER's JIT should be faster): Generator with 16 sine voices: 2.9×
  realtime exact, 5.8× fast. Filter 48 dB HQ stereo: 1.9× exact, 6.3× fast. Filter notch: 6.8× / 19.9×.
  Distortion: 5.3× worst (96 kHz) / 27× median exact, 59× median fast. Reverb (the heaviest: 16 combs + 8 all-passes,
  every float op emulated): 2.2× median exact, 1.1× worst (96 kHz, room 128), 7.2× median fast; use Precision = fast
  if CPU matters (max error 1.9e-6). DrumSynth: 17× median exact, 2.8× worst (96 kHz, 8 voices + resampler), 20× fast.
  SpectraVoice: 7.3× median exact, 1.9× worst (32 voices), 9.9× median fast. FM: 4.7× median exact, 1.2× worst
  (16 voices, 4 sinf per voice-sample), 17.9× median fast; use Precision = fast for big FM chords (error ≤ 1.2e-4).
  Pitch shifter: 11× median exact, 5.2× worst (96 kHz), 32× median fast.
  WaveShaper: 15× median exact, 8.8× worst, 39× median fast.
  FMX: 5.9× median exact, 1.1× worst (32 voices stereo, dense chords), 2.1× for 5 operators all sounding (4 voices),
  13× median fast; the @gfx panel costs nothing on the audio thread.
- SpectraVoice table rebuild (in @slider, offline interpreter, incl. ~10 ms process start; 4 harmonics):
  4096: 0.03 s, 8192 (default): 0.05 s, 16384: 0.11 s, 32768: 0.23 s, 65536: 0.47 s, 131072: 1.0 s in the exact modes
  (official order ~15% slower); fast mode 0.01 / 0.02 / 0.04 / 0.07 / 0.13 / 0.26 s. JSFX has no worker threads, so
  this blocks the audio thread once per change: expect a dropout when editing harmonics during playback at high
  resolutions, and don't automate harmonic sliders.
- DrumSynth: render segments longer than 8192 frames are split (SunVox's own buffers are smaller), host blocks over
  65536 frames are not supported (the rest of such a block is silent). MIDI poly aftertouch is not mapped to SunVox's
  SET_VELOCITY, and there is no per-note local panning from MIDI (SunVox only sets that from pattern effects).
- Reverb / WaveShaper: switching between a stereo and a mono mode while sound is playing is not tested against SunVox
  (the engine changes the module's channel count mid-render there).
- WaveShaper: the input is treated as always present, so SunVox's 1 s silence auto-stop never triggers. A curve that
  maps silence to a DC offset keeps producing that offset (the DC blocker, when on, continues to settle it). SunVox's
  Load/Save of raw 16-bit curve files is not implemented. Curve edits are undoable via `@serialize` + `sliderchange(-1)`,
  but the 256 points are not individual automatable sliders.
- Not implemented: SunVox per-note "local" controllers and effect commands, and REAPER's 32-bit (x87) build.
- A waveform change applies to new notes only, as in SunVox.
- SpectraVoice in SunVox swaps the table asynchronously (worker thread); the JSFX swaps it at the next block. A table
  change while notes sound therefore can't match SunVox sample-for-sample (it isn't deterministic in SunVox either).
- SpectraVoice/FM official output depends on the host libm (`sinf`); the JSFX bakes/ports glibc 2.41's values.
- Bonus not done: `svs_sinf()` could also make the Generator's sine waves and Distortion type 7 bit-identical to the
  strict build (they use `(float)sin()` today). Not changed, so those two plugins and the shared includes stay as tested.

- FMX: the audio input reaches the synth one host block late (REAPER only hands a JSFX its input in @sample; no PDC
  is reported), and it uses the left input channel. SunVox's "noise" is seeded from the clock, the JSFX's is
  deterministic per voice from @init. Fast (double) mode diverges from SunVox in patches with feedback (chaotic), so
  keep the default Precision. SunVox's per-note controllers are not mapped.
- FMX pitch bend / custom wave (2026-12-03), not seen in REAPER: the bend range is the slider only (no RPN 0), channel
  aftertouch / poly aftertouch are not mapped; file loading (`file_open` in @slider, `file_riff`, `file_text`, `file_mem`) is only tested against my
  stub of those functions (the .raw layout and how REAPER reports the end of a .txt file are the uncertain parts); the file slider
  is a visible native slider row above the panel (REAPER lists a file slider with the other visible sliders); the wave itself is
  saved with @serialize: a project or preset made before the update has no wave data, so the wave starts silent there; a continuous
  capture changes the wave without making undo points or dirtying the project; there is no Save to file.
- FMX panel: not seen inside REAPER; the mockups are offline renders with Liberation Sans in place of REAPER's font.

## EEL2 pitfalls hit during the port
- `==`/`!=` are fuzzy (|a−b| < 1e-5 counts as equal), so use `===`/`!==` for exact compares. A bare value used as a
  truth test is also fuzzy: |x| < 1e-5 is false.
- `x|0` truncates toward zero. `&`/`|` work on 64-bit ints. Shifts differ between REAPER's x64 JIT and the portable target.
- Identifiers are case-insensitive (`D1` and `d1` collide). Number literals cannot use exponent notation. Assignments
  inside `?:` branches need parentheses.

## Re-run everything
```
sh ref/build.sh                 # svref_strict, svref_fast, official/svofficial  (needs g++; installed on this box via apt)
sh tests/eel/build.sh           # EEL2 runner + compile checker (clones WDL into $WDL, default ~/.cache/wdl)
sh tests/compile_check.sh       # -> tests/compile_check.txt
python3 tests/run_tests.py      # -> tests/results.md, results.csv  (--keep keeps renders, --no-official skips sunvox.so,
                                #    --only=Reverb,DrumSynth,WaveShaper -> results_<modules>.md)
python3 tools/drum_noteon_gen.py sunvox_lib/sunvox_lib/lib_sunvox/psynth/psynths_drumsynth.cpp > /tmp/noteon.eel
                                # DrumSynth presets; the build step that splices them into tools/drum_template.jsfx
                                # -> out/SunVox_DrumSynth.jsfx is in tools/build_drumsynth.sh
python3 tools/gen_tables.py     # regenerates out/sunvox_lib/sv_tables.jsfx-inc from the C sources
python3 tools/build_spectravoice.py   # tools/spectravoice_template.jsfx + tools/spectravoice_ui.eel -> out/SunVox_SpectraVoice.jsfx
sh tests/eel/build.sh; python3 tests/ui_test.py          # builds jsfx_run / gfx_run / compile_check; SpectraVoice @gfx panel tests
python3 tests/render_gfx.py OUT.png [--w 640 --h 520 --state demo|default --hover ROW,COL --pixel-scale 2]   # offline mockup render
sh ref/build_fmx.sh             # FMX refs: svref_fmx_strict, svref_fmx_fast, official/svofficial_fmx
python3 tools/build_fmx.py      # tools/fmx_template.jsfx + tools/fmx_ui.eel -> out/SunVox_FMX.jsfx
python3 tests/run_tests_fmx.py  # -> tests/results_FMX.md, results_FMX.csv (--keep, --only=<substring>)
python3 tests/ui_test_fmx.py    # FMX @gfx panel tests (97)
python3 tests/test_features_fmx.py   # FMX pitch bend + custom wave tests (52); needs tests/eel/jsfx_run (sh tests/eel/build.sh)
python3 tools/make_fmx_waves.py      # out/FMXWaves/*.wav example waves
python3 tools/build_generator.py   # tools/generator_template.jsfx + tools/generator_ui.eel -> out/SunVox_Generator.jsfx
python3 tests/run_tests.py --only=Generator   # 52 Generator cases (incl. 21 drawn-wave cases) -> tests/results_Generator.md / .csv
python3 tests/test_features_generator.py   # Generator pitch bend + drawn wave tests (65)
python3 tests/ui_test_generator.py         # Generator @gfx panel tests (147)
python3 tests/render_gfx_generator.py OUT.png [--w 720 --h 380 --state default|demo|typeN --hover N --editor --mouse X,Y --bend 0.84 --pixel-scale 2]   # Generator mockup render
python3 tests/render_gfx_fmx.py OUT.png [--w 780 --h 560 --state demo|default --hover N --editor --mouse X,Y --bend 0.84]   # FMX mockup render
sh ref/build_gen2.sh                       # Analog Generator refs: svref_gen2_strict, svref_gen2_fast, official/svofficial_gen2
python3 tools/build_analoggen.py           # tools/analoggen_template.jsfx + tools/analoggen_ui.eel -> out/SunVox_AnalogGenerator.jsfx
python3 tests/run_tests_analoggen.py       # 135 cases -> tests/results_AnalogGenerator.md / .csv (--keep, --only=<substring>)
python3 tests/test_features_analoggen.py  # pitch bend + table tests (73)
python3 tests/ui_test_analoggen.py        # @gfx panel tests (122)
python3 tests/render_gfx_analoggen.py OUT.png [--w 900 --h 600 --state demo|default|harm|typeN --editor --mouse X,Y --bend 1.5 --pixel-scale 2]
```

## Vocal Filter (`out/SunVox_VocalFilter.jsfx`, from `psynths_vocal_filter.cpp`)
Effect (stereo in / out, 4 s of silent input silences it, as in SunVox). A formant filter: up to 5 parallel RBJ band-pass
biquads (constant 0 dB peak) whose frequency / bandwidth / level follow the formants of a sung vowel. 4 voice types
(soprano, alto, tenor, bass) x 5 vowels (a e i o u) x 5 formants (Hz, bandwidth, level), parsed from the C tables by
`tools/build_vocal.py`. The vowel control slides along five slots (Vowel1..5, each picks one of the five vowels) and
interpolates linearly between neighbours.

**Sliders** (all hidden, `-` prefix; slider n = SunVox controller n-1 for 1..14, 15 = Precision): 1 Volume 0..512 (256),
2 Formant width 0..256 (128), 3 Intensity 0..256 (128), 4 Formants 1..5 (5), 5 Vowel 0..256 (0), 6 Voice type
soprano/alto/tenor/bass, 7 Channels stereo/mono (mono = left input only, sent to both outputs), 8 Random frequency
0..1024 (0), 9 Random seed 0..32768 (0), 10..14 Vowel1..5 (a e i o u), 15 Precision. Precision as in the other ports:
0 = strict source order, 1 = fast (doubles), 2 = official x86_64 build (default).

**What is bit-exact and how** (all float32 operations emulated with `sv_f32`):
- The integer part (vowel interpolation, the `pseudo_random` LCG seeded `(seed+voice)*32768+vowel*15+a`, mirroring at 100 / 8000 Hz,
  `bw = table_bw*width/128`, level = `min(256, level+intensity)*volume/256`) is plain C int arithmetic (`sv_idiv`, `sv_lcg`).
- A formant whose level is 0 is skipped and its filter state is left untouched (SunVox: `ff_do` returns early). The module is
  silent after `4*srate` samples of silent input (float build: `empty_frames_counter_max = srate*4`).
- Mode 0: the source is C++, so `cos(w0)` / `sin(w0)` with a `float` argument resolve to the float overloads = glibc `sinf` /
  `cosf` (I first used the double functions and was off by one float ulp in ~1% of coefficients; the strict reference showed it).
  They are the exact glibc 2.41 port (`vf_sincosf`, same constants as `svs_sinf`).
- Mode 2 (found by disassembling the official `sunvox.so`, gcc -ffast-math): glibc `sincosf` once per formant, then
  `alpha = f32(f32(bw*sin) * f32(0.5/f0))`, `r = f32(1/f32(alpha+1))`, `b0a0 = r*alpha`, `b2a0 = -b0a0`, `a1a0 = f32(f32(-2*cos)*r)`,
  `a2a0 = f32(f32(1-alpha)*r)`; the filter loop is `v = (b2*x2 - a2*y2) + (b0*x - a1*y1)` and the output `amp*v + out`.
  (The local `svref_vocal_fast` build is NOT the same code: gcc vectorizes the coefficient code there with libmvec + `rcpps`.
  So mode 2 is compared to the official library, not to the local -ffast-math build.)

**Accuracy** (`tests/results_VocalFilter.md/.csv`, 131 cases, 1 s each unless noted: every vowel position incl. the 5 slot
positions and both interpolation halves, all 4 voices, formant counts 1..5, width / intensity / volume extremes incl. 0
(all-zero levels), random 1..1024 with several seeds, vowel-map permutations, mono, parameter changes at block boundaries
and vowel automation, silence / impulse / burst / tiny / noise / saw / sweep inputs, sample rates 22.05 .. 192 kHz):
- mode 0 vs the strict build of the C source: **130 / 131 bit-identical**;
- mode 2 vs the official `sunvox.so`: **127 / 128 comparable cases bit-identical** (the official library always renders at
  >= 44.1 kHz, so 22.05 / 32 / 8 kHz are not comparable);
- the one case that is not identical in either mode is `long_silence_cut` (7 s: burst, silence, burst): the JSFX cuts after exactly
  4 s of silent input, SunVox counts whole engine buffers, so SunVox lets the filters ring up to one buffer longer. The
  difference is a decay tail below -128 dBFS (max error 2.7e-07 on a 0.011 peak) and the filter states frozen at the cut differ
  by the same amount afterwards;
- mode 1 (fast) differs from mode 0 by float32 rounding noise: max 2.7e-04 abs at 192 kHz, typically 1e-6 (peak 0.2).
Engine quirk, not reproduced (it belongs to SunVox's engine, not the module): after a mono -> stereo switch the official engine
delivers silence on input channel 1 for the first engine buffer (consistent with the channel count changing only inside
the module's render call, after the engine has mixed its inputs; inferred from the result, not from the engine source). The test applies that to the JSFX *input* (`in_*_z.f32`) for the two cases with such a switch (`mono_toggle`,
`param_changes`); with that, both are bit-identical to the official library. The effect is a short (< 1 buffer) transient on R.
One deliberate deviation: a formant frequency at or above Nyquist (only possible at sample rates below 16.4 kHz with the
random control; below ~10 kHz even without it, soprano F5 = 4950 Hz) makes SunVox's filter unstable (inf / NaN). The JSFX clamps `f0` to
`0.49 * srate` when `2*f0 > 0.98*srate`. Test `srate8000_random_unstable`: the reference outputs NaN, the JSFX stays finite.
The clamp never triggers at 44.1 kHz and above (formants are <= 8000 Hz).

**CPU / memory.** Per sample: only the formants with a non-zero level run, mono runs one channel. The offline EEL2 runner
(bytecode interpreter, much slower than REAPER's JIT) renders 5 stereo formants at 2.8x realtime in the exact modes, ~10x in fast
mode, 0.7x at 192 kHz; REAPER's native JIT is typically at least 10x faster than that interpreter, so I expect roughly 1 to 4 %
of one core per instance at 44.1 kHz (an estimate, not measured in REAPER). Coefficients are recomputed only when a control
changes (per @block). Memory: `sv_memtop` = 4704 slots. The panel: ~0.6 ms per frame in the interpreter, of which the display
model is ~0.1 ms and only on change.

### Vocal Filter user interface (@gfx panel)
`@gfx 640 400`; laid out in 640x400 logical units, scaled by `min(w/640, h/400)` (all of it visible at 320x200 ... 2560x1600,
HiDPI via `gfx_ext_retina`, extra width / height goes to the display; one row of ten controls at >= 1000 logical units wide).
Top left: **formant display**, the frequency response of all formant filters together (log Hz 60..12k or Nyquist, -48..+12 dB,
192 columns) with every formant marked: coloured line + label `F1 669` (Hz, staggered over three rows so labels do not collide),
a dot on the curve at the peak, a bar underneath for its bandwidth; formants whose level is 0 are drawn grey as "off", formants
beyond the Formants count are not drawn; hover shows the frequency and dB under the pointer. Top right: **vowel map**, the
five slots in F1 / F2 space (classic vowel chart) with the path the Vowel control travels and the current vowel (orange).
Below: the **vowel bar** (click / drag = absolute position, the five slot positions are the ticks), the five **vowel slot** cells
under their ticks (the slots that are blended right now are underlined in proportion), and the control grid: Volume, Formant
width, Intensity, Formants, Voice type, Random frequency, Random seed (greyed while random is 0), Channels, Precision and a
read-out of the current vowel ("a > e 37%"). Status line: help for the control under the mouse, else the key hints.
Editing as FMX / SpectraVoice: drag (up / right = more, Shift or Ctrl = x0.1, both = x0.01; on the vowel bar Shift/Ctrl = relative
fine drag), wheel (Shift/Ctrl = 1 unit), double-click = SunVox default, click / Shift-click steps enum cells, right-click = menu
(enum: pick a value; number: default / min / max). Every edit writes the slider, `slider_automate()` (touch automation) and is applied
in the next @block (heard while dragging); at the end of the gesture the touch ends, `sliderchange()` is called and one undo point
is set (`sliderchange(-1)`). All display data comes from the slider values through the panel's own copies of the formant maths
(EEL2 locals are static, so the GUI never calls functions the audio thread uses): thread safe, works with the transport stopped,
recomputed only when a value changed. Draws only rectangles and text (517 rectangles per frame at 640x400).
Tests: `tests/ui_test_vocal.py` (86 checks, all pass, incl. "the panel's formant model equals the DSP's `PF[]` in 40 random states",
"recomputed once per change", every size / DPI, all gestures); mockups (offline renders of the real @gfx code, not REAPER screenshots):
`jsfx-release/vocalfilter_ui_mock.png` (demo state, 2x), `_default`, `_hover` (display), `_hover_bar` (slot help), `_hidpi`, `_small` (400x260), `_wide`, `_bass`.

Re-run: `sh ref/build_vocal.sh` (svref_vocal_strict / _fast, official/svofficial_vocal), `python3 tools/build_vocal.py`
(tools/vocal_template.jsfx + tools/vocal_ui.eel -> out/SunVox_VocalFilter.jsfx), `python3 tests/run_tests_vocal.py`
(-> results_VocalFilter.md/.csv, `--only=<substring>`, `--keep`), `python3 tests/ui_test_vocal.py`,
`python3 tests/render_gfx_vocal.py OUT.png [--state default|demo|bass|sparse --w 640 --h 400 --hover disp|map|vbar|N --pixel-scale 2]`.
Compile check of all sections: `tests/compile_check_VocalFilter.txt`. Files added by this port only: `out/SunVox_VocalFilter.jsfx`,
`tools/build_vocal.py`, `tools/vocal_template.jsfx`, `tools/vocal_ui.eel`, `ref/build_vocal.sh`, `ref/svref_vocal.cpp`,
`ref/official/svofficial_vocal.c`, `tests/run_tests_vocal.py`, `tests/ui_test_vocal.py`, `tests/render_gfx_vocal.py`,
`tests/results_VocalFilter.*`; no shared include and no other port was changed.

## FFT (`out/SunVox_FFT.jsfx`, from `psynths_fft.cpp`)
Effect (stereo in / out, 70 KB, with MIT notice): SunVox's "FFT" module, an FFT-based frequency transformator. The input is cut into
frames of 64..8192 samples (hop = frame, frame/2 or frame/4 for overlap off / 2x / 4x), each frame goes through a forward FFT, a chain
of spectrum manipulations, an inverse FFT and (with overlap) a Hann window + overlap-add. Stage order exactly as in SunVox: random
frequency spread -> noise reduction -> phase gain -> all-pass -> random phase -> random phase (lite) -> frequency shift -> deform 1 ->
deform 2 -> HP / LP cutoff -> volume; feedback adds the previous inverse-FFT result to the next frame's input.

**Sliders** (all hidden, `-` prefix; slider n = SunVox controller n-1 for 1..17): 1 Sample rate (8000..192000 Hz, default 44100;
the module works at this rate, the buffer is in samples of THIS rate, SunVox's spline resampler pair converts to / from the host rate and
is off when the rates are equal), 2 Channels (mono = left input only, sent to both outputs), 3 Buffer size 64..8192 (1024), 4 Overlap
off / 2x / 4x (2x), 5 Feedback, 6 Noise reduction, 7 Phase gain (16384 = unchanged, 0 = magnitudes only), 8 All-pass, 9 Random frequency
spread, 10 Random phase, 11 Random phase (lite), 12 Freq shift 0..8192 (4096 = none; +-4096 = +-half the bins), 13 Deform 1, 14 Deform 2,
15 HP cutoff, 16 LP cutoff (both **linear in frequency**: 32768 = Nyquist of the module rate; the slider "sqr" shape only affects REAPER's own
slider display, the panel does not use it), 17 Volume (32768); then 18 Precision, 19 Random seed (0 = from the clock, as SunVox seeds it when
the module is created; any other value repeats), 20 Report latency (PDC, default on). One deliberate difference from SunVox: its default is
mono, the JSFX defaults to stereo.

**Latency / input.** The JSFX renders in internal blocks of 128 host frames (any host block size works, tested 64 / 97 / 100 / 256 / 512), so it hears its input one block late: the total delay is 128 + the frame length converted to the
host rate, and "Report latency" tells REAPER (plugin delay compensation). The input is treated as always present (SunVox's silence
auto-stop never triggers).

**Precision** (hidden slider 18; the brief asked for 2 as the default, **the default is 1 (fast)** because the two bit-exact modes
emulate the whole float32 FFT and cost far more CPU, see below):
- 0 = source order: every float operation of the C source emulated (`sv_f32`), including the float overloads the C++ source picks
  (`atan2f`, `sqrtf`, `cosf`, `sinf`; `cosf` is a new port next to `svs_sinf`, and `sinf` / `cosf` for |x| >= 120 use a port of glibc's
  `reduce_large` (4/pi table, 32x96-bit multiply done in 16-bit limbs) because Deform 1 produces phases up to ~1.3e4 rad);
- 2 = official: the same with the operation order of the official x86_64 binary (found by disassembly, FFT butterflies), plus the
  Hann window of that build (below);
- 1 = fast: doubles + REAPER's native `fft()`; float32 rounding only where the C code's rounding is large (the frequency-shift phase
  accumulator adds ~1e2 rad per frame: a double would drift audibly).

**Hann window and libmvec.** gcc -ffast-math vectorizes the window loop `sinf(M_PI*i/size2)` in the official build with glibc's libmvec
`_ZGVbN4v_sinf`, which differs from scalar `sinf` in 3345 of the 16320 window entries over the 8 sizes (by -2..+1 float steps). Mode 2
applies that table: `tools/build_fft.py` compiles a small C probe against this machine's libmvec and embeds the deltas (2 bits per entry,
680 numbers in `WCP[]`); `fft_make_window` applies them to the `sinf` value before squaring. This took overlap 1x / 2x cases from
"last-bit differences in ~60% of the samples" to bit-identical. (The official library is the Linux build running against this box's glibc;
Windows SunVox builds will round differently anyway: this mode is for A/B against `sunvox.so`, not something to depend on.)

**Accuracy** (`tests/run_tests_fft.py`, `tests/results_FFT.md/.csv`, 130 cases, 1 s each unless stated; references block 128, the first 128
input frames silent): buffers 64..8192 x overlap 0 / 1 / 2, mono / stereo, every control at several values incl. extremes, freq shift
+-1..+-4096, HP / LP incl. crossed and equal, combinations, denormal / loud / impulse / sweep / burst inputs, all 10 module rates at a
44.1 kHz host, hosts at 48 / 88.2 / 96 / 192 kHz with and without resampling, parameter changes during playback (buffer size, overlap,
shift / phase, channels, rate, cutoffs / volume, feedback), host block sizes 64 / 97 / 100 / 256 / 512:
- mode 0 vs the strict build of the C source (`ref/svref_fft_strict`): **130 / 130 bit-identical**;
- mode 2 vs the official `sunvox.so`: **93 / 116 comparable cases bit-identical** (14 are not comparable: the random controls are
  clock-seeded in the official library, and it renders sample rates below 44.1 kHz as 44.1 kHz). The other 23:
  - ~10 cases with differences <= 1e-8 .. 6e-8 in a handful of samples (`buf64 / 128 / 256` with overlap, `impulse_ov2`, ...) or <= 1e-13
    in the decaying tails (192 kHz host, parameter-change cases): the window table is right for most entries but not every vector lane
    / position; cause not found, inaudible;
  - Phase gain 0 (`sqrt(re*re+im*im)` only; 2.4e-7 .. 9.5e-7 on zero-phase pulses) and the Deform 1 / Deform 2 / loud-input cases (up to
    7.6e-6 absolute on a 0.5 peak): gcc vectorizes the atan2 / sincos / sqrt loops with libmvec / reassociation; not reproduced.
    These are -120 dB or lower;
  - `chg_stereo`: after a mono -> stereo switch the official engine delivers silence on input channel 1 for its first engine buffer
    (same engine quirk as in the Vocal Filter section; 128 output frames are masked in that case; the rest differs by 2e-7).
- mode 1 vs the strict reference: median 8e-7, worst 1.8e-4 (Deform 1 at 32768: phase * bin number amplifies float rounding in the
  atan2 chain by up to 4096x, so any double implementation differs; SunVox's own result is just as "noisy").
- mode 2 vs the strict reference: <= 5e-4 in the Deform 1 cases (same reason), otherwise ~2e-6.

**CPU / memory.** Offline EEL2 runner (bytecode interpreter, much slower than REAPER's JIT), stereo, buffer 1024, overlap 2x, 44.1 kHz:
fast mode 8..33x realtime depending on the setting (~20x at the defaults), bit-exact modes 0.2..1.1x (the float32 FFT emulation
dominates; larger frames and 4x overlap are the slowest). REAPER's JIT is typically >= 10x faster than that interpreter, so I expect the
fast default at roughly 1 % of one core and the bit-exact modes at 10..50 % per instance (an estimate, not measured in REAPER): use
them for A/B only. Nothing heavy runs on the audio thread at control changes: the Hann window is built in `@slider` (staged in
`WINN`, copied in at the next frame boundary). `sv_memtop` = 117000 slots. The panel runs in the GUI thread only; the audio thread
publishes 200 band peaks of the input and the output spectrum (25 times per second, `DSP_IN` / `DSP_OUT`, a few hundred flops).

### FFT user interface (@gfx panel)
`@gfx 640 520`; laid out in 640x520 logical units, scaled by `min(w/640, h/520)` (everything visible from 360x700 / 480x400 up to
2560x1560, HiDPI via `gfx_ext_retina`, extra height goes to the display, two rows of ten controls at >= 1000 logical units wide).
Same toolkit as SpectraVoice / FMX / Vocal Filter: drag (Shift or Ctrl = fine /10, both = /100), wheel (Shift / Ctrl = 1 unit),
double-click = default, right-click = menu (enum: pick, numeric: reset / minimum / maximum), enum cells click = next (Shift = previous).
Sliders are hidden and edited through `slider_automate` with a touch-end and one undo point at the end of each gesture; the DSP follows
the mouse live (`ui_commit` -> `sv_apply()` at the next `@block`). Status bar: help text for the control under the pointer.
- **Spectrum display** (top, fills the window above the controls): log frequency axis 20 Hz .. Nyquist, 0 .. -96 dB, 200 bands. Dim
  blue = input of the FFT stage, orange = output (after all stages, before the inverse FFT), release 45 dB/s, grid + labels. The rejected
  ranges of the HP / LP cut-offs are shaded and their lines (red = HP, blue = LP) are **draggable in the spectrum** (grab a line within
  6 px, double-click = reset, right-click = menu, dragging off the edge = no cut).
- **Controls** (5 x 4 grid): Sample rate, Channels, Buffer, Overlap, Volume / Feedback, Noise reduction, Phase gain, All-pass, Freq
  shift (shown as "+40 bins") / Random freq spread, Random phase, Random phase (lite), Deform 1, Deform 2 / HP cutoff, LP cutoff (shown in
  Hz) / Precision, Random seed ("from clock" at 0), Report latency. Title bar: frame length, module rate and the reported latency.
- Tests: `tests/ui_test_fft.py` (65 checks: sliders and defaults, drag / fine / wheel / double-click / menus, the HP / LP lines,
  notifications, live apply, the spectrum numbers produced by the audio thread against a bin-centred 0.5 sine = -6.0 dB, bounds at 7
  window sizes) runs the real code in `tests/eel/gfx_run_fft`; `tests/render_gfx_fft.py` renders mock-ups (`jsfx-release/fft_ui_mock*.png`:
  default, HiDPI, wide, hover, small; they are drawn from the real draw list with Liberation Sans, not REAPER screenshots; the spectrum in
  them is a synthetic demo spectrum).

**Re-run:** `python3 tools/build_fft.py` (generates `out/SunVox_FFT.jsfx` from `tools/fft_template.jsfx` + `tools/fft_ui.eel`;
needs gcc for the window table), `sh ref/build_fft.sh` (references), `sh tests/eel/build_fft.sh` (runners), `python3 tests/run_tests_fft.py`,
`python3 tests/ui_test_fft.py`, `python3 tests/render_gfx_fft.py OUT.png`. Compile check: `tests/compile_check_FFT.txt`.
**Not covered:** the official engine's start-up quirks beyond the one above, resampler behaviour at host rates below 44.1 kHz (the
library cannot render them), REAPER itself (nothing here ran inside REAPER; `fft()` / `fft_permute()` / `sprintf("%+d")` are used as
documented).

## Analog Generator (`out/SunVox_AnalogGenerator.jsfx`, from `psynths_generator2.cpp`, added 2026-12-03)
Instrument ("SunVox Analog Generator (port)", MIDI in, stereo out, no audio input, ~107 KB, MIT notice at the end): SunVox's
polyphonic subtractive synth. Oscillator 1 (17 waveforms: triangle, saw, square with duty cycle, noise, drawn, sin, hsin, asin, drawn
spline, noise spline, white / pink / red / blue / violet / grey noise, harmonics), oscillator 2 (same waveform, pitch offset in 1/64
semitones, volume, start phase, 9 combine modes: add, sub, mul, min, max, AND, XOR, min abs, max abs), noise, attack / release volume
envelope with sustain, state-variable filter (LP / HP / BP / notch, 12 or 24 dB) with its own envelope, HQ / LQ, stereo / mono. The engine
runs at 44100 Hz (64-frame ticks) and goes through SunVox's 4-point spline resampler (`psynth_net.cpp`, ported) at other host rates.
MIDI note N = SunVox note N (MIDI 60 = C5 = 523 Hz; Relative note -12 = standard pitch), velocity = `floor(v*128/127)*2`, CC123 = all
notes off (release), CC120 = all sound off, polyphony 1..32 with SunVox's voice allocation. Shared includes unchanged.

**Sliders** (1..42 hidden, `-` prefix; slider n = SunVox controller n-1 for 1..22, ranges and defaults from SunVox's registration,
checked by `ui_test_analoggen.py`): 1 Volume (80), 2 Waveform (triangle), 3 Panning (shown -128..128 = SunVox 0..256), 4 Attack, 5 Release,
6 Sustain (on), 7 Exponential envelope (on), 8 Duty cycle (0..1024, 512), 9 Osc2 pitch (shown -1000..1000 = SunVox 0..2000), 10 Filter
type (off), 11 F.freq (0..14000 Hz, 14000), 12 F.resonance (0..1530), 13 F.exponential freq (on), 14 F.attack, 15 F.release, 16 F.envelope
(off / sustainOFF / sustainON), 17 Polyphony (16), 18 Mode (HQmono), 19 Noise, 20 Osc2 volume (32768), 21 Osc2 mode (add), 22 Osc2 phase;
then 23 Relative note and 24 Finetune (module properties), 25 Precision (official), 26 Bend range (2), 27 table revision (dirty flag),
28..42 the 15 module options in SunVox's menu order (volume envelope scaling per key, filter envelope scaling per key, volume scaling per
key, filter freq scaling per key, ... reverse, filter freq = note freq, velocity-dependent filter freq, ... resonance, frequency / 2,
smooth frequency change (on; no audible effect with MIDI notes, kept for completeness), increased freq accuracy, retain phase, random
phase, true zero attack / release, always play Osc2). Slider 43 (visible) = wave file (`REAPER\Data\FMXWaves`).

**Precision** (slider 25): 0 = strict (every float32 operation of the C source in IEEE order), 1 = fast (doubles), **2 = official
(default)**: float32 like 0 but in the operation order of the official x86_64 library (-ffast-math), found by disassembly and verified:
filter `high = (inp - q'*d1) - low` with f' = f/1024, q' = q/1024; notch LQ `inp - q'*d1`, HQ `(d3 + sn) * 0.5` with `d3 = inp - q'*band`;
pink / blue noise sum `(s2 + v*a3) + (s0 + s1)`; and the sine family (sin, hsin, asin, harmonics) through glibc's libmvec `_ZGVbN4v_sinf`
for the first `n - (n & 3)` frames of each loop call and scalar `sinf` for the rest (both ported bit-exactly). Because the vector / scalar
split depends on where a render call starts and ends, MIDI events that change nothing (other CCs, a bend to the value the channel already
has, CC121 on a centred channel) are applied without splitting the render, as SunVox would never see them.
In the exact modes both float32 sines are memoised per phase index (two 2^21-slot tables, pure functions, so bit-identical): 2..4x
faster for the sine types. `sv_memtop` = 5242880 slots (the tables sit at 1048576..5242880; < REAPER's default 8M slots; fast mode never
touches them; up to ~32 MB per instance once filled).

**Accuracy** (`tests/run_tests_analoggen.py`, `tests/results_AnalogGenerator.md/.csv`, 135 cases of 1 s, host block 256: all 17 waveforms x
HQ / LQ / stereo with osc2, duty cycles, all filter types x modes, filter envelopes (both sustain modes, exp / linear freq, resonance),
filter sweeps, all 9 osc2 modes (saw and sine), osc2 volume / phase changes, envelopes, each of the 15 options, noise mix, waveform /
controller changes mid-note, drawn wave / drawn spline / harmonics with custom tables (dense, sparse, negative), polyphony 1..32 with
voice stealing, high / low notes, relative note / finetune, hosts at 48 / 96 / 22.05 kHz through the resampler):
- strict (0) vs the strict build of the unmodified source (`ref/svref_gen2_strict`): **135 / 135 bit-identical**;
- official (2) vs the -ffast-math build (`ref/svref_gen2_fast`): **135 / 135 bit-identical**;
- official (2) vs the official prebuilt `sunvox.so`: **119 / 119 comparable cases bit-identical** (16 not comparable: noise / random phase
  are seeded from the wall clock in the official library; its API cannot set relative note / finetune; it renders hosts below 44.1 kHz at
  44.1 kHz). The official library and the -ffast-math build agree in all 119, while the strict and -ffast-math builds of SunVox itself
  differ in 70 of the 135 cases (so the "official" order matters).
- fast (1) vs strict: median 1e-7, worst 1.7e-3 (bitwise AND / XOR osc2 modes, which quantise to int16 and amplify any rounding).
Noise / random phase use SunVox's generators seeded as at time 0 (reproducible; SunVox seeds from the clock, so the noise differs from a
given SunVox session, as it does between two SunVox sessions).

**Pitch bend** (not in SunVox; same design as Generator / FMX): per MIDI channel, range = slider 26 (0..24, default 2, 0 = off), CC121
resets, ~4 ms one-pole smoothing evaluated every 64 frames, sample-accurate. **At centre nothing of it runs: output bit-identical to no
bend events in all modes** (tested: 6 waveforms x 3 precisions with centre events / CC121 mixed in). While bent the voice delta is
`floor(freq * 2^(bend/12) * 65536 / 44100)` (no SunVox `& ~3` rounding, so sweeps don't step; 0.33 cent max error at +24 st).
Tests (`tests/test_features_analoggen.py`, 73 checks): ratio at 6 bend values within 0.4 cent, per-channel isolation, first changed
sample = event + 1, +2 st jump glides monotonically and settles within 1 cent in 19.6 ms without a click, +4 st sweep follows the ideal ramp
(ripple 0.17 cent rms), new notes / release tails follow, CC121, range change while bent, 48 / 96 kHz, all waveforms bounded, 16 voices
with 3 channels bending. A bug found by these tests and fixed: EEL2 names are case-insensitive, so a local `pbm` hid the global array
`PBM` (moving bends updated only every other block).

**Drawn wave / harmonics table.** SunVox keeps ONE `int8 drawn_wave[32]` for both the drawn types (32 steps; drawn spline interpolates)
and harmonics (amplitude of harmonic n = (v/128)^4 with the sign of v, 127 counts as 128). The panel edits it in two views (step editor,
bar editor). Saved by `@serialize` as `[version 1][file slider value][32 values]` (34 floats; missing / unknown / truncated data ignored,
values clamped and rounded); kept across `@init` re-runs; slider 27 is bumped once per edit (dirty flag) and each gesture ends with one undo
point. The wave file slider loads a .wav / .txt / .raw (whole file = one cycle; resampled to 256 points, scaled down if it peaks above 1,
averaged 8:1 to 32 steps, x127) exactly like the Generator (6 file layouts tested against an independent model, max error 0); a saved
project / preset wins over re-reading the file.

**CPU / memory.** Offline EEL2 runner (portable bytecode interpreter; REAPER's JIT is typically >= 10x faster), 8 voices, 44.1 kHz, x
realtime for strict / fast / official: default patch (triangle, HQ mono) 8.8 / 10.5 / 8.4; saw + osc2 + LP 24 dB + HQ stereo 0.9 / 2.5 / 0.9;
sine + osc2 HQ stereo 3.7 / 10.5 / 2.4; harmonics with the default table (32 sines per voice) 0.4 / 1.0 / 0.4. So I expect roughly 1 %
of a core for simple patches and up to ~10..25 % for 8 voices of filtered stereo / harmonics in the exact modes (an estimate, not measured
in REAPER). The exact modes are realtime-capable, so the default stays **official**; pick fast (1) for dense harmonics patches if CPU matters.

### Analog Generator user interface (@gfx panel)
`@gfx 900 600`; laid out in 900x600 logical units, scaled by `min(w/900, h/600)` (min 0.4), HiDPI via `gfx_ext_retina`. Same toolkit as
the other panels: drag (Shift or Ctrl = fine /10, both = /100), wheel (Shift / Ctrl = 1 unit; a wheel gesture ends 0.4 s after the last
step), double-click = default, right-click = menu (enum: pick; numeric: reset / min / max / x2 / half; switch: off / on / reset), enum
cells click = next (Shift = previous). Every edit calls `slider_automate`, the DSP follows live (`ui_commit` -> `g2_apply()` at the next
`@block`), the end of a gesture = `sliderchange` + one undo point. The panel code never calls the audio functions (checked by the test).
Status bar: help for the control under the pointer.
- Title bar: "Drawn wave" / "Harmonics" buttons with a thumbnail of the table, mode, bend in progress, voice count.
- OSC 1: one period of the waveform (click: table editor) + Waveform, Duty cycle (dimmed unless square), Volume, Panning, Noise.
- OSC 2: osc1 (grey), osc2 with its pitch offset, phase and volume (orange) and the combination (blue) over two periods; Pitch (shown
  "+448 (+7.00 st)"), Volume, Mode, Phase. Says so when osc2 is off (pitch offset 0 and "Always play Osc2" off).
- AMP ENVELOPE: attack / sustain / release shape with SunVox's times at 44.1 kHz; Attack, Release, Sustain, Exp. envelope.
- FILTER: the magnitude response (20 Hz .. 22 kHz, +24 .. -24 dB, clamped; HQ = 2x oversampled SVF, LQ, 24 dB = two stages) computed from SunVox's
  coefficient formula, **live**: with a filter envelope and voices playing it follows the current cutoff of the last voice rendered (published
  by the audio code as `ui_fcur`); next to it the filter envelope picture; Filter type, Freq, Resonance, Exp. freq, F. attack, F. release, F. envelope.
- GLOBAL: Polyphony, Mode, Relative note, Finetune, Bend range, Precision, "Edit drawn wave..." / "Edit harmonics...", MIDI notes.
- OPTIONS: the 15 switches (5 x 3); SunVox's links are kept (retain phase / random phase exclude each other, "filter freq = note freq"
  clears both filter key scalings).
- Table editor (modal; title buttons, GLOBAL buttons or a click on the OSC 1 picture; Esc / X / click outside closes): drawn view = 32
  steps, drag to draw (strokes interpolate; SunVox's value formula), harmonics view = 32 bars with the real amplitude (v/128)^4 as an inner
  bar and a dead zone around 0; buttons Harmonics/Wave view, Reset, Clear, Smooth, Normalize, Invert, Reverse, Waveform cell; right-click
  menus (drawn: shapes, DC removal, ...; harmonics: saw / square / triangle / sine / first 8 / even series); double-click = SunVox's table.
- Tests: `tests/ui_test_analoggen.py` (122 checks: sliders + SunVox defaults + option order parsed from the C source, drag / fine / wheel /
  double-click / enum / menus, notifications and undo points, live apply, option links, captions and help, the table editor in both
  views, @serialize, bounds of every rectangle and text at 8 window sizes x 3 states, hit-testing at every size). Mock-ups
  (`tests/render_gfx_analoggen.py`, real draw list replayed with PIL and Liberation Sans, not REAPER screenshots): `jsfx-release/analoggen_ui_mock.png`
  (demo patch), `_default`, `_hover`, `_bend`, `_harm_osc` (harmonics waveform), `_editor` (drawn view), `_harmonics` (harmonics view),
  `_hidpi` (1800x1200), `_small` (450x300), `_wide` (1500x600). Compile check: `tests/compile_check_AnalogGenerator.txt`.

**Not covered / limits:** nothing ran inside REAPER (offline WDL EEL2 only); CPU numbers are from the interpreter; the official-mode
libmvec / -ffast-math order is that of the Linux x86_64 library (other SunVox builds may round differently); the official library could
not be compared for noise / random phase, relative note / finetune and hosts below 44.1 kHz (the strict / fast references cover them);
"smooth frequency change" only matters for SunVox pattern effects, which MIDI does not have.

## Reverb+ (`SunVox_ReverbPlus.jsfx`, "SunVox Reverb+ (port-based)") - extends the Reverb port
Sources: `tools/reverbplus_template.jsfx` + `tools/reverbplus_ui.eel` + `tools/reverbplus_shg.txt` (shimmer calibration) through
`python3 tools/build_reverbplus.py` -> `jsfx-release/SunVox_ReverbPlus.jsfx`. Tests: `tests/test_reverbplus.py [identity|stab|cpu|shim|fade|all]`
(results in `tests/work_reverbplus/results_all.txt`), mock-up `tests/render_gfx_reverbplus.py` -> `jsfx-release/reverbplus_ui_mock.png`.
The plugin uses the same `sunvox_lib/sv_common.jsfx-inc` as the other ports. The faithful `SunVox_Reverb.jsfx` is untouched. Licence: MIT notice for Zolotov / WarmPlace.ru kept,
plus a line saying the extensions are not in SunVox. Everything is hidden sliders + an @gfx panel (640x400, resizable, HiDPI, slider_automate, undo points, status-bar help).

Sliders 1-11 = the SunVox Reverb controls exactly as in `SunVox_Reverb.jsfx` (same order, ranges, defaults, precision modes). New, after them:
| slider | var | range (default) | meaning |
|---|---|---|---|
| 12 | `sv_pre` | 0..500 ms (0) | pre-delay of the signal entering the reverb (slewed, fractional read); dry is not delayed |
| 13 | `sv_mrate` | 1..100 (10) | mod rate = value/20 Hz (0.05-5 Hz) |
| 14 | `sv_mdep` | 0..100 % (0) | delay-length modulation: every comb reads `size - m` samples (m = 0..10 ms x depth, own LFO phase per comb, linear interpolation) |
| 15 | `sv_sha` | 0..100 % (0) | shimmer amount |
| 16 | `sv_shi` | 0..6 (0) | interval: +12, +7, +12 & +7, +5, -12, +24, -12 & +12 |
| 17 | `sv_sht` | 0..100 (65) | shimmer tone, 2-pole low-pass 800 Hz .. 20 kHz (800 x 25^(v/100)) |
| 18 | `sv_shlo` | 20..500 Hz (120) | shimmer low cut (1-pole high-pass before the shifter) |
| 19 | `sv_shw` | 30..150 ms (80) | shifter window (voice 2 uses 1.17x for decorrelation) |
| 20 | `sv_lod` | 0..100 % (0) | low damp: in-loop low cut, `s -= amt * lowpass(s)` per comb |
| 21 | `sv_lof` | 40..800 Hz (200) | low damp frequency |
| 22 | `sv_hid` | 0..100 % (0) | high damp: extra 1-pole low-pass per comb, 20 kHz x 0.15^amt (down to 3 kHz) |
| 23 | `sv_hold` | off/on | hold: input + shimmer muted (20 ms), feedback 1, damping and tone filters bypassed (20 ms) |
| 24 | `sv_duck` | 0..100 % (0) | ducking depth from the dry input (peak follower, 5 ms attack; gain = 1 - amt x min(1, 3 x env)) |
| 25 | `sv_dr` | 50..2000 ms (400) | duck release |
| 26 | `sv_shfade` | 0..10000 ms (0) | shimmer fade-in (swell): 0 = immediate (bit-identical to v2); otherwise, after a quiet gap, new shimmer ramps 0→1 over this time (smoothstep S-curve). Wheel step 50 ms; values ≥ 1 s display as seconds |
Shimmer = Strymon BigSky-style "regen": wet tap (mono sum x wet gain without the Wet slider) -> high-pass -> 1 or 2 dual-head pitch shifters
(two read heads half a window apart, sine-window crossfade, power-complementary, linear interpolated reads) -> 2-pole low-pass ->
x amount x 0.76 (loop calibration) -> soft limiter (linear to 0.4, saturates at 1.0) -> added to the comb input of the next sample, so each trip around the loop climbs by
the interval. Two-voice intervals use 0.75 per voice. Calibrated (noise burst, default settings, +12): 0-80 % = decays progressively slower, 100 % = endless bloom (stays level).
The wet output of the extended path also has a safety soft clip (linear to 4, saturates at 8 = +18 dBFS) and a NaN / blow-up reset.
Display: wet level history (peak per 50 ms, 10 s, input + ducking overlaid; written by @sample, read by @gfx) and an estimated tail
(RT60 from Feedback and Room size, low-frequency, before Damp; flat "infinite" when Freeze or Hold).

**Deviations from SunVox:** every extension is not in SunVox. While any extension is on (or still settling: pre-delay / mod / shimmer / tone / hold / duck slews),
the core runs a double-precision "extended" bank, so the Precision slider only picks the DC-blocker order there; with all extensions neutral the original float32-exact
path runs. Switching between the two paths is continuous (same buffers and filter state), but not bit-exact at the moment of switching. SunVox's own Freeze (slider 6)
is kept as is (input keeps feeding the tail); Hold is the true freeze. Mono modes: shimmer, pre-delay and duck work the same (left bank only).
**Tests:** bit-identity vs `SunVox_Reverb.jsfx` with all extensions neutral: 6/6 cases bit-identical (impulses; noise burst; source / fast / official precision; HQ mono, LQ, all-pass
off / improved; width, dry, room, seed, freeze), and the first 2 s are identical when extensions are switched on at 2 s. Stability, 20 s of +-0.8 noise at wet 256, dry 256, feedback 256,
mod 100 %, pre-delay 500 ms, room 128, shimmer 100 % tone 100 %: no NaN / inf in 6 configurations (+12 & +7, +24 with 30 ms window, -12 & +12 mono, LQ, hold toggled, hold + SunVox freeze);
output peak <= 7.4 (wet at 256 is +18 dB over the input by design, it saturates at 8), settled at ~6 after the bloom.
**CPU (portable interpreter, single core, so REAPER's JIT should be several times faster):** original Reverb official-exact 2.2x realtime (45 % of a core), fast 7.4x; Reverb+ neutral = same as the original (2.2x);
pre-delay + tone 5.2x; + mod 3.8x; + shimmer +12 4.2x; everything on incl. +12 & +7 and ducking 3.5x (29 % of a core in the interpreter), LQ 5.1x. Expect a few percent of one core in REAPER. The @gfx panel costs nothing on the audio thread.
**Not covered:** nothing ran inside REAPER; the shimmer was checked by measurements (pitch of a pure tone, level, tail decay), not by ear. Sustained pure tones through the shifter show some flutter
at (ratio - 1) / window Hz (inherent to two-head shifters); inside the reverb it blurs into the wash. Tuning by ear: Shimmer window (longer = smoother / smearier), Shimmer tone, Low cut, High damp, Mod depth.

### Reverb+ v2 fix (shimmer was inaudible in REAPER)
**Cause:** in v1 the shimmer was fed only by the reverb's own tail (the wet tap), never by the dry input, at a loop gain calibrated for the default long tail (Feedback 256).
At the usual lower Feedback / Wet settings the tail is short and quiet, so the shifted copy fed back was tiny: measured at Feedback 128, shimmer 50 % changed the wet signal by only +0.8 dB (+2 dB at 100 %), i.e. inaudible next to the dry signal. The offline
tests only used a long, loud tail (noise burst, Feedback 256), so they missed it. Memory (about 0.5 M slots, REAPER allows 8 M), @slider / @block activation and initialisation were checked and are fine; Hold also did not mute the shimmer feedback as documented.
**Fix:** (1) the shifter now also gets a **send of the pre-delayed dry input** (`SH_IN` = 3 x amount), so a note produces an octave-up bloom at any Feedback / Wet; the recirculating tail part keeps its calibration (`SH_G` = 0.76) and its own soft limiter
(linear to 0.5, saturates at 1.2, applied before the shifter), a backstop limiter (2 / 4) follows the shifter; (2) Hold now mutes the shimmer feedback too (`xin = (input + shimmer feedback) x (1 - hold)`); (3) shifter parameter `W` / local `w` renamed
(EEL2 names are case-insensitive). 100 % is still an endless bloom, 0 % and the neutral path are untouched (bit-identity re-checked 6/6).
**Measured (`python3 tests/test_reverbplus.py shim`, 48 kHz, block 512, plucks, wet only, shimmer 50 % +12 vs 0):** Feedback 256: +10.9 dB one octave up, +32.6 dB two octaves up, wet total +9.3 dB; Feedback 200: +8.3 / +26.7 / +5.7 dB; Feedback 128: +6.9 / +22.1 / +3.8 dB
(v1 at Feedback 128 / 50 %: +2.0 / +14.0 / +0.8 dB; at Feedback 200: +3.3 / +19.9 / +1.9 dB). Stability re-run: 6 configurations finite, peak <= 7.9; CPU unchanged (shimmer +12 4.1x, everything on 3.4x realtime in the interpreter).
The shimmer chain is now: (limited tail x amount x 0.76 + dry send x amount x 3) -> high-pass -> shifter(s) -> 2-pole low-pass -> backstop limiter -> reverb input.

### Reverb+ v3 (shimmer fade-in / swell)
**Slider 26** `sv_shfade`, "Shimmer fade-in", 0..10000 ms, default 0, wheel step 50 ms. Display: milliseconds below 1 s (`350 ms`), seconds at or above (`2.00 s`). Added in the empty sixth cell of the SHIMMER row (dimmed when Shimmer amount is 0), same edit protocol as the other cells.
**Phrase detection (no extra knobs):** a peak follower on the dry input (5 ms attack, same coefficient as the ducker; dedicated 20 ms release, not the duck-release slider) is compared to a fixed threshold of **−50 dBFS** (10^(−50/20) ≈ 0.003162). The input counts as silent once that envelope has stayed below the threshold for **350 ms**. When playing resumes after that gap, the swell phase resets to 0 and ramps to 1 over the fade time with a smoothstep S-curve `t²(3−2t)` (zero derivative at both ends). Continuous playing, and gaps shorter than 350 ms, do not retrigger; once the swell has reached 1 it stays there until the next real phrase. The first phrase after the plugin loads also fades in (the detector starts in the silent state).
**Where it is applied:** the swell gain multiplies only the signal going into the pitch shifter (limited tail feed + dry send). Shimmer already in the comb tail, and already in the shifter delay, keeps ringing and is never cut off. At fade-in = 0 the multiply is skipped, so the audio path is bit-identical to v2. Fade-in alone does not force the extended path; with shimmer at 0 the original / v2 path is unchanged. Hold still mutes input + shimmer feedback into the combs (the freeze is intact; a phrase that starts during Hold will swell but cannot enter the frozen tail until Hold is released). Ducking stays on the wet output and is independent.
**Tests (`python3 tests/test_reverbplus.py`):** fade 0 vs frozen v2 (`tests/baseline_reverbplus_v2/`): 6/6 bit-identical, including shimmer 50, +12&+7 with pre/mod/duck, shimmer 100, and a two-phrase input. Neutral extensions still bit-identical to `SunVox_Reverb.jsfx` (6/6 + first 2 s when extensions come on later). Two phrases (3 s / 600 ms gap / 3 s, fade 2 s, +12): early first phrase −35.7 dB vs fade 0 at the +12 band, first-phrase ramp ×8105, second onset −14.3 dB (retrigger), second-phrase ramp ×52.8. Continuous 6 s tone: +12 energy at 2.4 / 3.8 / 5.2 s within 0.0 dB (no retrigger). 100 ms gap: +2.2 dB just after the gap (no retrigger). Stability, fade 3 s + max shimmer + duck + hold toggle: finite, peak 5.03. Existing stab / shim suites still pass (shim numbers unchanged: Feedback 256 / 200 / 128 = +10.9 / +8.3 / +6.9 dB one octave up). CPU in the portable interpreter is essentially the same (neutral 2.1x, everything on 3.1x realtime).

## Flanger (`SunVox_Flanger.jsfx`, "SunVox Flanger (port)", from `psynths_flanger.cpp`, added 2026-12-11)
Sources: `tools/flanger_template.jsfx` + `tools/flanger_ui.eel` through `python3 tools/build_flanger.py` -> `SunVox/SunVox_Flanger.jsfx` (603 lines).
Refs: `sh ref/build_flanger.sh` (set CXX to another C++ compiler if there is no g++) -> `ref/svref_flanger_strict`, `ref/svref_flanger_fast`,
`ref/official/svofficial_flanger`. Tests: `python3 tests/run_tests_flanger.py` (-> `tests/results_Flanger.md/.csv`, `--quick`),
`python3 tests/ui_test_flanger.py` (29 panel checks), mock-up `python3 tests/render_gfx_flanger.py OUT.png [--state demo|sync|default]` -> `images/flanger_ui_mock.png`.
Effect with stereo in / out, MIDI passed through (a note-on also restarts the LFO, as in SunVox). Hidden sliders + an @gfx panel (640x400, resizable, HiDPI,
slider_automate, one undo point per gesture), same conventions as the other ports.

How the module works: one delay line per channel of srate/64 frames (689 at 44.1 kHz), linear interpolation (15-bit fraction); output = delayed x Wet + in x Dry;
the line is fed with in + delayed x Feedback. The delay position (8..1000, units of line/1024) follows the LFO through a slew ("Response": delay units per frame
in 19-bit fixed point; 0 freezes the delay). The LFO pointer, tick counter, phase and the unit conversions are exact integer maths copied from the source.

| slider | var | range (default) | SunVox controller |
|---|---|---|---|
| 1 | `sv_dry` | 0..256 (256) | Dry |
| 2 | `sv_wet` | 0..256 (128) | Wet |
| 3 | `sv_fb` | 0..256 (128) | Feedback |
| 4 | `sv_delay` | 8..1000 (200) | Delay |
| 5 | `sv_resp` | 0..256 (2) | Response |
| 6 | `sv_lfof` | 0..512 (8) | LFO freq |
| 7 | `sv_lfoa` | 0..256 (32) | LFO amp |
| 8 | `sv_lfow` | hsin / sin (hsin) | LFO waveform |
| 9 | `sv_lfop` | 0..256 (0) | Set LFO phase (applied whenever the slider changes, and on every MIDI note-on) |
| 10 | `sv_lfou` | Hz*0.05, ms, Hz, tick, line, line/2, line/3 (Hz*0.05) | LFO freq unit |
| 11 | `sv_bpm` | 0..400 (0 = host tempo) | extension, not in SunVox |
| 12 | `sv_tpl` | 1..31 (6) | extension, not in SunVox: ticks per line (SunVox default 6) |
| 13 | `sv_prec` | bit-exact / fast (bit-exact) | extension: bit-exact emulates every float32 operation; fast uses doubles (max diff to SunVox 1.2e-7) |

Deviations from SunVox: (1) the tick / line units need the song speed, which only exists inside SunVox: here BPM = host tempo (REAPER) or the Tempo slider, ticks per line = slider
(tick = 60 / (24 x BPM) s; with 125 / 6 identical to a fresh SunVox project). (2) "Set LFO phase" is converted with the LFO unit that is current when it is applied, so when changing unit
and phase together the unit is applied first. (3) The denormal dither SunVox adds in the feedback path (+-1.35e-20) is not emulated (inaudible; the test tones are not affected),
and the "module idles until the first non-silent input" rule is not reproduced (the LFO runs from the start). (4) The official library renders sample rates below 44.1 kHz at 44.1 kHz, so
at 22.05 / 32 kHz the JSFX (which runs at the real rate) is compared with the strict build of the unmodified source instead.

Tests (`tests/results_Flanger.md`): 89 / 89 cases bit-identical to the official sunvox.so (all 7 units, both waveforms, phase, response 0 / slewing, delay changes mid-run, feedback up to 256, note-on restarts,
BPM / ticks-per-line combinations, host tempo, mid-run unit changes, sample rates 44.1-192 kHz, block sizes) + 4 / 4 at 22.05 / 32 kHz against the strict build; strict build vs JSFX 88 / 89 on the
official cases (the one difference is a quirk of the reference driver at a note-on, the official library agrees with the JSFX). JSFX-only checks: block-size independence (1 / 17 / 64 / 509 / 1024), MIDI
pass-through, fast mode vs exact (max 1.2e-7). CPU (offline interpreter, one core): ~13x realtime for stereo 44.1 kHz in both precision modes (~7 % of a core interpreted; REAPER's JIT is several times faster).
Re-run: `sh ref/build_flanger.sh; python3 tools/build_flanger.py; python3 tests/run_tests_flanger.py; python3 tests/ui_test_flanger.py`.

## SunVox Chorus (`SunVox_Chorus.jsfx`, "SunVox Chorus (original)", added 2026-12-12) - ORIGINAL module, not a port
An analog-BBD-style ensemble chorus (late-80s Roland BBD choruses: Juno / JX-10 as the reference). Not a SunVox module: it is built on the
skeleton of the Flanger port (file / generator structure, hidden sliders + 640x400 panel, LFO rate units, tempo sync, Set LFO phase,
Response smoothing), with new DSP. No third-party code; published Juno chorus figures (rates and delay times) were used as ideas only.
Licence MIT, Copyright (c) 2026 Jason Donnelly (leastfraction); the footer also credits SunVox for the rate-unit scheme.
Naming: "SunVox Chorus (original)" / `SunVox_Chorus.jsfx` - "(port)" = faithful port, "(port-based)" = port + extensions (Reverb+),
"(original)" = new module in the same family, meant to become a SunVox library module ("chorus") for lovevox.
Sources: `tools/chorus_template.jsfx` (DSP + memory) + `tools/chorus_ui.eel` (panel) + `tools/chorus_footer.txt` through
`python3 tools/build_chorus.py [OUT]` -> `SunVox/SunVox_Chorus.jsfx`. Tests: `python3 tests/test_chorus.py` (25 checks -> `tests/results_Chorus.md`),
`python3 tests/ui_test_chorus.py` (27 panel checks), mock-up `python3 tests/render_gfx_chorus.py OUT.png [--state demo|juno1|i2|manual|default]`
-> `images/chorus_ui_mock.png`. `tests/eel/jsfx_run` gained `play 0|1 [beat0]` (play_state + a running `beat_position`) for the sync tests.

Signal path (per sample): mono sum (L+R)/2 -> 4-pole Butterworth low-pass (two RBJ biquads, Q 0.541 / 1.307, coefficients from the real srate,
cutoff clamped to 0.45 srate) -> compander compressor (optional) -> soft saturation -> delay line (power of two >= 65 ms) -> 2 or 3 taps,
4-point Catmull-Rom interpolation -> voice average -> hiss (optional) -> 4-pole low-pass -> compander expander -> 2-pole Butterworth high-pass x wet gain.
Out L = (gd x in L + wet) x out, R = (gd x in R - wet) x out, then a 20 ms bypass crossfade. No feedback (dropped; a chorus does not need it),
no bit-exact mode (dropped). Doubles throughout; the only state is the line, 5 biquads, the envelope, 2 LFO phases, 11 one-pole smoothers, a noise seed.

Voice delay (ms) = base + sweep x slow(phase + o_k) + vib x (1 + sin(2 pi (vphase + q_k))); slow() is 0..1: triangle, rounded triangle
(1.5t - 0.5t^3) or sine. Offsets: 2 voices o = 0 / 0.5, q = 0 / 0.25; 3 voices o = q = 0 / 1/3 / 2/3 (offsets glide when the voice count changes;
voice 3 fades in / out with the Response smoother). Depth: s = 4 x (depth/100)^2 scales sweep and vibrato (50 % = nominal, 10 % = 0.04);
the wet gain also fades in over 0-25 % depth (smoothstep), so low settings are barely there and depth 0 is the dry signal exactly.
Pitch cap: peak frequency deviation p = k x sweep x s x f_slow + 2 pi f_vib x vib x s (k = 2 triangle, 3 rounded, pi sine), then both depths
are multiplied by g = (1 + (p / 0.012)^4)^(-1/4): unchanged below ~10 cents, never above 0.012 (~21 cents). Sweep after scaling <= 25 ms.

Modes (voices, base ms, sweep ms p-p, slow Hz, vibrato Hz, vibrato ms peak; Depth still scales them):
| mode | voices | base | sweep | slow | vibrato | idea |
|---|---|---|---|---|---|---|
| Manual | 2 or 3 | Delay | Sweep | LFO freq + unit (tempo sync) | Vibrato rate / depth (100 % = 0.25 ms) | all knobs |
| I | 2 (180 deg) | 1.66 | 3.7 | 0.51 | - | Juno I |
| II | 2 (180 deg) | 1.66 | 3.7 | 0.86 | - | Juno II |
| I+II | 2 (180 / 90 deg) | 1.66 | 3.0 | 0.51 | 7.5 Hz, 0.06 ms | slow sweep + fast shimmer (not one fast vibrato) |
| Ensemble | 3 (120 deg) | 4.0 | 2.0 | 0.62 | 6.2 Hz, 0.07 ms | string-ensemble style |

Sliders (all hidden, edited in the panel):
| # | var | range (default) | meaning |
|---|---|---|---|
| 1 | `sv_mode` | Manual, I, II, I+II, Ensemble (I) | mode buttons on the panel |
| 2 | `sv_depth` | 0..100 % (50) | tapered depth (all modes) |
| 3 | `sv_mix` | 0..100 % (50) | dry gain min(1, 2(1-m)), wet gain min(1, 2m) x 0.8: 50 % = dry + wet (Juno) |
| 4 | `sv_out` | -24.0..+12.0 dB (0) | output level (tenths of dB) |
| 5 | `sv_delay` | 0.50..20.00 ms (1.66) | Manual: base delay (hundredths of ms) |
| 6 | `sv_sweep` | 0..10.00 ms (3.70) | Manual: sweep p-p at depth 50 % |
| 7 | `sv_voices` | 2 / 3 voices (2) | Manual |
| 8 | `sv_vibr` | 3.0..12.0 Hz (7.0) | Manual: vibrato rate |
| 9 | `sv_vibd` | 0..100 % (0) | Manual: vibrato depth (100 % = 0.25 ms peak) |
| 10 | `sv_wave` | triangle, rounded, sine (triangle) | slow LFO waveform (all modes) |
| 11 | `sv_lfof` | 0..512 (10 = 0.49 Hz) | Manual: slow LFO freq in the unit below |
| 12 | `sv_lfou` | Hz*0.05, ms, Hz, tick, line, line/2, line/3 (Hz*0.05) | Manual: unit (as the Flanger port) |
| 13 | `sv_lfop` | 0..256 (0) | Set LFO phase (on change and on every MIDI note-on, while not locked to the song) |
| 14 | `sv_bpm` | 0..400 (0 = host) | tempo for tick / line; 0 = host tempo and locked to the song position while playing; a set Tempo free-runs |
| 15 | `sv_tpl` | 1..31 (6) | ticks per line (a tick = 1/24 beat) |
| 16 | `sv_resp` | 0..256 (128) | Response: one-pole smoothing of base / sweep / vibrato / gains / voice offsets, 0.05 x 2^(r/25.6) Hz (0 = ~3 s, 128 = ~0.1 s) |
| 17 | `sv_lp` | 4.0..16.0 kHz (9.0) | BBD low-pass before and after the line (4-pole each) |
| 18 | `sv_hp` | 20..200 Hz (80) | wet high-pass (2-pole) |
| 19 | `sv_sat` | 0..100 % (25) | soft saturation into the line: (1-k) x + k sc(d x)/d, d = 1 + 3k, sc = x(27+x^2)/(27+9x^2) clipped at |x| 3 |
| 20 | `sv_hiss` | 0..100 % (0 = off) | faint noise into the wet path before the reconstruction filter, -90..-50 dB, LCG seeded 22222 |
| 21 | `sv_comp` | off / on (off) | compander: 10 ms envelope e of the filtered input; x sqrt(0.25 / max(e, 1e-4)) (<= 8) before the line, the inverse after it |
| 22 | `sv_byp` | off / on (off) | bypass, 20 ms crossfade (the chorus keeps running) |

Tests (`tests/results_Chorus.md`, 25 / 25): finite and no float32 subnormals in 15 extreme combinations (every mode x max settings / slowest response),
the last second of 11 s of silence after noise is exactly 0 (state flush below 1e-25 every block), mono compatibility L + R = gd x (L + R) in (max diff 5.6e-17, 15 cases incl. hiss
and compander), depth 0 = dry exactly, depth taper (mode II: 10 % 0.15 ms / 0.4 cents, 25 % 0.92 ms, 50 % 3.63 ms / 10.8 cents, 75 % 6.31 ms, 100 % 6.89 ms / 20.4 cents),
pitch cap worst 20.6 cents at the fastest / deepest Manual settings, mode I sweep 1.66-5.35 ms at 0.5 Hz, I+II has both components, tap trajectories identical
at 44.1 / 48 / 96 kHz (< 0.0001 ms) and wet response within 0.14 dB to 6 kHz, low-pass -28.7 dB at 12 kHz, tempo sync (host 120 / 100 BPM locked to the beat,
song start offset shifts the LFO, Tempo slider free-runs at its BPM), Set LFO phase, note-on reset + MIDI pass-through, bypass = input, bypass crossfade,
block sizes 1 / 64 / 1000 identical, mode + depth jump glides. Panel (27): sliders / defaults, mode buttons, drag / fine / wheel / double-click / enum / menus,
one undo point per gesture, greying, live readout from UX[], window sizes 400x250 .. 1600x600.
CPU (estimate, this box, one core, stereo): portable interpreter 17.6x realtime (default) / 14.8x (Ensemble + compander + hiss + saturation); the x86-64 JIT
build (`tests/eel/jsfx_run_jit`, output identical) 78x / 60x at 44.1 kHz and 30x at 96 kHz, i.e. roughly 1.3-1.7 % of a core at 44.1 / 48 kHz and ~3.3 % at 96 kHz.
Not measured in REAPER.

C-port mapping (SunVox library module "chorus" for lovevox), DSP section = @init memory + `ch_*` functions + @slider / @block / @sample; the panel (ui_*)
only reads sliders and UX[] and is not ported:
| JSFX | C module |
|---|---|
| sliders 1-22 (integers) | controllers 0-21 with the same ranges / defaults (ctl_val as int; ms / Hz / dB stored in hundredths / tenths as here) |
| `ch_apply()` (@slider, ui_commit) | PS_CMD_SET_LOCAL / GLOBAL_CONTROLLER + APPLY: clamp, filter coefficients, smoother coefficients, `ch_targets()` |
| `ch_targets()` per @block | once per render call (needs BPM / tpl from PS_CMD_SPEED_CHANGED, `tempo` -> data->bpm, `beat_position` -> song position in ticks / 24) |
| `ch_n`, BUF (power of two >= 65 ms), BQ (5 x 7), smoothers, phases | module data struct; allocate the line in PS_CMD_INIT from sampling_freq |
| MIDI note-on -> `ch_setphase()` | PS_CMD_NOTE_ON (module flag PSYNTH_FLAG_GET_NOTE_EVENTS, as the Flanger) |
| @sample body | PS_CMD_RENDER_REPLACE loop over frames; float32 is fine for the audio path (keep the LFO phases and the noise seed in double / uint32) |
| `ch_flush()` per block | flush biquad states and the envelope below 1e-15 (float) per render call |
| `sin`, `cos`, `exp`, `sqrt`, `pow` | standard libm (or SunVox's tables for sin; the slow LFO is a triangle by default) |
| noise LCG `rs = rs * 1664525 + 1013904223 mod 2^32` | uint32 arithmetic, same constants |
| bypass, Output | keep as controllers (SunVox modules usually rely on the mixer; both are cheap) |
Nothing in the DSP depends on JSFX-only features: no gmem, no FFT, no file I/O, no slider_automate, no block-size dependence (verified identical at 1 / 64 / 1000 frames).

Open choices for Jason: the mode values are mine (Juno figures as a starting point; Ensemble and I+II invented); the fixed modes ignore the rate knobs
(tempo sync only in Manual); the pitch cap (21 cents) and the depth taper; mix law (dry stays at full level up to 50 %); 2-voice I / II instead of the single-voice Juno line.

### SunVox Chorus v2: "Restart on note" toggle and restart crossfade (2026-12-12)
Jason approved all modes, the 21-cent cap, the depth curve, bypass and the compander; those are unchanged. v1 is kept as `tests/baseline_chorus_v1/SunVox_Chorus_v1.jsfx` (SHA-256 27D0EC05...).
- New slider 23 `sv_restart`, "Restart on note", off / on, default **off** (appended at the end, so sliders 1-22 keep their indices and old
  project states / presets keep their values; the new slider loads as off). Off: MIDI note-ons are ignored by the DSP and the LFO free-runs, so the
  plugin can sit on the same track as a MIDI-driven VSTi. On: every note-on restarts the slow LFO at Set LFO phase, as v1 did (and as the Flanger does).
  Default off because a chorus normally free-runs and Jason's use case is a shared track; users who want the Flanger behaviour switch it on.
  Panel: new cell at the end of the last row (row now 7 cells, section title "BBD COLOUR / BYPASS / MIDI"). MIDI pass-through unchanged.
  Note-ons still do not restart the LFO while it is locked to the song position (Manual, tick / line units, Tempo 0, playing), as in v1.
- Restart crossfade, 8 ms, linear in amplitude: on a restart the LFO set that was running keeps running and fades out while the restarted set fades in.
  The two (or more) tap sums are mixed BEFORE the reconstruction low-pass, expander and wet high-pass, so the wet chain is shared and continuous.
  8 ms is inside the 5-10 ms asked for: long enough that the largest delay jump (up to the sweep, a few ms) is spread over ~350 samples, short enough
  that the restart still sounds immediate. Linear (not equal-power) because the old and new taps read the same delay line and are correlated.
  Rapid retriggers: a retrigger during a crossfade turns what is heard at that moment (the current mix of up to 17 sets) into the fading-out part, and
  starts a new 8 ms fade to the newly restarted set. Up to 16 older sets are kept; only if more than 16 restarts fall inside 8 ms is the quietest dropped.
  Several note-ons on the same sample count as one restart. The panel shows the taps of the running (restarted) set.
- Moving "Set LFO phase" still sets the phase instantly (unchanged, not part of this fix).
Tests: `tests/test_chorus.py` 25 / 25 (the note-on check now sets the toggle on), `tests/ui_test_chorus.py` 29 / 29 (23 sliders, new cell),
`tests/test_chorus_restart.py` 10 / 10 (-> `tests/results_Chorus_restart.md`): toggle off = output with MIDI bit-identical to no MIDI and to v1 (10 / 10 renders,
all modes, 44.1 and 96 kHz); with the toggle off and on, 45 / 45 renders with default (off) identical to v1; toggle on restarts the phase; click measure
(high-frequency energy of the difference to the no-MIDI render, relative to the signal's own HF content, 5 modes x 2 depths x 44.1/48/96 kHz x 3 notes):
before worst 8.63 (median 2.80), after worst 0.89 (median 0.40), worst step in the difference 0.187 -> 0.057; from 60 ms after a restart v2 equals v1's
restarted output (1e-11); rapid retriggers (gaps 1-20 ms, chords, note-off) worst 0.84 (v1: 7.52); mono compatibility and block-size independence kept.
CPU (estimate, x86-64 JIT runner, one core): unchanged while no crossfade runs (~1.5 % of a core at 44.1 kHz); during an 8 ms crossfade a second set of taps is read.
C-port mapping additions: controller 22 = Restart on note (0/1, default 0); `ch_restart()` and the crossfade block in the render loop; the LFO set array
PH (17 x 3 doubles) in the module data; `ch_vsum(ph, pv)` = the voice tap sum for one LFO set (returns the sum, writes the tap delays). No new host features.
