# SunVox port: numerical comparison

All renders: 1 s (44100 frames), host block 256, stereo float32; 44.1 kHz unless the case name says otherwise. References: the unmodified SunVox module source compiled by ref/build.sh (strict IEEE and -O3 -ffast-math) and the official prebuilt sunvox.so driven through its C API (ref/official).
"ndiff" = number of frames where L or R differ at all (float32 compare). Errors are absolute (full scale = 1.0). "RT" = realtime factor of the JSFX in the offline EEL2 runner (portable bytecode interpreter, exact / fast mode).

## Summary

| module | cases | JSFX exact == ref strict | JSFX exact == ref fast-math | JSFX "official" render == official sunvox.so (compared) | max abs err vs strict (exact mode) | max abs err fast mode | RT exact (min / median) | RT fast (median) |
|---|---|---|---|---|---|---|---|---|
| SpectraVoice | 48 | 48 | 1 | 46 (48) | 0 | 9.16e-05 | 1.7x / 6.5x | 8.9x |

"official" render = the JSFX precision mode meant to match the official binary: Filter "-ffast-math order" (API-mode renders, see NOTES.md); Distortion / Reverb / DrumSynth / SpectraVoice / FM / PitchShifter "official x86_64 build" (sv_prec 2, direct renders; the official SpectraVoice runs get a 1024-frame pre-roll and a 300 ms wait after controller events, because SunVox builds the wavetable in a worker thread); Generator: bit-exact mode. Times are from the offline runner (EEL2 portable bytecode interpreter, not the REAPER JIT).

