# Reference renderers

The SunVox module sources are not in this repository. The `build*.sh` scripts expect a checkout of [sunvox_lib](https://github.com/maks/sunvox_lib) at `../sunvox_lib` relative to this directory (repository root `sunvox_lib/sunvox_lib/lib_sunvox/...`). The development notes record commit `5794fbd` (library 2.1.4) as the revision these ports were written against. That checkout is separate from `SunVox/sunvox_lib/`, which is only the JSFX include folder copied into REAPER.

`glibc/` is an excerpt of GNU C Library 2.41 `sinf` sources, kept with the original headers under the LGPL-2.1-or-later. It is the reference for the EEL2 `svs_sinf()` port. See `THIRD_PARTY_NOTICES`. It is not a buildable copy of glibc.

The prebuilt `sunvox.so` used by `official/svofficial*.c` is the one shipped inside that sunvox_lib checkout (`sunvox_lib/linux/lib_x86_64/sunvox.so`), not a file in this repository.


- `svref.cpp` + `build.sh`: link the **unmodified** `psynths_generator.cpp`, `psynths_filter.cpp`, `psynths_distortion.cpp`,
  `psynths_reverb.cpp`, `psynths_dc_blocker.cpp`, `psynths_drumsynth.cpp`, `psynths_spectravoice.cpp`, `psynths_fm.cpp`,
  `psynths_pitch_shifter.cpp`, `psynths_waveshaper.cpp`, `psynth_dsp.cpp`, `lib_dsp/dsp_functions.cpp` (fft) and `lib_dsp/dsp_tables.cpp`
  (plus the resampler functions extracted verbatim from `psynth_net.cpp` into `gen/svref_resampler.cpp` by build.sh)
  against small stubs: strings, controller registration, chunks, smem_* allocation, pseudo_random and the noise table copied
  from lib_sundog, `stime_ns()` fixed at 0 (Distortion noise seed),
  `g_linear_freq_tab` from `psynth_freq_table.h`, real chunk storage (SpectraVoice harmonics), and sthread/smutex stubs
  that run SpectraVoice's table-rebuild thread synchronously when it is created. Initial (t < 0) SpectraVoice controllers
  are re-sent as events after SETUP_FINISHED, as the API does; controller indexes beyond the registered ones (126) are
  passed as raw events. FTZ/DAZ on. Two builds: `svref_strict` (IEEE) and `svref_fast`
  (`-O3 -ffast-math`, SunVox release flags). Renders split at event offsets, as psynth_net does.
- `official/svofficial.c`: plays the same spec through the **prebuilt** `sunvox_lib/linux/lib_x86_64/sunvox.so` via its C API
  (dlopen). See NOTES.md for how it works and its limits.

Spec format (one per line; times in frames; t < 0 = initial value):
`module generator|filter|distortion|reverb|drumsynth|spectravoice|fm|pitch_shifter|waveshaper`, `srate N`, `frames N`, `block N`, `input file.f32` (stereo float32), `output file.f32`,
`speed bpm tpl`, `ctl t index value [raw_ctl_val]`, `on t id pitch vel(0..256)`, `off t id`, `alloff t`,
`curve t file.f32` (256 float32 values 0..1 for WaveShaper; t < 0 after SETUP_FINISHED), `preroll N` and `settle MS` (svofficial only: N silent frames first; wait MS after every callback that sent controller
events, for SpectraVoice's table thread).
- `glibc/`: glibc 2.41 `sinf` sources (s_sinf.c, s_sincosf.h, s_sincosf_data.c, sincosf_poly.h, math_config.h), the
  reference for the EEL2 `svs_sinf()` port.
- FMX (fm2) has its own references so the files above stay untouched: `svref_fmx.cpp` (= svref.cpp + the fm2 handler,
  256 controllers, psynth_net's handler-before-store order for controller events, `max_buf_size = (int)(srate*0.02F)`,
  chunk stubs for the custom wave, `--dump-basewaves`) + `build_fmx.sh` (extracts `psynth_get_base_wavetable()` verbatim
  from psynth_net.cpp into `gen/svref_basewave.cpp`; builds `svref_fmx_strict`, `svref_fmx_fast` with the unmodified
  `psynths_fm2.cpp` + `psynths_adsr.cpp`, and `official/svofficial_fmx` = svofficial.c with `module fm2` -> "FMX").
  `svofficial_fmx` runs with cwd = ref/official, so give it absolute output paths (tests/run_tests_fmx.py does).
- Analog Generator (generator2) has its own references too: `svref_gen2.cpp` (= svref.cpp + the generator2 handler, its options chunk,
  and a `curve t file.f32` that fills the 32-value drawn wave / harmonics table) + `build_gen2.sh` (builds `svref_gen2_strict`,
  `svref_gen2_fast` with the unmodified `psynths_generator2.cpp`, and `official/svofficial_gen2` = the sunvox.so driver for "Analog generator",
  which sets the options as controllers 113..127 (raw controller events, as SunVox stores them) and the table through `sv_module_curve`, 32 values). Noise / random phase are seeded
  as at time 0 in the strict / fast builds; the official library seeds them from the clock (those cases are compared with the builds only).
- Flanger has its own references too: `svref_flanger.cpp` (= svref.cpp + the flanger handler) + `build_flanger.sh` (builds `svref_flanger_strict`,
  `svref_flanger_fast` with the unmodified `psynths_flanger.cpp`, and `official/svofficial_flanger`, the sunvox.so driver for "Flanger", which also accepts
  `speed bpm tpl` / `speed t bpm tpl` to set the song tempo and ticks per line, so the tick and line LFO units can be compared).
