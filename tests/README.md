# Tests
- `eel/`: offline EEL2 tools. `compile_check.c` and
  `prep.py` are the original compile checker. `jsfx_prep.py` + `jsfx_run.c` are new: they split a .jsfx into its
  sections and run it (srate, tempo, sliders, midirecv/midisend queue, spl0/1, and `curve t file.f32` for WaveShaper) on a spec, writing float32 stereo.
- `eel/gfx_run.c` (built by `eel/build.sh`): runs a JSFX's real @init/@slider/@block/@gfx with a scripted mouse and records gfx_* calls (see the header of the file). `ui_test.py`: 56 checks of the SpectraVoice panel; `render_gfx.py`: PIL renderer of the recorded draw list (mockup PNGs); `ref_sliders_before_ui.txt`: the 74 slider lines of the pre-UI build.
- `compile_check.sh`: compiles every section of all nine plugins in REAPER order. Output: `compile_check.txt`.
- `run_tests.py`: builds the inputs (noise, two-saw, 3 Hz FM; for the new modules a 20 Hz–20 kHz sweep at 0.9 and 2.0,
  ±1.5 noise, impulses, a 0.25 s noise burst + silence, float32-subnormal noise; MIDI drum sequences) and 479 cases (Generator 31, Filter 151, Distortion 65, Reverb 38, DrumSynth 24, SpectraVoice 48, FM 29, Pitch shifter 33, WaveShaper 60)
  (Generator 31, Filter 151, Distortion 65, Reverb 38, DrumSynth 24, SpectraVoice 48, FM 29, Pitch shifter 33).
  SpectraVoice cases can carry `harm` (harmonic, freq, vol, width, type: ctl 8 + 9..12 in SunVox, one slider each in
  the JSFX), `hchanges` (the same at t ≥ 0) and `correct` (hidden ctl 126). `--only=Distortion,Reverb` runs a subset and
  writes `results_<modules>.md/.csv`. `jsfx_run` prints `memtop=` (the plugin's `sv_memtop`) for the memory report. Each case is rendered with svref_strict,
  svref_fast, the official sunvox.so, and the JSFX in each precision mode. The comparison goes to `results.md` /
  `results.csv` (max abs error, RMS, number of differing frames) and the console log to `run.log`. Renders are deleted
  unless `--keep` is given.
- `dbg/sv_table.py`: numpy float32 model of SpectraVoice's table build (source order). It reads `sunvox_lib/sunvox_lib/lib_sunvox/psynth/psynths_spectravoice.cpp` from a checkout at the repository root. That checkout is not in this tree.
- `test_reverbplus.py`: Reverb+ checks in the offline EEL2 runner (needs `eel/jsfx_run` from `eel/build.sh`, not the SunVox C library). `identity` compares `SunVox/SunVox_ReverbPlus.jsfx` with `SunVox/SunVox_Reverb.jsfx` while every extension is neutral. `fade` also compares fade-in 0 with `baseline_reverbplus_v2/`.

FMX: `run_tests_fmx.py` (92 cases -> `results_FMX.md/.csv`, renders in `work_fmx/`), `ui_test_fmx.py` (55 @gfx checks),
`render_gfx_fmx.py` (offline mockup of the FMX panel). Inputs for the JSFX are fed one host block early (`in_*_js.f32`),
because the JSFX uses its input one block late.

Generator (drawn waveform / pitch bend / panel update): `run_tests.py --only=Generator` (52 cases, 21 of them with a drawn wave -> `results_Generator.md/.csv`),
`test_features_generator.py` (65 checks: bit-identity to `baseline_generator_v1/`, bend, @serialize, file loading), `ui_test_generator.py` (147 @gfx checks),
`render_gfx_generator.py` (offline mockup of the panel). `ref/official/svofficial.c` accepts a 32-point curve for the Generator.

Analog Generator (`psynths_generator2.cpp`): `run_tests_analoggen.py` (135 cases -> `results_AnalogGenerator.md/.csv`, renders in
`work_analoggen/`, `--only=<substring>`, `--keep`; references `ref/svref_gen2_strict`, `ref/svref_gen2_fast`, `ref/official/svofficial_gen2`;
tables go to the references as `curve` (32 values) and to the JSFX as `eval DRAWN[...]`), `test_features_analoggen.py` (73 checks: pitch
bend incl. bit-identity at centre in all precisions, @serialize, file loading, re-init; renders in `work_analoggen_feat/`),
`ui_test_analoggen.py` (122 @gfx checks), `render_gfx_analoggen.py` (offline mockup of the panel), `compile_check_AnalogGenerator.txt`.

Flanger (`psynths_flanger.cpp`): `run_tests_flanger.py` (93 cases -> `results_Flanger.md/.csv`, `--quick`; references `ref/svref_flanger_strict`,
`ref/official/svofficial_flanger`, built by `ref/build_flanger.sh`), `ui_test_flanger.py` (29 @gfx checks), `render_gfx_flanger.py`
(offline render of the panel; `--state demo|sync|default`). Build the references from the repository root checkout of sunvox_lib
(`sh ref/build_flanger.sh`; it uses `${CXX:-g++}`, so `CXX=clang++` or a clang from zig works where g++ is missing), build the EEL2 runner
(`sh tests/eel/build.sh`), then run `python3 tests/run_tests_flanger.py` and `python3 tests/ui_test_flanger.py`. The plugin itself is
rebuilt with `python3 tools/build_flanger.py` from `tools/flanger_template.jsfx` and `tools/flanger_ui.eel`.

Chorus (original module, `SunVox/SunVox_Chorus.jsfx`): `test_chorus.py` (25 behaviour checks -> `results_Chorus.md`), `ui_test_chorus.py`
(29 panel checks), `test_chorus_restart.py` (10 checks of the "Restart on note" toggle and the restart crossfade, compared with the
previous build in `baseline_chorus_v1/` -> `results_Chorus_restart.md`), `render_gfx_chorus.py` (offline render of the panel;
`--state demo|juno1|i2|manual|default`). They need `tests/eel/jsfx_run` and `tests/eel/gfx_run` from `tests/eel/build.sh`, not the SunVox C
library. The tempo-sync checks use the runner's `play 0|1 [beat0]` spec line (transport state and song position). The plugin is rebuilt
with `python3 tools/build_chorus.py [OUT]` from `tools/chorus_template.jsfx`, `tools/chorus_ui.eel` and `tools/chorus_footer.txt`
(default output `SunVox/SunVox_Chorus.jsfx`).