## SpectraVoice

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| spv_default_melody | 1.032 | 0 / 0 / 0 **bit-identical** | 8.03e-05 / 33890 | 5.14e-05 / 2.91e-06 | 8.03e-05 / 33890 | 5.72e-05 / 24935 | 28995 / 24935 | 0 / 0 / 0 | 6.6x / 7.6x |  |
| spv_mode_HQ_h3 | 0.858 | 0 / 0 / 0 **bit-identical** | 4.69e-05 / 26709 | 2.52e-05 / 2.05e-06 | 4.69e-05 / 26709 | 3.79e-05 / 17805 | 19944 / 17805 | 0 / 0 / 0 | 9.7x / 16.3x |  |
| spv_mode_HQmono_h3 | 0.809 | 0 / 0 / 0 **bit-identical** | 4.69e-05 / 17491 | 2.52e-05 / 2.02e-06 | 4.69e-05 / 17491 | 3.79e-05 / 10257 | 12001 / 10257 | 0 / 0 / 0 | 19.2x / 34.4x |  |
| spv_mode_LQ_h3 | 0.921 | 0 / 0 / 0 **bit-identical** | 4.66e-05 / 26794 | 2.52e-05 / 2.04e-06 | 4.66e-05 / 26794 | 4.01e-05 / 17793 | 20074 / 17793 | 0 / 0 / 0 | 11.4x / 22.4x |  |
| spv_mode_LQmono_h3 | 0.828 | 0 / 0 / 0 **bit-identical** | 4.33e-05 / 17651 | 2.52e-05 / 1.99e-06 | 4.33e-05 / 17651 | 4.01e-05 / 10271 | 12057 / 10271 | 0 / 0 / 0 | 23.2x / 43.2x |  |
| spv_mode_HQspline_h3 | 0.888 | 0 / 0 / 0 **bit-identical** | 6.07e-05 / 30884 | 4.58e-05 / 2.76e-06 | 6.07e-05 / 30884 | 6.37e-05 / 22549 | 24844 / 22549 | 0 / 0 / 0 | 5.7x / 8.7x |  |
| spv_type0_hsin | 0.766 | 0 / 0 / 0 **bit-identical** | 6.30e-05 / 30142 | 4.58e-05 / 2.82e-06 | 6.30e-05 / 30142 | 5.33e-05 / 19247 | 22476 / 19247 | 0 / 0 / 0 | 6.2x / 8.6x |  |
| spv_type1_rect | 0.833 | 0 / 0 / 0 **bit-identical** | 6.30e-05 / 28325 | 4.58e-05 / 2.66e-06 | 6.30e-05 / 28325 | 5.86e-05 / 20430 | 23431 / 20430 | 0 / 0 / 0 | 6.1x / 8.9x |  |
| spv_type2_org1 | 0.940 | 0 / 0 / 0 **bit-identical** | 6.22e-05 / 32455 | 4.58e-05 / 2.70e-06 | 6.22e-05 / 32455 | 5.77e-05 / 24448 | 25163 / 24448 | 0 / 0 / 0 | 6.5x / 8.3x |  |
| spv_type3_org2 | 0.734 | 0 / 0 / 0 **bit-identical** | 6.43e-05 / 26856 | 4.58e-05 / 2.56e-06 | 6.43e-05 / 26856 | 5.01e-05 / 17041 | 21373 / 17041 | 0 / 0 / 0 | 5.8x / 8.7x |  |
| spv_type4_org3 | 0.942 | 0 / 0 / 0 **bit-identical** | 6.96e-05 / 29574 | 4.58e-05 / 2.61e-06 | 6.96e-05 / 29574 | 5.06e-05 / 20736 | 24104 / 20736 | 0 / 0 / 0 | 6.2x / 8.6x |  |
| spv_type5_org4 | 0.759 | 0 / 0 / 0 **bit-identical** | 7.67e-05 / 27429 | 4.65e-05 / 2.30e-06 | 7.67e-05 / 27429 | 5.77e-05 / 18602 | 22829 / 18602 | 0 / 0 / 0 | 5.6x / 8.5x |  |
| spv_type6_sin | 0.845 | 0 / 0 / 0 **bit-identical** | 6.88e-05 / 28855 | 4.58e-05 / 2.49e-06 | 6.88e-05 / 28855 | 5.47e-05 / 19950 | 23292 / 19950 | 0 / 0 / 0 | 6.5x / 8.4x |  |
| spv_type7_random | 0.860 | 0 / 0 / 0 **bit-identical** | 5.66e-05 / 28138 | 5.20e-05 / 2.38e-06 | 5.66e-05 / 28138 | 4.94e-05 / 15238 | 24256 / 15238 | 0 / 0 / 0 | 5.9x / 8.9x |  |
| spv_type8_tri1 | 0.869 | 0 / 0 / 0 **bit-identical** | 6.26e-05 / 29738 | 4.58e-05 / 2.20e-06 | 6.26e-05 / 29738 | 5.76e-05 / 21038 | 23054 / 21038 | 0 / 0 / 0 | 6.1x / 8.8x |  |
| spv_type9_tri2 | 0.969 | 0 / 0 / 0 **bit-identical** | 6.75e-05 / 30587 | 4.58e-05 / 2.63e-06 | 6.75e-05 / 30587 | 5.76e-05 / 22072 | 25331 / 22072 | 0 / 0 / 0 | 6.2x / 8.8x |  |
| spv_type10_ot1 | 0.980 | 0 / 0 / 0 **bit-identical** | 6.59e-05 / 29259 | 4.19e-05 / 2.59e-06 | 6.59e-05 / 29259 | 5.77e-05 / 19897 | 22997 / 19897 | 0 / 0 / 0 | 6.6x / 9.0x |  |
| spv_type11_ot2 | 0.901 | 0 / 0 / 0 **bit-identical** | 6.27e-05 / 34832 | 4.58e-05 / 2.60e-06 | 6.27e-05 / 34832 | 5.77e-05 / 23725 | 29190 / 23725 | 0 / 0 / 0 | 5.9x / 8.9x |  |
| spv_type12_ot3 | 0.804 | 0 / 0 / 0 **bit-identical** | 5.89e-05 / 28754 | 4.12e-05 / 2.44e-06 | 5.89e-05 / 28754 | 5.44e-05 / 19081 | 24644 / 19081 | 0 / 0 / 0 | 5.7x / 8.5x |  |
| spv_type13_ot4 | 0.744 | 0 / 0 / 0 **bit-identical** | 7.45e-05 / 33292 | 4.58e-05 / 2.64e-06 | 7.45e-05 / 33292 | 6.87e-05 / 20534 | 28536 / 20534 | 0 / 0 / 0 | 6.3x / 8.1x |  |
| spv_type14_ot1p | 1.008 | 0 / 0 / 0 **bit-identical** | 6.21e-05 / 32397 | 4.58e-05 / 2.67e-06 | 6.21e-05 / 32397 | 5.39e-05 / 19284 | 27538 / 19284 | 0 / 0 / 0 | 6.0x / 8.3x |  |
| spv_type15_ot2p | 0.906 | 0 / 0 / 0 **bit-identical** | 6.16e-05 / 28170 | 4.58e-05 / 2.30e-06 | 6.16e-05 / 28170 | 5.42e-05 / 19113 | 23129 / 19113 | 0 / 0 / 0 | 6.8x / 9.1x |  |
| spv_type16_ot3p | 0.788 | 0 / 0 / 0 **bit-identical** | 5.99e-05 / 27514 | 5.29e-05 / 2.62e-06 | 5.99e-05 / 27514 | 5.34e-05 / 16824 | 22647 / 16824 | 0 / 0 / 0 | 6.4x / 9.1x |  |
| spv_type17_ot4p | 0.919 | 0 / 0 / 0 **bit-identical** | 6.86e-05 / 29519 | 4.11e-05 / 2.47e-06 | 6.86e-05 / 29519 | 5.40e-05 / 20049 | 23757 / 20049 | 0 / 0 / 0 | 6.9x / 9.0x |  |
| spv_type18_metal | 0.904 | 0 / 0 / 0 **bit-identical** | 6.28e-05 / 32664 | 4.58e-05 / 2.75e-06 | 6.28e-05 / 32664 | 5.77e-05 / 21036 | 27153 / 21036 | 0 / 0 / 0 | 6.3x / 8.7x |  |
| spv_res0_4096_h3 | 0.747 | 0 / 0 / 0 **bit-identical** | 5.56e-05 / 20486 | 4.07e-05 / 1.83e-06 | 5.56e-05 / 20486 | 5.52e-05 / 13613 | 15238 / 13613 | 0 / 0 / 0 | 6.8x / 9.1x |  |
| spv_res1_8192_h3 | 0.956 | 0 / 0 / 0 **bit-identical** | 6.79e-05 / 35131 | 4.62e-05 / 3.01e-06 | 6.79e-05 / 35131 | 6.16e-05 / 24993 | 28516 / 24993 | 0 / 0 / 0 | 6.7x / 8.7x |  |
| spv_res2_16384_h3 | 0.943 | 0 / 0 / 0 **bit-identical** | 8.14e-05 / 32220 | 4.58e-05 / 3.18e-06 | 8.14e-05 / 32220 | 5.77e-05 / 23432 | 29202 / 23432 | 0 / 0 / 0 | 6.7x / 9.3x |  |
| spv_res3_32768_h3 | 0.925 | 0 / 0 / 0 **bit-identical** | 1.73e-04 / 43792 | 4.58e-05 / 3.12e-06 | 1.73e-04 / 43792 | 8.37e-05 / 41790 | 43492 / 41790 | 0 / 0 / 0 | 7.0x / 8.6x |  |
| spv_res4_65536_h3 | 0.707 | 0 / 0 / 0 **bit-identical** | 1.11e-04 / 43435 | 4.58e-05 / 2.98e-06 | 1.11e-04 / 43435 | 7.81e-05 / 40300 | 42265 / 40300 | 0 / 0 / 0 | 6.4x / 7.7x |  |
| spv_res5_131072_h3 | 0.754 | 0 / 0 / 0 **bit-identical** | 1.33e-04 / 43232 | 4.58e-05 / 3.31e-06 | 1.33e-04 / 43232 | 8.63e-05 / 38883 | 42371 / 38883 | 0 / 0 / 0 | 6.9x / 8.9x |  |
| spv_correct_fft_h3 | 1.131 | 0 / 0 / 0 **bit-identical** | 5.43e-05 / 29040 | 4.58e-05 / 2.23e-06 | 5.43e-05 / 29040 | 5.34e-05 / 17528 | 21585 / 17528 | 0 / 0 / 0 | 6.4x / 9.5x |  |
| spv_correct_fft_metal_res3 | 0.663 | 0 / 0 / 0 **bit-identical** | 1.09e-04 / 41668 | 4.58e-05 / 1.76e-06 | 1.09e-04 / 41668 | 8.03e-05 / 36872 | 38528 / 36872 | 0 / 0 / 0 | 6.8x / 9.3x |  |
| spv_16_harmonics | 0.886 | 0 / 0 / 0 **bit-identical** | 6.30e-05 / 27311 | 4.58e-05 / 2.78e-06 | 6.30e-05 / 27311 | 4.71e-05 / 18441 | 22636 / 18441 | 0 / 0 / 0 | 6.5x / 9.5x |  |
| spv_16_harmonics_res4_HQ | 0.850 | 0 / 0 / 0 **bit-identical** | 1.00e-04 / 36200 | 3.17e-05 / 2.19e-06 | 1.00e-04 / 36200 | 6.34e-05 / 35724 | 31976 / 35724 | 0 / 0 / 0 | 10.5x / 18.5x |  |
| spv_edge_freqs | 0.892 | 0 / 0 / 0 **bit-identical** | 7.22e-05 / 33456 | 4.03e-05 / 2.33e-06 | 7.22e-05 / 33456 | 6.31e-05 / 24078 | 26908 / 24078 | 0 / 0 / 0 | 6.8x / 9.2x |  |
| spv_noenv_sustain_on | 0.743 | 0 / 0 / 0 **bit-identical** | 5.77e-05 / 19483 | 4.58e-05 / 2.01e-06 | 5.77e-05 / 19483 | 5.77e-05 / 12698 | 14468 / 12698 | 0 / 0 / 0 | 17.6x / 16.5x |  |
| spv_noenv_sustain_off | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 527.4x / 470.6x |  |
| spv_env_a100_r50 | 0.458 | 0 / 0 / 0 **bit-identical** | 3.42e-05 / 26270 | 2.47e-05 / 1.19e-06 | 3.42e-05 / 26270 | 3.20e-05 / 17838 | 20094 / 17838 | 0 / 0 / 0 | 8.0x / 11.5x |  |
| spv_sustain_off_a20_r200 | 0.629 | 0 / 0 / 0 **bit-identical** | 4.89e-05 / 30434 | 4.46e-05 / 1.85e-06 | 4.89e-05 / 30434 | 4.56e-05 / 21971 | 24344 / 21971 | 0 / 0 / 0 | 6.0x / 7.7x |  |
| spv_poly1_stealing | 0.422 | 0 / 0 / 0 **bit-identical** | 4.33e-05 / 13682 | 2.97e-05 / 1.13e-06 | 4.33e-05 / 13682 | 4.33e-05 / 8219 | 9461 / 8219 | 0 / 0 / 0 | 24.8x / 36.6x |  |
| spv_poly32_dense | 0.703 | 0 / 0 / 0 **bit-identical** | 4.02e-05 / 39705 | 2.56e-05 / 1.89e-06 | 4.02e-05 / 39705 | 3.17e-05 / 37186 | 37959 / 37186 | 0 / 0 / 0 | 1.7x / 2.4x |  |
| spv_pan_vol_changes | 1.775 | 0 / 0 / 0 **bit-identical** | 1.15e-04 / 30884 | 9.16e-05 / 3.68e-06 | 1.15e-04 / 30884 | 1.17e-04 / 22549 | 24844 / 22549 | 0 / 0 / 0 | 5.9x / 9.2x |  |
| spv_extreme_pitches | 1.209 | 0 / 0 / 0 **bit-identical** | 6.10e-05 / 20844 | 4.58e-05 / 2.43e-06 | 6.10e-05 / 20844 | 6.10e-05 / 14273 | 15734 / 14273 | 0 / 0 / 0 | 10.6x / 13.9x |  |
| spv_harmonic_change_midrun | 0.846 | 0 / 0 / 0 **bit-identical** | 7.20e-05 / 31391 | 4.58e-05 / 2.75e-06 | 7.20e-05 / 31391 | 6.57e-05 / 21233 | 26064 / 21482 | 7.08e-01 / 2.42e-02 / 512 | 3.8x / 7.1x | official sunvox.so rebuilds the table in a worker thread: the switch time inside the render call is not deterministic |
| spv_48k_h3 | 0.815 | 0 / 0 / 0 **bit-identical** | 6.20e-05 / 29659 | 4.14e-05 / 2.36e-06 | 6.20e-05 / 29659 | 4.58e-05 / 21367 | 23590 / 21367 | 0 / 0 / 0 | 6.7x / 8.4x |  |
| spv_96k_spline_res2 | 1.099 | 0 / 0 / 0 **bit-identical** | 6.87e-05 / 31164 | 4.74e-05 / 3.38e-06 | 6.87e-05 / 31164 | 5.76e-05 / 21713 | 28059 / 21713 | 0 / 0 / 0 | 3.0x / 4.2x |  |
| spv_22050_h3 | 0.934 | 0 / 0 / 0 **bit-identical** | 6.28e-05 / 31214 | 4.58e-05 / 2.53e-06 | 6.28e-05 / 31214 | 6.40e-05 / 22647 | 44099 / 44099 | 1.23e+00 / 2.94e-01 / 44099 | 13.8x / 17.4x | official sunvox.so renders rates < 44100 exactly as at 44100 (library-level, not the module): not comparable |

