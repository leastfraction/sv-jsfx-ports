# sv-jsfx-ports

Unofficial [REAPER](https://www.reaper.fm/) JSFX (EEL2) ports of modules from the [SunVox](https://warmplace.ru/soft/sunvox/) developer library, plus a few extensions that are not in SunVox.

**Version 0.1.0-beta.3.** This is a beta. Expect rough edges. See [Beta status and known limits](#beta-status-and-known-limits).

This project is not affiliated with, endorsed by, or maintained by WarmPlace. SunVox is a trademark of its owner. The ports are derived from the SunVox library source, which is MIT, Copyright (c) 2007-2025 Alexander Zolotov, WarmPlace.ru. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES).

Upcoming (as of 12-Dec-2026): port of the Delay module, with graph-based interface and new features; more features for existing modules; possibly a new version of the delay, featuring Hadamard math; Amplifier module (actually destined to become a Stereo Expander module).

## Install

Copy the [`SunVox`](SunVox) folder into REAPER's Effects directory. The plugins, `sunvox_lib/` and `FMXWaves/` have to stay together: every plugin imports `sunvox_lib/*.jsfx-inc` by a path relative to itself.

| Platform | Effects folder |
|---|---|
| Windows | `%APPDATA%\REAPER\Effects\SunVox` |
| macOS | `~/Library/Application Support/REAPER/Effects/SunVox` |
| Linux | `~/.config/REAPER/Effects/SunVox` |

Restart REAPER, or reopen the FX browser so it rescans the Effects folder. The plugins are listed under the names in the table below (the JSFX `desc:` line).

**REAPER 6.74 or newer** is required for the plugins with more than 64 sliders: FMX (146), FMX 5-op classic (123) and SpectraVoice (74). **REAPER 6.79 or newer** is recommended. That release fixed saving the state of plugins with more than 64 sliders. The drawn panels also call `slider_automate`, including its touch-end argument; the development notes treat that as part of the same 6.74 baseline.

FMX, Generator and Analog Generator can load a waveform file. The file slider looks in REAPER's **Data** folder, `Data/FMXWaves`, not in the Effects folder. Copy the example files from [`SunVox/FMXWaves`](SunVox/FMXWaves) there if you want them. A wave that has been loaded is then stored with the project.

The 5-operator FMX is not inside `SunVox/`. Copy [`variants/SunVox_FMX_5op.jsfx`](variants/SunVox_FMX_5op.jsfx) into the same Effects folder, next to `sunvox_lib/`, when you want it beside the 6-operator FMX. See [variants/README.md](variants/README.md).

## The ports

Slider numbers follow SunVox's controller index: slider n is controller n−1, unless the page for that plugin says otherwise. On the modules that have a drawn panel, most sliders are hidden in REAPER's stock slider list (a `-` prefix on the name) and edited in the panel. They are still real sliders: saved with the project and automatable.

Parameters and controls: [docs/plugins](docs/plugins/README.md).

| Plugin | In the FX browser | SunVox source | What it is |
|---|---|---|---|
| [Analog Generator](docs/plugins/Analog-Generator.md) | SunVox Analog Generator (port) | Analog generator, `psynths_generator2.cpp` (internal name generator2) | Polyphonic subtractive instrument. Two oscillators (17 waveforms, nine combine modes), noise, amplitude envelope, state-variable filter with its own envelope, 15 option switches from SunVox's module menu, a shared 32-step drawn wave / harmonics table, and MIDI pitch bend. |
| [Chorus](docs/plugins/Chorus.md) | SunVox Chorus (original) | original module, built on the Flanger port's skeleton; not in SunVox | Analog-BBD-style ensemble chorus in the spirit of late-80s Roland choruses: 2 or 3 modulated delay voices (slow triangle sweep plus an optional fast vibrato), modes I, II, I+II, Ensemble and Manual, tapered depth with a pitch cap, BBD-style filters, gentle saturation, optional hiss and compander. Mono-compatible stereo (dry + wet / dry − wet). "Restart on note" is off by default. |
| [Distortion](docs/plugins/Distortion.md) | SunVox Distortion (port) | `psynths_distortion.cpp` | Bit depth, sample-and-hold, eleven shaper types, then volume and noise. |
| [DrumSynth](docs/plugins/DrumSynth.md) | SunVox DrumSynth (port) | `psynths_drumsynth.cpp` | MIDI drum instrument. Note class picks bass drum, hi-hat or snare; the octave picks the preset. Runs at 44100 Hz and resamples otherwise. Note-off is ignored. |
| [FFT](docs/plugins/FFT.md) | SunVox FFT (port) | `psynths_fft.cpp` | FFT frequency transform: frame, forward FFT, a fixed chain of spectrum stages, inverse FFT, optional Hann overlap-add. Spectrum display. One deliberate default difference: SunVox starts in mono, this port starts in stereo. |
| [Flanger](docs/plugins/Flanger.md) | SunVox Flanger (port) | `psynths_flanger.cpp` | One modulated delay line per channel with feedback. LFO with two waveforms and seven rate units, including tick and line units that follow the tempo. A MIDI note-on restarts the LFO. Tempo, ticks per line and precision are extensions. |
| [Filter](docs/plugins/Filter.md) | SunVox Filter (port) | `psynths_filter.cpp` | Chamberlin state-variable filter (LP, HP, BP, notch), up to 48 dB, with an LFO. A MIDI note-on resets the LFO phase. |
| [FM](docs/plugins/FM.md) | SunVox FM (port) | `psynths_fm.cpp` | Two-operator FM instrument. Modulator and carrier each have an ADSR. Runs at 44100 Hz and resamples otherwise. |
| [FMX](docs/plugins/FMX.md) | SunVox FMX (port) | FMX, `psynths_fm2.cpp` (internal name fm2), plus `psynths_adsr.cpp` | Six-operator FM. SunVox's FMX has five operators; this build adds a sixth and a 32-entry DX-style algorithm picker, and De-click is on by default. Custom waveform, audio input to an operator, MIDI pitch bend. |
| [Generator](docs/plugins/Generator.md) | SunVox Generator (port) | `psynths_generator.cpp` | The original SunVox generator: nine waveforms, attack/release, duty cycle, FM from the left input, a 32-step drawn wave, MIDI pitch bend. |
| [Pitch Shifter](docs/plugins/Pitch-Shifter.md) | SunVox Pitch Shifter (port) | `psynths_pitch_shifter.cpp` | Two-grain delay pitch shifter. A MIDI note-on sets the pitch relative to C5. |
| [Reverb](docs/plugins/Reverb.md) | SunVox Reverb (port) | `psynths_reverb.cpp` and `psynths_dc_blocker.cpp` | Faithful Freeverb-style reverb: eight combs and four all-passes per channel, freeze, room size, random seed. |
| [Reverb+](docs/plugins/Reverb-Plus.md) | SunVox Reverb+ (port-based) | the same Reverb sources, then extensions that are not in SunVox | Pre-delay, modulated tank, Strymon-style shimmer with fade-in, low and high damping, hold, ducking. Neutral extensions take the original Reverb path. |
| [SpectraVoice](docs/plugins/SpectraVoice.md) | SunVox SpectraVoice (port) | `psynths_spectravoice.cpp` | Up to 16 spectral harmonics, inverse-FFT wavetable, up to 32 voices. Each harmonic is its own sliders, instead of SunVox's one-harmonic editor. |
| [Vocal Filter](docs/plugins/Vocal-Filter.md) | SunVox Vocal Filter (port) | `psynths_vocal_filter.cpp` | Up to five formant band-passes. Four voice types, five vowel slots, a vowel position that interpolates between them. |
| [WaveShaper](docs/plugins/WaveShaper.md) | SunVox WaveShaper (port) | `psynths_waveshaper.cpp` and `psynths_dc_blocker.cpp` | 256-point transfer curve, drawn in the panel and stored with `@serialize`, then mix and an optional DC blocker. |

### Original modules

[Chorus](docs/plugins/Chorus.md) is an original module, not a port: SunVox has no chorus. It reuses the Flanger port's structure (LFO rate units, tempo sync, Set LFO phase, Response, panel) with new DSP, and is meant to be ported to C later as a SunVox library module for lovevox. Its browser name ends in "(original)".

### Reverb and Reverb+

[Reverb](docs/plugins/Reverb.md) is the faithful port. [Reverb+](docs/plugins/Reverb-Plus.md) is that port plus extensions. Both are installed together. With pre-delay, modulation depth, shimmer, shimmer fade-in, low damp, high damp, hold and ducking all at their neutral values, Reverb+ runs the original float32 path and is written to match `SunVox_Reverb.jsfx`. While any extension is active, the core runs in double precision and the Precision slider only selects the DC-blocker order.

SunVox's own Freeze control is still there (the input keeps feeding the tail). Hold is the extra control: input and shimmer muted, feedback at 1, damping bypassed.

### FMX 6-op and FMX 5-op classic

[FMX](docs/plugins/FMX.md) in `SunVox/` is the 6-operator upgrade. SunVox operators 1..5 are operators 2..6 here; operator 1 is the extra one and is off (routed nowhere) in the default patch, which is SunVox's default sound: operator 5 into operator 6 into the output. A picker on the panel sets one of 32 classic 6-operator routings. De-click (default on) crossfades a restarted or stolen voice over 4 ms and reuses a voice when the same note is struck again. Off is SunVox's cut.

[FMX 5-op classic](docs/plugins/FMX-5op.md) is the earlier port, five operators, matching the SunVox module. It lives in [`variants/`](variants/README.md). Its browser name is "SunVox FMX 5-op classic (port)".

## Panel renders

These are offline renders of each plugin's own `@gfx` code, drawn with Liberation Sans. They are not REAPER screenshots. More states (hover, HiDPI, editors) are in [`images/`](images/README.md).

### FMX, 6 operators

![FMX 6-op panel render, DX algorithm 5, De-click on](images/fmx6_ui_mock.png)

Panel render of the 6-operator FMX. DX algorithm 5, De-click on, three voices.

### Reverb+

![Reverb+ panel render with shimmer, modulation and a level history](images/reverbplus_ui_mock.png)

Panel render of Reverb+. Pre-delay, modulation, in-loop damping and shimmer (octave plus fifth, 2 second fade-in) are up; the meters are the wet-level history and a tail estimate.

### Analog Generator

![Analog Generator panel render, saw and a detuned second oscillator](images/analoggen_ui_mock.png)

Panel render of Analog Generator. Saw plus a second oscillator at +7 semitones, low-pass with a filter envelope, three of the option switches on.

### SpectraVoice

![SpectraVoice panel render, harmonic table](images/spectravoice_ui_mock.png)

Panel render of SpectraVoice. Sixteen harmonic rows; rows with volume 0 are unused. HQspline, 8192-sample wavetable.

### Vocal Filter

![Vocal Filter panel render, tenor, vowel between u and o](images/vocalfilter_ui_mock.png)

Panel render of the Vocal Filter. Tenor, five formants, vowel position between u and o. The curve is the formant response; the chart is F1/F2.

### FFT

![FFT panel render, spectrum display and controls](images/fft_ui_mock.png)

Panel render of the FFT module. The spectrum in this particular render is a demo draw from the offline renderer, not a captured REAPER analysis. The red and blue lines are the HP and LP cutoffs.

### Generator

![Generator panel render, drawn waveform](images/generator_ui_mock.png)

Panel render of Generator on the drawn waveform, with the envelope picture and the control grid. The wave editor opens from the picture or from Edit.

### Flanger

![Flanger panel render, LFO sweep display and controls](images/flanger_ui_mock.png)

Panel render of the Flanger (offline render of its `@gfx` code, not a REAPER screenshot). The display is the delay over one LFO cycle, with the live LFO position and the current delay marked.

### Chorus

![Chorus panel render, Ensemble mode, three voices](images/chorus_ui_mock.png)

Panel render of the Chorus (offline render of its `@gfx` code, not a REAPER screenshot). Ensemble mode: each voice's delay over one slow-LFO cycle, the live taps, and the taps moving along the delay line.

## Beta status and known limits

This is **0.1.0-beta.3**. The DSP was compared offline with the SunVox library (below). Some behaviour was also chased from REAPER use — the Reverb+ shimmer level, and clicks when FMX retriggers chords — and then measured in the offline harness. There is no full in-DAW regression suite. The panel images above are not pictures of REAPER.

Limits that are real in this beta, taken from the plugin headers and [docs/NOTES.md](docs/NOTES.md):

- **Pitch.** On the instruments, MIDI note 60 is SunVox's C5, 523 Hz, an octave above concert pitch. Where the module has Relative note, set it to −12 for standard pitch. Generator, FMX and Analog Generator do.
- **Not SunVox's whole engine.** Per-note local controllers and pattern effect commands are not mapped. DrumSynth ignores note-off. Pitch bend on Generator, FMX and Analog Generator is an addition; SunVox's modules do not have it. At bend centre that code does not run.
- **FMX input** arrives one host block late. REAPER does not hand a JSFX its input until after the block. No plugin-delay compensation is reported for that delay. The left channel is the one that is used.
- **FMX De-click** changes retriggers and voice steals relative to SunVox. The bit-exact comparisons were run with De-click off. Fast precision can diverge to full scale on patches with operator feedback, because that feedback is chaotic. Leave Precision on the default for those patches.
- **FMX noise** is seeded from zero at init, so it repeats. SunVox seeds it from the clock.
- **FFT** defaults to fast precision (doubles and REAPER's `fft()`), because the two bit-exact modes emulate the float32 FFT and are much heavier. Random seed 0 follows SunVox and takes the seed from the clock. The module hears its input one internal block (128 host frames) late; Report latency tells REAPER the total delay.
- **SpectraVoice** rebuilds its wavetable on the audio thread. At high resolutions that is a dropout. Do not automate harmonic sliders during playback. SunVox rebuilds on a worker thread, so a change while notes sound does not match sample for sample either way.
- **Generator sine-family waveforms** (sin, hsin, asin, psin) and **Distortion type 7** use `(float)sin()`. They are within about 2.4e-7 of SunVox, not bit-identical. Distortion types 9 and 10 match the strict C build; the official x86_64 binary uses approximate reciprocals there, so those two types sit within about 2.4e-7 of that binary and the exact bits depend on the CPU. Distortion noise is seeded from 0, not the clock.
- **Sample rates below 44.1 kHz.** The module source resamples. The official `sunvox.so` used for comparison renders those rates as 44.1 kHz, so those cases are not compared with the binary.
- **Silence auto-stop** inside several SunVox effects is not reproduced, because the JSFX treats its input as always present. WaveShaper will keep emitting a DC offset if the curve maps silence to one. Vocal Filter does go silent after four seconds of silent input, as the module does; the cut can be up to one SunVox engine buffer earlier or later.
- **REAPER's 32-bit x87 build** is not a target. The ports avoid shifts, which differ between REAPER's x64 JIT and the portable EEL2 target the tests use.
- **CPU numbers** in the notes and result files are from the portable EEL2 interpreter, which is slower than REAPER's JIT. They are not measurements inside REAPER.

## How accuracy is checked

Each port can run in three precision modes:

| Mode | What it does |
|---|---|
| Source order (bit-exact) | Every float32 operation of the C source, in source order. The target is a strict IEEE build of the unmodified module. |
| Official build (bit-exact) | The same float32 arithmetic, in the operation order of the official x86_64 SunVox library (`-ffast-math`), read from that binary. This is the default, except on FFT. |
| Fast | Plain doubles, and REAPER's native `fft()` for the FFT module. This is the FFT default. |

Generator has two modes only: bit-exact and fast. It has no separate official-order mode. The Generator row below is the bit-exact mode.

The comparison is offline. [`ref/`](ref/README.md) builds the unmodified module sources two ways (strict, and `-O3 -ffast-math`) and also drives the prebuilt `sunvox.so` through its C API. [`tests/`](tests/README.md) renders the same spec through those references and through the JSFX in each precision mode, and writes max absolute error, RMS and the number of differing frames. "Bit-identical" means every output frame matches as float32.

The SunVox C sources and `sunvox.so` are not in this repository. The notes record the library revision as commit `5794fbd` of [maks/sunvox_lib](https://github.com/maks/sunvox_lib) (library 2.1.4). `ref/glibc/` is the glibc 2.41 `sinf` excerpt the EEL2 sine port was checked against. It stays under the LGPL. See [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES).

Headline results from the files in `tests/`. A parenthetical count is how many cases could be compared with `sunvox.so` (clock-seeded noise, host rates below 44.1 kHz, and a few API limits are left out).

| Module | Cases | Bit-exact vs strict C build | Bit-exact vs official `sunvox.so` | Result file |
|---|---|---|---|---|
| Generator | 52 | 42 / 52 (the other 10 are the sine family, max abs error 2.4e-7) | 39 / 49 | [results_Generator.md](tests/results_Generator.md) |
| Filter | 151 | 151 / 151 in source-order mode. The default official-order mode is 151 / 151 vs the fast-math build and 150 / 151 vs `sunvox.so` | 150 / 151 | [results.md](tests/results.md) |
| Distortion | 65 | 61 / 65 (type 7, the sine shaper, is the miss) | 47 / 65 | [results.md](tests/results.md) |
| Reverb | 38 | 38 / 38 | 38 / 38 | [results.md](tests/results.md) |
| DrumSynth | 24 | 24 / 24 | 23 / 24 | [results.md](tests/results.md) |
| SpectraVoice | 48 | 48 / 48 | 46 / 48 | [results.md](tests/results.md) |
| FM | 29 | 29 / 29 | 28 / 29 | [results.md](tests/results.md) |
| Pitch shifter | 33 | 33 / 33 | 30 / 33 | [results.md](tests/results.md) |
| WaveShaper | 60 | 60 / 60 | 59 / 60 | [results_WaveShaper.md](tests/results_WaveShaper.md) |
| FMX (6-op, De-click off) | 107 | 107 / 107 | 103 / 103 | [results_FMX.md](tests/results_FMX.md) |
| Vocal Filter | 131 | 130 / 131 | 127 / 128 | [results_VocalFilter.md](tests/results_VocalFilter.md) |
| FFT | 130 | 130 / 130 in source-order mode | 93 / 116 in official mode. Fast mode, the default, is not bit-exact (worst abs error about 1.8e-4) | [results_FFT.md](tests/results_FFT.md) |
| Analog Generator | 135 | 135 / 135 | 119 / 119 | [results_AnalogGenerator.md](tests/results_AnalogGenerator.md) |
| Chorus (original) | 25 + 10 | no SunVox module to compare with | not applicable. Behaviour checks: stability, mono compatibility, depth and pitch limits, sample-rate independence, tempo sync, restart toggle and crossfade | [results_Chorus.md](tests/results_Chorus.md), [results_Chorus_restart.md](tests/results_Chorus_restart.md) |
| Flanger | 93 | 88 / 89 of the cases compared with the official library (the miss is a quirk of the reference driver; the official library agrees) | 89 / 89. The other 4 cases are at 22.05 / 32 kHz and match the strict build (4 / 4) | [results_Flanger.md](tests/results_Flanger.md) |

`tests/results.md` still has an earlier Generator row of 31 cases, from before the drawn-wave cases. The 52-case file is the later one.

Reverb+ is not in that table. `python3 tests/test_reverbplus.py identity` compares it with `SunVox_Reverb.jsfx` in the offline EEL2 runner, with every extension left neutral. That script does not need the SunVox C library or `sunvox.so`. It does need `tests/eel/jsfx_run`, which `tests/eel/build.sh` builds from WDL. Run here, all six neutral cases were bit-identical (max difference 0), and the first two seconds stayed identical when the extensions were turned on at 2 seconds and off at 3. The same script's `fade` mode checks that fade-in 0 matches `tests/baseline_reverbplus_v2/` (also bit-identical on the six cases in that mode). Shimmer level, stability and CPU are the other modes (`shim`, `stab`, `cpu`); those passed as well. `tests/dbg/sv_table.py` is the one that needs a SunVox library checkout.

Why a case fails to match, when it does, is written up in [docs/NOTES.md](docs/NOTES.md) (sinf versus libmvec, `-ffast-math` reassociation, clock-seeded noise, the SpectraVoice worker thread, the official library's 44.1 kHz floor).

## Repository layout

```
SunVox/                 copy this folder into REAPER's Effects directory
  SunVox_*.jsfx         the sixteen plugins
  sunvox_lib/           shared includes (must stay next to the plugins)
  FMXWaves/             example single-cycle waves
variants/               FMX 5-op classic
tools/                  generators: templates, UI .eel, Python build scripts
tests/                  offline EEL2 harness, baselines, result tables
ref/                    C reference builds against the SunVox library
  glibc/                LGPL excerpt of glibc sinf (original headers kept)
docs/                   per-plugin notes, roadmap, development notes
images/                 panel renders
```

`tools/` rebuilds several plugins into `SunVox/` from a template plus a UI file (Analog Generator, FFT, FMX, Generator, SpectraVoice, Vocal Filter, DrumSynth). Those scripts that read C tables expect a sunvox_lib checkout at the repository root, the same place `ref/build.sh` expects it. That directory is gitignored. It is not `SunVox/sunvox_lib/`.

Logs, the compiled `jsfx_run` binary, and scratch debug scripts are not included. Build them with `tests/eel/build.sh` if you want to re-run the suite. The script clones [WDL](https://github.com/justinfrankel/WDL) into `$WDL` (default `~/.cache/wdl`).

## Roadmap

The long-term plan, and a short list of JSFX ideas under discussion, is in [docs/ROADMAP.md](docs/ROADMAP.md). They are plans, not promises. In short: port the extended designs back to C as new modules for a custom build of the SunVox developer library, library otherwise unchanged. First candidate is Reverb+. Next is a faithful Flanger port in JSFX that would grow into a multi-voice Chorus and then be ported back to C. The official SunVox app and players will not load files that use those custom modules; they are meant for the library API, for example LÖVE projects via love_sunvox bindings.

Developed with Grok Bot and Cursor/Grok Build agents.

## License

[MIT](LICENSE), Copyright (c) 2026 Jason Donnelly (leastfraction).

The SunVox MIT notice stays in every plugin file. `ref/glibc/` remains under the GNU Lesser General Public License, version 2.1 or later, with its original headers. Both notices are in [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES). The full LGPL-2.1 text is [docs/licenses/LGPL-2.1.txt](docs/licenses/LGPL-2.1.txt).

Development history, controller tables and the per-module write-ups are in [docs/NOTES.md](docs/NOTES.md). The changelog is [CHANGELOG.md](CHANGELOG.md).
