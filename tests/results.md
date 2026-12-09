# SunVox port: numerical comparison

All renders: 1 s (44100 frames), host block 256, stereo float32; 44.1 kHz unless the case name says otherwise. References: the unmodified SunVox module source compiled by ref/build.sh (strict IEEE and -O3 -ffast-math) and the official prebuilt sunvox.so driven through its C API (ref/official).
"ndiff" = number of frames where L or R differ at all (float32 compare). Errors are absolute (full scale = 1.0). "RT" = realtime factor of the JSFX in the offline EEL2 runner (portable bytecode interpreter, exact / fast mode).

## Summary

| module | cases | JSFX exact == ref strict | JSFX exact == ref fast-math | JSFX "official" render == official sunvox.so (compared) | max abs err vs strict (exact mode) | max abs err fast mode | RT exact (min / median) | RT fast (median) |
|---|---|---|---|---|---|---|---|---|
| Generator | 31 | 21 | 21 | 19 (29) | 2.38e-07 | 4.77e-07 | 2.9x / 20.4x | 31.6x |
| Filter | 151 | 151 | 1 | 150 (151) | 0 | 2.38e-06 | 1.6x / 6.6x | 18.9x |
| Distortion | 65 | 61 | 47 | 47 (65) | 1.19e-07 | 3.05e-05 | 5.0x / 24.8x | 55.8x |
| Reverb | 38 | 38 | 9 | 38 (38) | 0 | 1.94e-06 | 0.9x / 2.1x | 6.8x |
| DrumSynth | 24 | 24 | 21 | 23 (24) | 0 | 1.04e-06 | 2.4x / 16.6x | 19.8x |
| SpectraVoice | 48 | 48 | 1 | 46 (48) | 0 | 9.16e-05 | 1.9x / 7.3x | 9.9x |
| FM | 29 | 29 | 1 | 28 (29) | 0 | 1.21e-04 | 1.2x / 4.7x | 17.9x |
| PitchShifter | 33 | 33 | 33 | 30 (33) | 0 | 2.38e-07 | 5.2x / 11.3x | 32.2x |

"official" render = the JSFX precision mode meant to match the official binary: Filter "-ffast-math order" (API-mode renders, see NOTES.md); Distortion / Reverb / DrumSynth / SpectraVoice / FM / PitchShifter "official x86_64 build" (sv_prec 2, direct renders; the official SpectraVoice runs get a 1024-frame pre-roll and a 300 ms wait after controller events, because SunVox builds the wavetable in a worker thread); Generator: bit-exact mode. Times are from the offline runner (EEL2 portable bytecode interpreter, not the REAPER JIT).

## Generator

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|
| gen_0_triangle_default | 0.966 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 25.5x / 32.2x |  |
| gen_1_saw_default | 1.029 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.9x / 31.9x |  |
| gen_2_square_default | 1.141 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.2x / 34.3x |  |
| gen_3_noise_default | 1.102 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.7x / 35.4x |  |
| gen_4_drawn_default | 0.925 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 25.7x / 34.1x |  |
| gen_5_sin_default | 1.043 | 1.19e-07 / 3.29e-09 / 620  | 1.19e-07 / 9955 | 1.79e-07 / 3.54e-08 | 1.19e-07 / 10066 | 10066 / 0 | 1.19e-07 / 1.69e-08 / 9955 | 19.8x / 33.0x |  |
| gen_6_hsin_default | 1.043 | 1.19e-07 / 2.31e-09 / 333  | 1.19e-07 / 4853 | 1.19e-07 / 1.73e-08 | 1.19e-07 / 5009 | 5009 / 0 | 1.19e-07 / 1.17e-08 / 4853 | 21.4x / 31.1x |  |
| gen_7_asin_default | 1.096 | 1.19e-07 / 3.73e-09 / 449  | 1.19e-07 / 6979 | 1.19e-07 / 2.69e-08 | 1.19e-07 / 7149 | 7149 / 0 | 1.19e-07 / 1.84e-08 / 6979 | 19.1x / 31.9x |  |
| gen_8_psin_default | 1.052 | 5.96e-08 / 2.26e-09 / 329  | 1.19e-07 / 3410 | 1.19e-07 / 1.20e-08 | 1.19e-07 / 3474 | 3474 / 0 | 1.19e-07 / 1.01e-08 / 3410 | 21.5x / 31.5x |  |
| gen_0_triangle_stereo_pan_env | 1.509 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 1.09e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.7x / 15.6x |  |
| gen_1_saw_stereo_pan_env | 1.618 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 1.11e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 12.1x / 20.0x |  |
| gen_2_square_stereo_pan_env | 1.781 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.05e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 11.9x / 20.1x |  |
| gen_3_noise_stereo_pan_env | 1.722 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 8.77e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 11.3x / 19.4x |  |
| gen_5_sin_stereo_pan_env | 1.513 | 2.38e-07 / 4.26e-09 / 863  | 2.38e-07 / 863 | 2.98e-07 / 4.42e-08 | 0 / 0 | 0 / 0 | 2.38e-07 / 4.26e-09 / 863 | 8.0x / 16.4x |  |
| gen_8_psin_stereo_pan_env | 1.644 | 1.19e-07 / 2.78e-09 / 478  | 2.38e-07 / 6946 | 2.38e-07 / 1.75e-08 | 2.38e-07 / 6571 | 6571 / 0 | 2.38e-07 / 8.78e-09 / 6946 | 8.9x / 14.8x |  |
| gen_saw_sustain_off_env | 0.490 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 1.99e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 38.8x / 53.3x |  |
| gen_tri_sustain_off_noenv | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 93.4x / 120.1x |  |
| gen_sq_poly4_stealing_release | 1.586 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 7.35e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 12.8x / 17.0x |  |
| gen_sin_poly16_dense | 2.906 | 2.38e-07 / 1.11e-08 / 1299  | 2.38e-07 / 1299 | 4.77e-07 / 8.12e-08 | 0 / 0 | 0 / 0 | 2.38e-07 / 1.11e-08 / 1299 | 2.9x / 5.3x |  |
| gen_square_duty100 | 1.141 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 29.2x / 35.3x |  |
| gen_psin_duty100 | 0.259 | 1.49e-08 / 5.55e-10 / 173  | 1.49e-08 / 136 | 1.49e-08 / 1.39e-09 | 1.49e-08 / 57 | 57 / 0 | 1.49e-08 / 5.25e-10 / 136 | 24.6x / 32.2x |  |
| gen_square_duty900 | 1.141 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 29.3x / 37.2x |  |
| gen_psin_duty900 | 1.096 | 1.19e-07 / 3.51e-09 / 398  | 1.19e-07 / 6903 | 1.19e-07 / 2.35e-08 | 1.19e-07 / 7004 | 7004 / 0 | 1.19e-07 / 1.81e-08 / 6903 | 19.6x / 31.6x |  |
| gen_saw_extreme_pitches | 1.424 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a | 32.9x / 41.5x |  |
| gen_tri_fm128 | 1.062 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 14.9x / 19.8x |  |
| gen_sin_fm256_env | 0.989 | 1.19e-07 / 3.08e-09 / 571  | 1.19e-07 / 1156 | 1.92e-07 / 3.53e-08 | 5.96e-08 / 594 | 594 / 0 | 1.19e-07 / 4.51e-09 / 1156 | 15.5x / 24.5x |  |
| gen_noise_stereo | 1.127 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 20.4x / 30.6x |  |
| gen_saw_relnote-12_finetune37 | 0.998 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a | 28.9x / 38.1x |  |
| gen_tri_48k_env | 0.899 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.10e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 7.7x / 12.0x |  |
| gen_square_96k_poly3 | 1.266 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 6.93e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 7.9x / 10.2x |  |
| gen_saw_volume_change | 1.662 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 29.6x / 38.1x |  |

## Filter

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| flt_LP_HQ_f300_r0_noise | 0.140 | 0 / 0 / 0 **bit-identical** | 2.24e-08 / 36347 | 5.96e-08 / 7.71e-09 | 2.24e-08 / 36347 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 19.0x |  |
| flt_LP_HQ_f300_r0_saw | 0.412 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 13211 | 2.98e-07 / 5.30e-08 | 5.96e-08 / 13211 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.7x / 18.3x |  |
| flt_LP_HQ_f300_r900_noise | 0.208 | 0 / 0 / 0 **bit-identical** | 4.47e-08 / 38091 | 8.94e-08 / 1.28e-08 | 4.47e-08 / 38091 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.9x / 17.7x |  |
| flt_LP_HQ_f300_r1500_noise | 0.745 | 0 / 0 / 0 **bit-identical** | 1.33e-06 / 43985 | 9.39e-07 / 1.85e-07 | 1.33e-06 / 43985 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.0x / 18.2x |  |
| flt_LP_HQ_f300_r1500_saw | 1.401 | 0 / 0 / 0 **bit-identical** | 2.03e-06 / 43891 | 1.61e-06 / 3.86e-07 | 2.03e-06 / 43891 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 17.9x |  |
| flt_LP_HQ_f2000_r0_noise | 0.358 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 33065 | 7.45e-08 / 8.44e-09 | 5.96e-08 / 33065 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.0x / 18.4x |  |
| flt_LP_HQ_f2000_r0_saw | 0.490 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 14710 | 1.49e-07 / 6.36e-08 | 5.96e-08 / 14710 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.4x |  |
| flt_LP_HQ_f2000_r900_noise | 0.519 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 36244 | 1.04e-07 / 1.50e-08 | 1.19e-07 / 36244 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.7x |  |
| flt_LP_HQ_f2000_r1500_noise | 2.133 | 0 / 0 / 0 **bit-identical** | 1.67e-06 / 43782 | 1.07e-06 / 1.95e-07 | 1.67e-06 / 43782 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.6x |  |
| flt_LP_HQ_f2000_r1500_saw | 1.702 | 0 / 0 / 0 **bit-identical** | 1.19e-06 / 43742 | 1.07e-06 / 1.75e-07 | 1.19e-06 / 43742 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 16.2x |  |
| flt_LP_HQ_f9000_r0_noise | 0.471 | 0 / 0 / 0 **bit-identical** | 8.94e-08 / 27085 | 7.45e-08 / 1.31e-08 | 8.94e-08 / 27085 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.9x |  |
| flt_LP_HQ_f9000_r0_saw | 0.498 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 11954 | 3.35e-08 / 1.58e-08 | 5.96e-08 / 11954 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.8x / 19.0x |  |
| flt_LP_HQ_f9000_r900_noise | 0.831 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 31504 | 1.27e-07 / 2.19e-08 | 1.49e-07 / 31504 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.5x |  |
| flt_LP_HQ_f9000_r1500_noise | 5.109 | 0 / 0 / 0 **bit-identical** | 2.38e-06 / 43385 | 1.91e-06 / 2.88e-07 | 2.38e-06 / 43385 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.3x |  |
| flt_LP_HQ_f9000_r1500_saw | 1.317 | 0 / 0 / 0 **bit-identical** | 4.77e-07 / 42578 | 3.58e-07 / 5.50e-08 | 4.77e-07 / 42578 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.0x / 18.3x |  |
| flt_LP_LQ_f300_r0_noise | 0.083 | 0 / 0 / 0 **bit-identical** | 1.49e-08 / 39194 | 3.73e-08 / 5.12e-09 | 1.49e-08 / 39194 | 0 / 0 | - / 0 | 0 / 0 / 0 | 9.4x / 26.7x |  |
| flt_LP_LQ_f300_r0_saw | 0.326 | 0 / 0 / 0 **bit-identical** | 4.47e-08 / 19887 | 1.19e-07 / 3.32e-08 | 4.47e-08 / 19887 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.3x / 24.4x |  |
| flt_LP_LQ_f300_r900_noise | 0.147 | 0 / 0 / 0 **bit-identical** | 2.98e-08 / 40458 | 5.22e-08 / 9.33e-09 | 2.98e-08 / 40458 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.5x / 26.2x |  |
| flt_LP_LQ_f300_r1500_noise | 0.664 | 0 / 0 / 0 **bit-identical** | 8.34e-07 / 43930 | 6.26e-07 / 1.33e-07 | 8.34e-07 / 43930 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.5x / 25.7x |  |
| flt_LP_LQ_f300_r1500_saw | 1.699 | 0 / 0 / 0 **bit-identical** | 2.56e-06 / 43754 | 2.38e-06 / 5.51e-07 | 2.56e-06 / 43754 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.0x / 25.1x |  |
| flt_LP_LQ_f2000_r0_noise | 0.274 | 0 / 0 / 0 **bit-identical** | 3.73e-08 / 37260 | 4.47e-08 / 6.26e-09 | 3.73e-08 / 37260 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.7x / 26.4x |  |
| flt_LP_LQ_f2000_r0_saw | 0.476 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 22599 | 1.49e-07 / 4.83e-08 | 5.96e-08 / 22599 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.0x / 25.3x |  |
| flt_LP_LQ_f2000_r900_noise | 0.423 | 0 / 0 / 0 **bit-identical** | 7.45e-08 / 39114 | 8.94e-08 / 1.08e-08 | 7.45e-08 / 39114 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.4x / 26.3x |  |
| flt_LP_LQ_f2000_r1500_noise | 1.640 | 0 / 0 / 0 **bit-identical** | 1.19e-06 / 43867 | 8.34e-07 / 1.54e-07 | 1.19e-06 / 43867 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.6x / 26.3x |  |
| flt_LP_LQ_f2000_r1500_saw | 2.300 | 0 / 0 / 0 **bit-identical** | 2.03e-06 / 43816 | 1.61e-06 / 3.41e-07 | 2.03e-06 / 43816 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.0x / 27.1x |  |
| flt_LP_LQ_f9000_r0_noise | 0.435 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 33844 | 7.45e-08 / 1.41e-08 | 1.19e-07 / 33844 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.4x / 27.2x |  |
| flt_LP_LQ_f9000_r0_saw | 0.496 | 0 / 0 / 0 **bit-identical** | 2.98e-08 / 20325 | 5.96e-08 / 1.64e-08 | 2.98e-08 / 20325 | 0 / 0 | - / 0 | 0 / 0 / 0 | 12.0x / 26.6x |  |
| flt_LP_LQ_f9000_r900_noise | 0.767 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 35656 | 1.19e-07 / 1.97e-08 | 1.49e-07 / 35656 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.6x / 27.4x |  |
| flt_LP_LQ_f9000_r1500_noise | 4.238 | 0 / 0 / 0 **bit-identical** | 2.15e-06 / 43436 | 1.43e-06 / 2.34e-07 | 2.15e-06 / 43436 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.0x / 27.4x |  |
| flt_LP_LQ_f9000_r1500_saw | 1.510 | 0 / 0 / 0 **bit-identical** | 6.56e-07 / 43240 | 4.47e-07 / 9.41e-08 | 6.56e-07 / 43240 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.8x / 26.3x |  |
| flt_HP_HQ_f300_r0_noise | 0.662 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 28003 | 6.71e-08 / 1.30e-08 | 1.19e-07 / 28003 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.6x / 16.8x |  |
| flt_HP_HQ_f300_r0_saw | 0.954 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 35952 | 1.79e-07 / 3.26e-08 | 1.19e-07 / 35952 | 0 / 0 | - / 0 | 0 / 0 / 0 | 4.9x / 16.0x |  |
| flt_HP_HQ_f300_r900_noise | 0.663 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 30628 | 1.19e-07 / 1.68e-08 | 1.19e-07 / 30628 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.7x / 17.4x |  |
| flt_HP_HQ_f300_r1500_noise | 1.199 | 0 / 0 / 0 **bit-identical** | 1.36e-06 / 43860 | 9.24e-07 / 1.86e-07 | 1.36e-06 / 43860 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 18.5x |  |
| flt_HP_HQ_f300_r1500_saw | 1.303 | 0 / 0 / 0 **bit-identical** | 2.09e-06 / 43944 | 1.61e-06 / 3.86e-07 | 2.09e-06 / 43944 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 17.4x |  |
| flt_HP_HQ_f2000_r0_noise | 0.702 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 34193 | 5.96e-08 / 1.42e-08 | 1.19e-07 / 34193 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 18.1x |  |
| flt_HP_HQ_f2000_r0_saw | 0.668 | 0 / 0 / 0 **bit-identical** | 8.94e-08 / 43381 | 8.20e-08 / 1.10e-08 | 8.94e-08 / 43381 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 16.9x |  |
| flt_HP_HQ_f2000_r900_noise | 0.936 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 36526 | 1.19e-07 / 1.91e-08 | 1.49e-07 / 36526 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 16.7x |  |
| flt_HP_HQ_f2000_r1500_noise | 2.287 | 0 / 0 / 0 **bit-identical** | 1.67e-06 / 43796 | 1.07e-06 / 1.96e-07 | 1.67e-06 / 43796 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 17.9x |  |
| flt_HP_HQ_f2000_r1500_saw | 1.239 | 0 / 0 / 0 **bit-identical** | 1.19e-06 / 43863 | 1.19e-06 / 1.76e-07 | 1.19e-06 / 43863 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 18.8x |  |
| flt_HP_HQ_f9000_r0_noise | 0.783 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 34034 | 1.49e-07 / 2.13e-08 | 1.79e-07 / 34034 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 18.5x |  |
| flt_HP_HQ_f9000_r0_saw | 0.500 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 30952 | 4.47e-08 / 2.82e-09 | 5.96e-08 / 30952 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.8x / 17.8x |  |
| flt_HP_HQ_f9000_r900_noise | 1.040 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 36576 | 1.79e-07 / 2.78e-08 | 2.38e-07 / 36576 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.0x |  |
| flt_HP_HQ_f9000_r1500_noise | 5.003 | 0 / 0 / 0 **bit-identical** | 2.38e-06 / 43514 | 1.91e-06 / 2.92e-07 | 2.38e-06 / 43514 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 18.9x |  |
| flt_HP_HQ_f9000_r1500_saw | 0.867 | 0 / 0 / 0 **bit-identical** | 5.07e-07 / 44049 | 3.87e-07 / 5.46e-08 | 5.07e-07 / 44049 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 19.6x |  |
| flt_HP_LQ_f300_r0_noise | 0.667 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 24456 | 5.96e-08 / 1.33e-08 | 5.96e-08 / 24456 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.1x / 27.9x |  |
| flt_HP_LQ_f300_r0_saw | 1.003 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 34119 | 1.64e-07 / 3.37e-08 | 1.19e-07 / 34119 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.6x / 28.0x |  |
| flt_HP_LQ_f300_r900_noise | 0.651 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 28035 | 8.94e-08 / 1.54e-08 | 1.19e-07 / 28035 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.1x / 27.5x |  |
| flt_HP_LQ_f300_r1500_noise | 1.142 | 0 / 0 / 0 **bit-identical** | 8.64e-07 / 43501 | 6.56e-07 / 1.34e-07 | 8.64e-07 / 43501 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.9x / 26.9x |  |
| flt_HP_LQ_f300_r1500_saw | 1.997 | 0 / 0 / 0 **bit-identical** | 2.62e-06 / 43885 | 2.38e-06 / 5.52e-07 | 2.62e-06 / 43885 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.3x / 27.9x |  |
| flt_HP_LQ_f2000_r0_noise | 0.886 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 31942 | 5.96e-08 / 1.62e-08 | 1.19e-07 / 31942 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.3x / 28.0x |  |
| flt_HP_LQ_f2000_r0_saw | 1.000 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 42282 | 1.19e-07 / 1.57e-08 | 1.19e-07 / 42282 | 0 / 0 | - / 0 | 0 / 0 / 0 | 12.4x / 27.7x |  |
| flt_HP_LQ_f2000_r900_noise | 0.891 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 34121 | 1.19e-07 / 1.81e-08 | 1.19e-07 / 34121 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.1x / 27.5x |  |
| flt_HP_LQ_f2000_r1500_noise | 2.073 | 0 / 0 / 0 **bit-identical** | 1.25e-06 / 43793 | 8.34e-07 / 1.56e-07 | 1.25e-06 / 43793 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.4x / 27.6x |  |
| flt_HP_LQ_f2000_r1500_saw | 1.902 | 0 / 0 / 0 **bit-identical** | 2.03e-06 / 43877 | 1.67e-06 / 3.43e-07 | 2.03e-06 / 43877 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.4x / 26.1x |  |
| flt_HP_LQ_f9000_r0_noise | 1.271 | 0 / 0 / 0 **bit-identical** | 3.58e-07 / 35587 | 2.38e-07 / 3.99e-08 | 3.58e-07 / 35587 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.8x / 24.8x |  |
| flt_HP_LQ_f9000_r0_saw | 1.000 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 32186 | 1.19e-07 / 8.30e-09 | 1.49e-07 / 32186 | 0 / 0 | - / 0 | 0 / 0 / 0 | 12.0x / 27.2x |  |
| flt_HP_LQ_f9000_r900_noise | 1.385 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 36869 | 2.38e-07 / 3.17e-08 | 2.38e-07 / 36869 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.5x / 27.6x |  |
| flt_HP_LQ_f9000_r1500_noise | 4.521 | 0 / 0 / 0 **bit-identical** | 2.15e-06 / 43590 | 1.43e-06 / 2.39e-07 | 2.15e-06 / 43590 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.2x / 26.4x |  |
| flt_HP_LQ_f9000_r1500_saw | 1.051 | 0 / 0 / 0 **bit-identical** | 6.56e-07 / 43913 | 4.47e-07 / 9.57e-08 | 6.56e-07 / 43913 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.7x / 23.8x |  |
| flt_BP_HQ_f300_r0_noise | 0.142 | 0 / 0 / 0 **bit-identical** | 2.98e-08 / 33402 | 3.73e-08 / 5.42e-09 | 2.98e-08 / 33402 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 18.7x |  |
| flt_BP_HQ_f300_r0_saw | 0.381 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 21177 | 1.19e-07 / 2.81e-08 | 5.96e-08 / 21177 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.8x / 18.4x |  |
| flt_BP_HQ_f300_r900_noise | 0.207 | 0 / 0 / 0 **bit-identical** | 4.47e-08 / 37317 | 7.45e-08 / 1.19e-08 | 4.47e-08 / 37317 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 18.1x |  |
| flt_BP_HQ_f300_r1500_noise | 0.763 | 0 / 0 / 0 **bit-identical** | 1.31e-06 / 43958 | 9.54e-07 / 1.86e-07 | 1.31e-06 / 43958 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 18.9x |  |
| flt_BP_HQ_f300_r1500_saw | 1.290 | 0 / 0 / 0 **bit-identical** | 1.97e-06 / 43888 | 1.67e-06 / 3.85e-07 | 1.97e-06 / 43888 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.4x |  |
| flt_BP_HQ_f2000_r0_noise | 0.330 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 32129 | 4.47e-08 / 6.75e-09 | 5.96e-08 / 32129 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 18.1x |  |
| flt_BP_HQ_f2000_r0_saw | 0.440 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 39993 | 8.94e-08 / 4.11e-08 | 5.96e-08 / 39993 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 18.2x |  |
| flt_BP_HQ_f2000_r900_noise | 0.562 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 36748 | 8.94e-08 / 1.42e-08 | 1.19e-07 / 36748 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 18.6x |  |
| flt_BP_HQ_f2000_r1500_noise | 2.197 | 0 / 0 / 0 **bit-identical** | 1.67e-06 / 43813 | 1.07e-06 / 1.95e-07 | 1.67e-06 / 43813 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 18.7x |  |
| flt_BP_HQ_f2000_r1500_saw | 1.269 | 0 / 0 / 0 **bit-identical** | 1.19e-06 / 43871 | 1.13e-06 / 1.75e-07 | 1.19e-06 / 43871 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 18.9x |  |
| flt_BP_HQ_f9000_r0_noise | 0.305 | 0 / 0 / 0 **bit-identical** | 8.94e-08 / 31321 | 7.26e-08 / 1.14e-08 | 8.94e-08 / 31321 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.7x / 19.0x |  |
| flt_BP_HQ_f9000_r0_saw | 0.318 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 43863 | 2.98e-08 / 5.67e-09 | 5.96e-08 / 43863 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 18.1x |  |
| flt_BP_HQ_f9000_r900_noise | 0.816 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 33023 | 1.19e-07 / 2.09e-08 | 1.49e-07 / 33023 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 15.6x |  |
| flt_BP_HQ_f9000_r1500_noise | 4.944 | 0 / 0 / 0 **bit-identical** | 2.62e-06 / 43453 | 1.91e-06 / 2.89e-07 | 2.62e-06 / 43453 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.8x |  |
| flt_BP_HQ_f9000_r1500_saw | 0.975 | 0 / 0 / 0 **bit-identical** | 5.66e-07 / 44045 | 3.87e-07 / 5.43e-08 | 5.66e-07 / 44045 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 18.1x |  |
| flt_BP_LQ_f300_r0_noise | 0.105 | 0 / 0 / 0 **bit-identical** | 1.49e-08 / 34898 | 2.24e-08 / 3.71e-09 | 1.49e-08 / 34898 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.7x / 27.7x |  |
| flt_BP_LQ_f300_r0_saw | 0.320 | 0 / 0 / 0 **bit-identical** | 2.98e-08 / 19505 | 1.19e-07 / 1.99e-08 | 2.98e-08 / 19505 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.6x / 27.8x |  |
| flt_BP_LQ_f300_r900_noise | 0.157 | 0 / 0 / 0 **bit-identical** | 2.98e-08 / 39335 | 5.22e-08 / 8.42e-09 | 2.98e-08 / 39335 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.2x / 24.8x |  |
| flt_BP_LQ_f300_r1500_noise | 0.668 | 0 / 0 / 0 **bit-identical** | 7.45e-07 / 43950 | 6.56e-07 / 1.34e-07 | 7.45e-07 / 43950 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.1x / 27.3x |  |
| flt_BP_LQ_f300_r1500_saw | 1.999 | 0 / 0 / 0 **bit-identical** | 2.62e-06 / 43816 | 2.38e-06 / 5.50e-07 | 2.62e-06 / 43816 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.9x / 26.6x |  |
| flt_BP_LQ_f2000_r0_noise | 0.261 | 0 / 0 / 0 **bit-identical** | 2.98e-08 / 33924 | 2.98e-08 / 5.28e-09 | 2.98e-08 / 33924 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.0x / 26.9x |  |
| flt_BP_LQ_f2000_r0_saw | 0.435 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 38618 | 8.94e-08 / 3.14e-08 | 5.96e-08 / 38618 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.8x / 27.6x |  |
| flt_BP_LQ_f2000_r900_noise | 0.410 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 38378 | 6.89e-08 / 1.04e-08 | 5.96e-08 / 38378 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.4x / 25.8x |  |
| flt_BP_LQ_f2000_r1500_noise | 1.682 | 0 / 0 / 0 **bit-identical** | 1.07e-06 / 43890 | 8.05e-07 / 1.54e-07 | 1.07e-06 / 43890 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.2x / 27.7x |  |
| flt_BP_LQ_f2000_r1500_saw | 1.902 | 0 / 0 / 0 **bit-identical** | 1.91e-06 / 43851 | 1.67e-06 / 3.42e-07 | 1.91e-06 / 43851 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.2x / 24.5x |  |
| flt_BP_LQ_f9000_r0_noise | 0.574 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 32362 | 1.19e-07 / 1.82e-08 | 1.49e-07 / 32362 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.9x / 25.3x |  |
| flt_BP_LQ_f9000_r0_saw | 0.637 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 43752 | 5.96e-08 / 1.02e-08 | 5.96e-08 / 43752 | 0 / 0 | - / 0 | 0 / 0 / 0 | 12.0x / 26.6x |  |
| flt_BP_LQ_f9000_r900_noise | 0.845 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 35037 | 1.21e-07 / 2.15e-08 | 1.79e-07 / 35037 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.4x / 27.2x |  |
| flt_BP_LQ_f9000_r1500_noise | 4.323 | 0 / 0 / 0 **bit-identical** | 2.15e-06 / 43467 | 1.43e-06 / 2.35e-07 | 2.15e-06 / 43467 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.7x / 25.8x |  |
| flt_BP_LQ_f9000_r1500_saw | 1.044 | 0 / 0 / 0 **bit-identical** | 6.26e-07 / 43846 | 4.32e-07 / 9.45e-08 | 6.26e-07 / 43846 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.9x / 22.9x |  |
| flt_Notch_HQ_f300_r0_noise | 0.592 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 25746 | 5.96e-08 / 1.31e-08 | 1.19e-07 / 25746 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.8x / 17.3x |  |
| flt_Notch_HQ_f300_r0_saw | 0.589 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 23883 | 2.38e-07 / 4.23e-08 | 1.19e-07 / 23883 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 18.7x |  |
| flt_Notch_HQ_f300_r900_noise | 0.558 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 25653 | 8.94e-08 / 1.29e-08 | 5.96e-08 / 25653 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 18.0x |  |
| flt_Notch_HQ_f300_r1500_noise | 0.505 | 0 / 0 / 0 **bit-identical** | 8.94e-08 / 33174 | 8.94e-08 / 1.42e-08 | 8.94e-08 / 33174 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 18.3x |  |
| flt_Notch_HQ_f300_r1500_saw | 0.532 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 36488 | 1.19e-07 / 2.12e-08 | 1.19e-07 / 36488 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 18.5x |  |
| flt_Notch_HQ_f2000_r0_noise | 0.632 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 33710 | 1.19e-07 / 1.44e-08 | 1.19e-07 / 33710 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 18.0x |  |
| flt_Notch_HQ_f2000_r0_saw | 0.485 | 0 / 0 / 0 **bit-identical** | 7.45e-08 / 16978 | 1.62e-07 / 6.09e-08 | 7.45e-08 / 16978 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 18.3x |  |
| flt_Notch_HQ_f2000_r900_noise | 0.640 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 33458 | 6.43e-08 / 1.46e-08 | 1.19e-07 / 33458 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 18.6x |  |
| flt_Notch_HQ_f2000_r1500_noise | 0.539 | 0 / 0 / 0 **bit-identical** | 1.27e-07 / 37759 | 1.19e-07 / 1.92e-08 | 1.27e-07 / 37759 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 18.6x |  |
| flt_Notch_HQ_f2000_r1500_saw | 0.502 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 33288 | 1.19e-07 / 1.76e-08 | 1.19e-07 / 33288 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 18.9x |  |
| flt_Notch_HQ_f9000_r0_noise | 0.724 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 34330 | 1.19e-07 / 1.77e-08 | 1.19e-07 / 34330 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 18.9x |  |
| flt_Notch_HQ_f9000_r0_saw | 0.496 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 14886 | 4.47e-08 / 1.52e-08 | 5.96e-08 / 14886 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 18.9x |  |
| flt_Notch_HQ_f9000_r900_noise | 0.598 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 36946 | 1.04e-07 / 1.76e-08 | 1.19e-07 / 36946 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.3x |  |
| flt_Notch_HQ_f9000_r1500_noise | 0.631 | 0 / 0 / 0 **bit-identical** | 3.13e-07 / 41155 | 3.13e-07 / 3.40e-08 | 3.13e-07 / 41155 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 18.7x |  |
| flt_Notch_HQ_f9000_r1500_saw | 0.523 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 13169 | 5.96e-08 / 1.23e-08 | 5.96e-08 / 13169 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.3x / 15.9x |  |
| flt_Notch_LQ_f300_r0_noise | 0.620 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 22197 | 5.96e-08 / 1.23e-08 | 5.96e-08 / 22197 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.3x / 24.8x |  |
| flt_Notch_LQ_f300_r0_saw | 0.789 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 37032 | 2.01e-07 / 3.22e-08 | 1.19e-07 / 37032 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.4x / 24.9x |  |
| flt_Notch_LQ_f300_r900_noise | 0.587 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 22528 | 8.94e-08 / 1.21e-08 | 5.96e-08 / 22528 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.0x / 25.8x |  |
| flt_Notch_LQ_f300_r1500_noise | 0.517 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 29938 | 1.19e-07 / 1.51e-08 | 1.19e-07 / 29938 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.3x / 26.1x |  |
| flt_Notch_LQ_f300_r1500_saw | 0.568 | 0 / 0 / 0 **bit-identical** | 2.09e-07 / 40755 | 1.79e-07 / 3.59e-08 | 2.09e-07 / 40755 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.0x / 25.7x |  |
| flt_Notch_LQ_f2000_r0_noise | 0.871 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 30283 | 1.19e-07 / 1.68e-08 | 1.19e-07 / 30283 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.2x / 25.6x |  |
| flt_Notch_LQ_f2000_r0_saw | 0.540 | 0 / 0 / 0 **bit-identical** | 1.34e-07 / 22724 | 1.79e-07 / 4.80e-08 | 1.34e-07 / 22724 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.3x / 23.6x |  |
| flt_Notch_LQ_f2000_r900_noise | 0.727 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 29967 | 1.19e-07 / 1.59e-08 | 1.19e-07 / 29967 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.8x / 24.7x |  |
| flt_Notch_LQ_f2000_r1500_noise | 0.547 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 34913 | 1.79e-07 / 2.13e-08 | 1.79e-07 / 34913 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.6x / 26.1x |  |
| flt_Notch_LQ_f2000_r1500_saw | 0.512 | 0 / 0 / 0 **bit-identical** | 1.64e-07 / 41123 | 1.49e-07 / 3.51e-08 | 1.64e-07 / 41123 | 0 / 0 | - / 0 | 0 / 0 / 0 | 11.3x / 27.3x |  |
| flt_Notch_LQ_f9000_r0_noise | 1.323 | 0 / 0 / 0 **bit-identical** | 2.98e-07 / 35677 | 2.38e-07 / 3.54e-08 | 2.98e-07 / 35677 | 0 / 0 | - / 0 | 0 / 0 / 0 | 9.1x / 21.6x |  |
| flt_Notch_LQ_f9000_r0_saw | 0.509 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 22666 | 1.19e-07 / 1.72e-08 | 1.49e-07 / 22666 | 0 / 0 | - / 0 | 0 / 0 / 0 | 9.8x / 22.0x |  |
| flt_Notch_LQ_f9000_r900_noise | 0.921 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 34494 | 1.19e-07 / 2.35e-08 | 1.49e-07 / 34494 | 0 / 0 | - / 0 | 0 / 0 / 0 | 9.2x / 22.2x |  |
| flt_Notch_LQ_f9000_r1500_noise | 0.614 | 0 / 0 / 0 **bit-identical** | 2.68e-07 / 38944 | 2.68e-07 / 3.65e-08 | 2.68e-07 / 38944 | 0 / 0 | - / 0 | 0 / 0 / 0 | 9.2x / 21.0x |  |
| flt_Notch_LQ_f9000_r1500_saw | 0.517 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 24304 | 1.19e-07 / 1.33e-08 | 1.19e-07 / 24304 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.8x / 25.9x |  |
| flt_LP_HQ_rolloff1_noise | 0.506 | 0 / 0 / 0 **bit-identical** | 1.34e-07 / 40568 | 1.34e-07 / 1.99e-08 | 1.34e-07 / 40568 | 0 / 0 | - / 0 | 0 / 0 / 0 | 3.5x / 11.3x |  |
| flt_HP_LQ_rolloff1_saw | 1.002 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 43503 | 1.79e-07 / 2.90e-08 | 1.49e-07 / 43503 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 16.2x |  |
| flt_LP_HQ_rolloff2_noise | 0.387 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 41177 | 1.19e-07 / 1.74e-08 | 1.19e-07 / 41177 | 0 / 0 | - / 0 | 0 / 0 / 0 | 2.2x / 7.0x |  |
| flt_HP_LQ_rolloff2_saw | 1.002 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 43605 | 1.49e-07 / 2.86e-08 | 2.38e-07 / 43605 | 0 / 0 | - / 0 | 0 / 0 / 0 | 3.7x / 10.9x |  |
| flt_LP_HQ_rolloff3_noise | 0.341 | 0 / 0 / 0 **bit-identical** | 1.04e-07 / 41695 | 1.19e-07 / 1.55e-08 | 1.04e-07 / 41695 | 0 / 0 | - / 0 | 0 / 0 / 0 | 1.6x / 5.3x |  |
| flt_HP_LQ_rolloff3_saw | 1.001 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 43685 | 1.79e-07 / 2.81e-08 | 2.38e-07 / 43685 | 0 / 0 | - / 0 | 0 / 0 / 0 | 3.0x / 8.2x |  |
| flt_mono_HQmono_BP | 0.908 | 0 / 0 / 0 **bit-identical** | 2.98e-07 / 35668 | 4.17e-07 / 8.38e-08 | 2.98e-07 / 35668 | 0 / 0 | - / 0 | 0 / 0 / 0 | 10.9x / 29.1x |  |
| flt_mono_LQmono_Notch | 0.761 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 20124 | 1.19e-07 / 1.75e-08 | 1.19e-07 / 20124 | 0 / 0 | - / 0 | 0 / 0 / 0 | 18.6x / 40.7x |  |
| flt_exp_freq | 0.751 | 0 / 0 / 0 **bit-identical** | 1.49e-07 / 35789 | 1.49e-07 / 1.87e-08 | 1.49e-07 / 35789 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.8x / 14.7x |  |
| flt_mix128_vol200 | 0.621 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 33537 | 1.79e-07 / 2.45e-08 | 2.38e-07 / 33537 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.3x / 16.4x |  |
| flt_mix0_vol100 | 0.195 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | - / 0 | 0 / 0 / 0 | 37.0x / 60.2x |  |
| flt_response_glide | 1.457 | 0 / 0 / 0 **bit-identical** | 1.19e-06 / 27449 | 1.67e-06 / 1.70e-07 | 1.19e-06 / 27449 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.9x / 16.2x |  |
| flt_response0_nomove | 0.358 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 33065 | 7.45e-08 / 8.44e-09 | 5.96e-08 / 33065 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.1x / 18.0x |  |
| flt_impulse | 1.376 | 0 / 0 / 0 **bit-identical** | 1.07e-06 / 43356 | 9.54e-07 / 2.31e-07 | 1.07e-06 / 43356 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.0x / 17.4x |  |
| flt_cutoff0_LP_decay | 0.492 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 2090 | 2.09e-07 / 1.47e-08 | 5.96e-08 / 2090 | 0 / 0 | - / 0 | 0 / 0 / 0 | 17.6x / 30.2x |  |
| flt_cutoff0_BP_decay | 0.642 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 16820 | 8.94e-08 / 6.32e-09 | 1.19e-07 / 16820 | 0 / 0 | - / 0 | 0 / 0 / 0 | 17.2x / 27.2x |  |
| flt_lfo_sin_hz002 | 1.337 | 0 / 0 / 0 **bit-identical** | 4.77e-07 / 32516 | 6.26e-07 / 7.01e-08 | 4.77e-07 / 32516 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.6x / 16.9x |  |
| flt_lfo_saw_hz002 | 1.188 | 0 / 0 / 0 **bit-identical** | 2.83e-07 / 33853 | 3.58e-07 / 2.78e-08 | 2.83e-07 / 33853 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.6x / 17.5x |  |
| flt_lfo_saw2_hz002 | 1.250 | 0 / 0 / 0 **bit-identical** | 4.77e-07 / 34129 | 5.36e-07 / 4.19e-08 | 4.77e-07 / 34129 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.1x / 17.9x |  |
| flt_lfo_square_hz002 | 1.216 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 34494 | 1.07e-06 / 1.46e-07 | 2.38e-07 / 34494 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 18.6x |  |
| flt_lfo_random_hz002 | 1.186 | 0 / 0 / 0 **bit-identical** | 3.58e-07 / 33061 | 8.94e-07 / 8.79e-08 | 3.58e-07 / 33061 | 0 / 0 | - / 44099 | 1.92e+00 / 2.42e-01 / 44099 | 6.4x / 17.9x |  |
| flt_lfo_unit_hz002 | 0.845 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 29017 | 2.38e-07 / 3.15e-08 | 2.38e-07 / 29017 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 17.9x |  |
| flt_lfo_unit_ms | 0.923 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 34557 | 1.19e-07 / 2.14e-08 | 1.79e-07 / 34557 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.2x / 18.1x |  |
| flt_lfo_unit_hz | 0.957 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 33901 | 2.38e-07 / 2.41e-08 | 2.38e-07 / 33901 | 0 / 0 | - / 0 | 0 / 0 / 0 | 5.8x / 18.2x |  |
| flt_lfo_unit_tick | 0.983 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 33656 | 1.79e-07 / 2.59e-08 | 1.79e-07 / 33656 | 0 / 0 | - / 0 | 0 / 0 / 0 | 4.9x / 18.5x |  |
| flt_lfo_unit_line | 0.912 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 33254 | 1.79e-07 / 2.45e-08 | 2.38e-07 / 33254 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.5x / 18.6x |  |
| flt_lfo_unit_line2 | 0.932 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 34445 | 1.79e-07 / 2.43e-08 | 2.38e-07 / 34445 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 19.0x |  |
| flt_lfo_unit_line3 | 0.955 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 34003 | 1.79e-07 / 2.41e-08 | 2.38e-07 / 34003 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.4x / 16.9x |  |
| flt_LP_HQ_48k_lfo_line | 1.079 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 28551 | 3.58e-07 / 2.70e-08 | 2.38e-07 / 28551 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.0x / 16.1x |  |
| flt_BP_LQ_96k_rolloff2 | 0.159 | 0 / 0 / 0 **bit-identical** | 4.47e-08 / 42133 | 3.73e-08 / 5.25e-09 | 4.47e-08 / 42133 | 0 / 0 | - / 0 | 0 / 0 / 0 | 1.9x / 4.8x |  |
| flt_lfo_setphase_change | 0.498 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 12839 | 3.28e-07 / 2.88e-08 | 1.19e-07 / 12839 | 0 / 0 | - / 0 | 0 / 0 / 0 | 6.6x / 19.0x |  |

## Distortion

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| dis_clip_p64_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.30e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 43.7x / 81.6x |  |
| dis_clip_p200_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 8.81e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 42.9x / 77.6x |  |
| dis_clip_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 47.8x / 80.5x |  |
| dis_clip_p128_noise15 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 47.9x / 80.4x |  |
| dis_foldback_p64_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.58e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 31.9x / 68.4x |  |
| dis_foldback_p200_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.81e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 28.0x / 59.6x |  |
| dis_foldback_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 28.8x / 57.8x |  |
| dis_foldback_p128_noise15 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 37.2x / 65.1x |  |
| dis_foldback2_p64_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.79e-07 / 7.74e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 32.3x / 54.3x |  |
| dis_foldback2_p200_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 8.34e-07 / 3.48e-07 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 29.1x / 55.8x |  |
| dis_foldback2_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 31.9x / 55.2x |  |
| dis_foldback2_p128_noise15 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 34.8x / 57.9x |  |
| dis_foldback3_p64_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.79e-07 / 8.47e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 24.4x / 50.9x |  |
| dis_foldback3_p200_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 8.34e-07 / 3.54e-07 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 23.7x / 46.3x |  |
| dis_foldback3_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.05e-05 / 3.05e-06 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 24.6x / 44.9x |  |
| dis_foldback3_p128_noise15 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 3.85e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 25.3x / 49.4x |  |
| dis_overflow_p64_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.79e-07 / 8.47e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 22.8x / 50.2x |  |
| dis_overflow_p200_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 8.34e-07 / 3.54e-07 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 23.0x / 50.9x |  |
| dis_overflow_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.05e-05 / 3.05e-06 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.0x / 50.9x |  |
| dis_overflow_p128_noise15 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 3.85e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 24.4x / 49.9x |  |
| dis_overflow2_p64_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.05e-05 / 1.83e-06 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 25.9x / 57.2x |  |
| dis_overflow2_p200_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.05e-05 / 2.91e-06 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 29.5x / 58.1x |  |
| dis_overflow2_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.05e-05 / 3.11e-06 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 32.5x / 57.5x |  |
| dis_overflow2_p128_noise15 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.05e-05 / 1.01e-06 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.8x / 57.9x |  |
| dis_satfold_p64_sweep2 | 1.299 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.38e-07 / 6.39e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.1x / 51.4x |  |
| dis_satfold_p200_sweep2 | 1.010 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.13e-07 / 7.30e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 15.1x / 51.9x |  |
| dis_satfold_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.58e-07 / 8.71e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 17.5x / 54.3x |  |
| dis_satfold_p128_noise15 | 1.076 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.38e-07 / 4.05e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 15.4x / 50.0x |  |
| dis_satfold_sin_p64_sweep2 | 1.727 | 1.19e-07 / 1.94e-09 / 151  | 1.19e-07 / 2660 | 1.19e-07 / 4.94e-08 | 1.19e-07 / 2660 | 1.19e-07 / 2660 | 2660 / 0 | 1.19e-07 / 1.92e-08 / 2660 | 24.2x / 60.4x | sinf(): glibc scalar vs libmvec vector sinf |
| dis_satfold_sin_p200_sweep2 | 1.156 | 1.19e-07 / 3.57e-09 / 382  | 2.38e-07 / 8002 | 1.19e-07 / 4.32e-08 | 2.38e-07 / 8022 | 2.38e-07 / 8002 | 8022 / 0 | 2.38e-07 / 3.36e-08 / 8002 | 24.2x / 68.5x | sinf(): glibc scalar vs libmvec vector sinf |
| dis_satfold_sin_p256_sweep2 | 1.000 | 5.96e-08 / 3.50e-09 / 587  | 1.19e-07 / 17116 | 5.96e-08 / 3.50e-09 | 1.19e-07 / 17133 | 1.19e-07 / 17116 | 17133 / 0 | 1.19e-07 / 2.76e-08 / 17116 | 29.1x / 62.0x | sinf(): glibc scalar vs libmvec vector sinf |
| dis_satfold_sin_p128_noise15 | 1.249 | 1.19e-07 / 3.44e-09 / 590  | 1.19e-07 / 3959 | 1.19e-07 / 2.93e-08 | 1.19e-07 / 3956 | 1.19e-07 / 3959 | 3956 / 0 | 1.19e-07 / 1.86e-08 / 3959 | 22.5x / 68.0x | sinf(): glibc scalar vs libmvec vector sinf |
| dis_sat3_p64_sweep2 | 1.750 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.44e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 19.1x / 55.9x |  |
| dis_sat3_p200_sweep2 | 1.219 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.49e-07 / 4.05e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 21.9x / 56.1x |  |
| dis_sat3_p256_sweep2 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.94e-07 / 1.98e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 25.7x / 54.9x |  |
| dis_sat3_p128_noise15 | 1.250 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 9.50e-08 / 2.52e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 18.6x / 53.0x |  |
| dis_sat4_p64_sweep2 | 1.743 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 10116 | 1.19e-07 / 5.00e-08 | 1.19e-07 / 10116 | 1.19e-07 / 10116 | 10116 / 0 | 1.19e-07 / 3.14e-08 / 10116 | 17.4x / 50.0x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_sat4_p200_sweep2 | 1.195 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 26828 | 1.19e-07 / 4.93e-08 | 2.38e-07 / 26828 | 2.38e-07 / 26828 | 26828 / 0 | 2.38e-07 / 6.13e-08 / 26828 | 16.4x / 52.2x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_sat4_p256_sweep2 | 0.970 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 36241 | 1.19e-07 / 3.47e-08 | 2.38e-07 / 36241 | 2.38e-07 / 36241 | 36241 / 0 | 2.38e-07 / 5.52e-08 / 36241 | 18.1x / 52.6x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_sat4_p128_noise15 | 1.224 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 20415 | 1.19e-07 / 3.20e-08 | 1.19e-07 / 20415 | 1.19e-07 / 20415 | 20415 / 0 | 1.19e-07 / 3.63e-08 / 20415 | 16.1x / 53.4x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_sat5_p64_sweep2 | 1.722 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 7040 | 1.19e-07 / 5.23e-08 | 1.19e-07 / 7040 | 1.19e-07 / 7040 | 7040 / 0 | 1.19e-07 / 2.49e-08 / 7040 | 18.3x / 58.9x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_sat5_p200_sweep2 | 1.132 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 18190 | 1.19e-07 / 4.57e-08 | 2.38e-07 / 18190 | 2.38e-07 / 18190 | 18190 / 0 | 2.38e-07 / 4.46e-08 / 18190 | 19.6x / 55.7x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_sat5_p256_sweep2 | 0.889 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 29486 | 5.96e-08 / 2.56e-08 | 1.79e-07 / 29486 | 1.79e-07 / 29486 | 29486 / 0 | 1.79e-07 / 4.04e-08 / 29486 | 23.7x / 55.7x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_sat5_p128_noise15 | 1.179 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 15558 | 1.19e-07 / 3.03e-08 | 1.19e-07 / 15558 | 1.19e-07 / 15558 | 15558 / 0 | 1.19e-07 / 2.83e-08 / 15558 | 22.6x / 56.0x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_bits1_sweep09 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 49.8x / 69.6x |  |
| dis_bits4_sweep09 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 60.7x / 83.9x |  |
| dis_bits8_sweep09 | 0.906 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 63.3x / 80.9x |  |
| dis_bits12_sweep09 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 62.2x / 81.8x |  |
| dis_freq100_sweep09 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 83.8x / 112.8x |  |
| dis_freq2999_sweep09 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 80.5x / 109.4x |  |
| dis_freq11025_sweep09 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 78.4x / 110.3x |  |
| dis_freq22050_sweep09 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 76.3x / 106.8x |  |
| dis_freq44098_sweep09 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 76.9x / 111.9x |  |
| dis_freq0_saw | 0.500 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 78.6x / 115.3x |  |
| dis_bits6_freq8000_fold_p180 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 23.1x / 39.7x |  |
| dis_noise32_saw | 0.562 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 2831 | 5.96e-08 / 4.21e-09 | 5.96e-08 / 2831 | 0 / 0 | 44095 / 44095 | 1.23e-01 / 2.94e-02 / 44095 | 21.9x / 46.5x | official binary seeds the noise from the wall clock: not reproducible |
| dis_noise256_saw | 0.997 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 19805 | 5.96e-08 / 1.20e-08 | 5.96e-08 / 19805 | 0 / 0 | 44095 / 44095 | 9.73e-01 / 2.36e-01 / 44095 | 23.9x / 40.6x | official binary seeds the noise from the wall clock: not reproducible |
| dis_noise100_clip_p100_vol200 | 2.173 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 2523 | 2.38e-07 / 3.10e-08 | 2.38e-07 / 2523 | 0 / 0 | 44100 / 44100 | 1.22e+00 / 4.65e-01 / 44100 | 17.3x / 33.2x | official binary seeds the noise from the wall clock: not reproducible |
| dis_vol0_sat3_p150 | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 85.9x / 124.8x |  |
| dis_vol64_sat3_p150 | 0.707 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.52e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 19.8x / 50.5x |  |
| dis_vol256_sat3_p150 | 2.828 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.38e-07 / 1.01e-07 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 19.3x / 51.4x |  |
| dis_tiny_sat5_p256 | 0.000 | 0 / 0 / 0 **bit-identical** | 1.79e-43 / 44074 | 4.70e-38 / 4.30e-39 | 1.79e-43 / 44074 | 1.79e-43 / 44074 | 44074 / 0 | 1.79e-43 / 1.07e-43 / 44074 | 25.3x / 48.7x | official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific) |
| dis_changes | 1.000 | 0 / 0 / 0 **bit-identical** | 5.96e-08 / 1080 | 5.10e-06 / 1.37e-06 | 5.96e-08 / 1080 | 0 / 0 | 8814 / 8814 | 4.10e-01 / 4.21e-02 / 8814 | 19.6x / 33.5x | official binary seeds the noise from the wall clock: not reproducible |
| dis_48k_overflow2_freq6000 | 1.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.05e-05 / 5.03e-07 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 24.8x / 46.3x |  |
| dis_96k_sat4_noise_bits10 | 1.104 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 32025 | 1.19e-07 / 3.29e-08 | 2.38e-07 / 32025 | 2.38e-07 / 30623 | 44100 / 44100 | 4.18e-01 / 1.59e-01 / 44100 | 5.0x / 11.4x | official binary seeds the noise from the wall clock: not reproducible |

## Reverb

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| rev_default_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.86e-09 / 3.71e-10 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 2.0x / 6.7x |  |
| rev_default_burst | 0.627 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 42075 | 1.79e-07 / 6.45e-08 | 1.79e-07 / 42075 | 0 / 0 | 42075 / 0 | 0 / 0 / 0 | 2.0x / 6.8x |  |
| rev_default_sweep09 | 1.342 | 0 / 0 / 0 **bit-identical** | 6.56e-07 / 41249 | 7.15e-07 / 2.10e-07 | 6.56e-07 / 41249 | 0 / 0 | 41249 / 0 | 0 / 0 / 0 | 2.0x / 6.9x |  |
| rev_default_noise | 0.708 | 0 / 0 / 0 **bit-identical** | 3.58e-07 / 41835 | 4.17e-07 / 1.41e-07 | 3.58e-07 / 41835 | 0 / 0 | 41835 / 0 | 0 / 0 / 0 | 2.0x / 6.9x |  |
| rev_HQ_ap0_burst | 0.878 | 0 / 0 / 0 **bit-identical** | 1.06e-06 / 42952 | 1.10e-06 / 7.02e-07 | 1.06e-06 / 42952 | 0 / 0 | 42952 / 0 | 0 / 0 / 0 | 2.4x / 9.0x |  |
| rev_HQ_ap1_burst | 0.896 | 0 / 0 / 0 **bit-identical** | 5.14e-07 / 42749 | 5.07e-07 / 1.93e-07 | 5.14e-07 / 42749 | 0 / 0 | 42749 / 0 | 0 / 0 / 0 | 2.0x / 6.5x |  |
| rev_HQ_ap2_burst | 0.786 | 0 / 0 / 0 **bit-identical** | 1.03e-06 / 42544 | 1.09e-06 / 6.74e-07 | 1.03e-06 / 42544 | 1.19e-07 / 34149 | 42557 / 34149 | 0 / 0 / 0 | 2.0x / 6.7x |  |
| rev_HQmono_ap0_burst | 0.882 | 0 / 0 / 0 **bit-identical** | 8.94e-07 / 42860 | 8.46e-07 / 4.41e-07 | 8.94e-07 / 42860 | 0 / 0 | 42860 / 0 | 0 / 0 / 0 | 5.0x / 15.7x |  |
| rev_HQmono_ap1_burst | 1.166 | 0 / 0 / 0 **bit-identical** | 6.56e-07 / 41101 | 5.36e-07 / 1.71e-07 | 6.56e-07 / 41101 | 0 / 0 | 41101 / 0 | 0 / 0 / 0 | 4.1x / 13.6x |  |
| rev_HQmono_ap2_burst | 0.943 | 0 / 0 / 0 **bit-identical** | 9.91e-07 / 41922 | 8.42e-07 / 4.23e-07 | 9.91e-07 / 41922 | 1.19e-07 / 25283 | 41891 / 25283 | 0 / 0 / 0 | 3.9x / 13.1x |  |
| rev_LQ_ap0_burst | 1.038 | 0 / 0 / 0 **bit-identical** | 1.21e-06 / 42959 | 1.30e-06 / 7.17e-07 | 1.21e-06 / 42959 | 0 / 0 | 42959 / 0 | 0 / 0 / 0 | 4.6x / 16.9x |  |
| rev_LQ_ap1_burst | 0.833 | 0 / 0 / 0 **bit-identical** | 4.00e-07 / 42705 | 4.15e-07 / 1.82e-07 | 4.00e-07 / 42705 | 0 / 0 | 42705 / 0 | 0 / 0 / 0 | 3.7x / 12.7x |  |
| rev_LQ_ap2_burst | 1.018 | 0 / 0 / 0 **bit-identical** | 1.21e-06 / 42877 | 1.24e-06 / 7.02e-07 | 1.21e-06 / 42877 | 0 / 0 | 42877 / 0 | 0 / 0 / 0 | 3.8x / 12.4x |  |
| rev_LQmono_ap0_burst | 1.059 | 0 / 0 / 0 **bit-identical** | 1.07e-06 / 42731 | 1.00e-06 / 4.58e-07 | 1.07e-06 / 42731 | 0 / 0 | 42731 / 0 | 0 / 0 / 0 | 8.4x / 32.1x |  |
| rev_LQmono_ap1_burst | 0.887 | 0 / 0 / 0 **bit-identical** | 4.17e-07 / 41210 | 4.40e-07 / 1.34e-07 | 4.17e-07 / 41210 | 0 / 0 | 41210 / 0 | 0 / 0 / 0 | 7.5x / 24.8x |  |
| rev_LQmono_ap2_burst | 1.152 | 0 / 0 / 0 **bit-identical** | 1.13e-06 / 42302 | 1.01e-06 / 4.47e-07 | 1.13e-06 / 42302 | 0 / 0 | 42302 / 0 | 0 / 0 / 0 | 7.6x / 24.1x |  |
| rev_room0_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.42e-08 / 5.90e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 2.1x / 6.9x |  |
| rev_room1_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.42e-08 / 5.90e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 1.9x / 6.7x |  |
| rev_room64_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 7.45e-09 / 1.09e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 2.0x / 6.8x |  |
| rev_room128_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 7.45e-09 / 9.07e-10 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 2.3x / 6.6x |  |
| rev_seed1_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.12e-08 / 1.45e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 2.0x / 6.7x |  |
| rev_seed12345_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.12e-08 / 1.42e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 2.1x / 6.7x |  |
| rev_seed32768_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.49e-08 / 1.42e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 2.2x / 6.7x |  |
| rev_freeze_burst | 0.962 | 0 / 0 / 0 **bit-identical** | 6.26e-07 / 42616 | 6.41e-07 / 2.10e-07 | 6.26e-07 / 42616 | 0 / 0 | 42616 / 0 | 0 / 0 / 0 | 2.4x / 6.5x |  |
| rev_freeze_toggle | 0.829 | 0 / 0 / 0 **bit-identical** | 5.36e-07 / 42658 | 5.90e-07 / 1.97e-07 | 5.36e-07 / 42658 | 0 / 0 | 42658 / 0 | 0 / 0 / 0 | 2.2x / 6.8x |  |
| rev_damp0_burst | 0.632 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 42096 | 1.79e-07 / 6.47e-08 | 1.79e-07 / 42096 | 0 / 0 | 42096 / 0 | 0 / 0 / 0 | 2.0x / 6.9x |  |
| rev_damp256_burst | 0.582 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 41940 | 1.34e-07 / 5.84e-08 | 1.19e-07 / 41940 | 0 / 0 | 41940 / 0 | 0 / 0 / 0 | 1.9x / 6.4x |  |
| rev_fb0_burst | 0.599 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 41978 | 1.49e-07 / 2.57e-08 | 1.19e-07 / 41978 | 0 / 0 | 41978 / 0 | 0 / 0 / 0 | 2.0x / 6.7x |  |
| rev_fb128_damp200_burst | 0.594 | 0 / 0 / 0 **bit-identical** | 1.19e-07 / 42019 | 1.49e-07 / 3.13e-08 | 1.19e-07 / 42019 | 0 / 0 | 42019 / 0 | 0 / 0 / 0 | 2.0x / 6.8x |  |
| rev_width0_burst | 0.547 | 0 / 0 / 0 **bit-identical** | 1.42e-07 / 41352 | 1.49e-07 / 6.13e-08 | 1.42e-07 / 41352 | 0 / 0 | 41352 / 0 | 0 / 0 / 0 | 2.0x / 7.0x |  |
| rev_width100_burst | 0.554 | 0 / 0 / 0 **bit-identical** | 1.79e-07 / 41467 | 1.79e-07 / 6.19e-08 | 1.79e-07 / 41467 | 0 / 0 | 41467 / 0 | 0 / 0 / 0 | 2.0x / 6.7x |  |
| rev_dry0_wet256_burst | 1.134 | 0 / 0 / 0 **bit-identical** | 1.09e-06 / 42952 | 1.07e-06 / 4.12e-07 | 1.09e-06 / 42952 | 0 / 0 | 42952 / 0 | 0 / 0 / 0 | 2.1x / 6.7x |  |
| rev_dry100_burst | 0.461 | 0 / 0 / 0 **bit-identical** | 3.43e-07 / 42831 | 3.39e-07 / 1.29e-07 | 3.43e-07 / 42831 | 0 / 0 | 42831 / 0 | 0 / 0 / 0 | 2.0x / 6.9x |  |
| rev_tiny_input | 0.000 | 0 / 0 / 0 **bit-identical** | 2.07e-37 / 42890 | 2.02e-37 / 4.79e-38 | 2.07e-37 / 42890 | 0 / 0 | 42890 / 0 | 0 / 0 / 0 | 2.1x / 7.1x |  |
| rev_48k_room40_seed7 | 0.942 | 0 / 0 / 0 **bit-identical** | 5.96e-07 / 41019 | 7.19e-07 / 2.04e-07 | 5.96e-07 / 41019 | 0 / 0 | 41019 / 0 | 0 / 0 / 0 | 1.9x / 6.0x |  |
| rev_96k_LQ_improved | 0.774 | 0 / 0 / 0 **bit-identical** | 8.87e-07 / 39177 | 6.56e-07 / 2.48e-07 | 8.87e-07 / 39177 | 0 / 0 | 39177 / 0 | 0 / 0 / 0 | 1.6x / 5.3x |  |
| rev_96k_room128_seed32768 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.73e-09 / 3.68e-10 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 0.9x / 2.6x |  |
| rev_changes | 1.190 | 0 / 0 / 0 **bit-identical** | 2.21e-06 / 42768 | 1.94e-06 / 6.41e-07 | 2.21e-06 / 42768 | 1.19e-07 / 3100 | 42770 / 3100 | 0 / 0 / 0 | 2.6x / 8.2x |  |

## DrumSynth

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| drm_C_oct0-9 | 1.384 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 50.4x / 54.8x |  |
| drm_Cs_oct0-9 | 1.217 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 47.0x / 67.2x |  |
| drm_D_oct0-9 | 1.339 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 47.7x / 65.2x |  |
| drm_Ds_oct0-9 | 1.423 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 44.2x / 57.0x |  |
| drm_E_oct0-9 | 1.122 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.8x / 39.8x |  |
| drm_F_oct0-9 | 1.034 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 22.8x / 33.5x |  |
| drm_Fs_oct0-9 | 1.189 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 67.3x / 90.8x |  |
| drm_G_oct0-9 | 0.728 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 16.3x / 19.7x |  |
| drm_Gs_oct0-9 | 2.292 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 16.6x / 18.7x |  |
| drm_A_oct0-9 | 0.530 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 16.3x / 19.6x |  |
| drm_As_oct0-9 | 0.856 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 17.4x / 20.5x |  |
| drm_B_oct0-9 | 0.935 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 17.0x / 19.7x |  |
| drm_groove_poly4 | 1.038 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 12.0x / 17.2x |  |
| drm_groove_poly1_steal | 0.917 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 43.9x / 57.1x |  |
| drm_groove_poly8_vel | 1.079 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 6.9x / 10.7x |  |
| drm_same_note_retrigger | 0.515 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 15.3x / 19.8x |  |
| drm_tone_len_power | 1.192 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 12.1x / 17.4x |  |
| drm_pans_vol | 1.501 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 1.08e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 11.0x / 17.7x |  |
| drm_ctl_changes_smoothing | 2.050 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.04e-06 / 5.32e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 6.2x / 10.8x |  |
| drm_vol0_silence | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.4x / 36.5x |  |
| drm_48k_groove | 1.077 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 4499 | 3.87e-07 / 1.32e-08 | 2.38e-07 / 4499 | 0 / 0 | 4499 / 0 | 0 / 0 / 0 | 4.4x / 9.0x |  |
| drm_96k_groove | 1.393 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 5488 | 3.58e-07 / 1.99e-08 | 2.38e-07 / 5488 | 0 / 0 | 5488 / 0 | 0 / 0 / 0 | 2.4x / 5.4x |  |
| drm_22050_snares | 0.536 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 41424 / 41424 | 7.92e-01 / 1.23e-01 / 41424 | 16.0x / 26.8x | official sunvox.so renders rates < 44100 exactly as at 44100 (library-level, not the module): not comparable |
| drm_48k_changes | 1.904 | 0 / 0 / 0 **bit-identical** | 4.77e-07 / 13985 | 7.15e-07 / 3.54e-08 | 4.77e-07 / 13985 | 0 / 0 | 13985 / 0 | 0 / 0 / 0 | 3.4x / 7.6x |  |

## SpectraVoice

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| spv_default_melody | 1.032 | 0 / 0 / 0 **bit-identical** | 8.03e-05 / 33890 | 5.14e-05 / 2.91e-06 | 8.03e-05 / 33890 | 5.72e-05 / 24935 | 28995 / 24935 | 0 / 0 / 0 | 7.1x / 9.7x |  |
| spv_mode_HQ_h3 | 0.858 | 0 / 0 / 0 **bit-identical** | 4.69e-05 / 26709 | 2.52e-05 / 2.05e-06 | 4.69e-05 / 26709 | 3.79e-05 / 17805 | 19944 / 17805 | 0 / 0 / 0 | 11.1x / 18.8x |  |
| spv_mode_HQmono_h3 | 0.809 | 0 / 0 / 0 **bit-identical** | 4.69e-05 / 17491 | 2.52e-05 / 2.02e-06 | 4.69e-05 / 17491 | 3.79e-05 / 10257 | 12001 / 10257 | 0 / 0 / 0 | 21.9x / 37.6x |  |
| spv_mode_LQ_h3 | 0.921 | 0 / 0 / 0 **bit-identical** | 4.66e-05 / 26794 | 2.52e-05 / 2.04e-06 | 4.66e-05 / 26794 | 4.01e-05 / 17793 | 20074 / 17793 | 0 / 0 / 0 | 12.8x / 25.1x |  |
| spv_mode_LQmono_h3 | 0.828 | 0 / 0 / 0 **bit-identical** | 4.33e-05 / 17651 | 2.52e-05 / 1.99e-06 | 4.33e-05 / 17651 | 4.01e-05 / 10271 | 12057 / 10271 | 0 / 0 / 0 | 25.7x / 45.3x |  |
| spv_mode_HQspline_h3 | 0.888 | 0 / 0 / 0 **bit-identical** | 6.07e-05 / 30884 | 4.58e-05 / 2.76e-06 | 6.07e-05 / 30884 | 6.37e-05 / 22549 | 24844 / 22549 | 0 / 0 / 0 | 6.6x / 9.1x |  |
| spv_type0_hsin | 0.766 | 0 / 0 / 0 **bit-identical** | 6.30e-05 / 30142 | 4.58e-05 / 2.82e-06 | 6.30e-05 / 30142 | 5.33e-05 / 19247 | 22476 / 19247 | 0 / 0 / 0 | 7.1x / 9.9x |  |
| spv_type1_rect | 0.833 | 0 / 0 / 0 **bit-identical** | 6.30e-05 / 28325 | 4.58e-05 / 2.66e-06 | 6.30e-05 / 28325 | 5.86e-05 / 20430 | 23431 / 20430 | 0 / 0 / 0 | 7.1x / 9.6x |  |
| spv_type2_org1 | 0.940 | 0 / 0 / 0 **bit-identical** | 6.22e-05 / 32455 | 4.58e-05 / 2.70e-06 | 6.22e-05 / 32455 | 5.77e-05 / 24448 | 25163 / 24448 | 0 / 0 / 0 | 7.3x / 9.7x |  |
| spv_type3_org2 | 0.734 | 0 / 0 / 0 **bit-identical** | 6.43e-05 / 26856 | 4.58e-05 / 2.56e-06 | 6.43e-05 / 26856 | 5.01e-05 / 17041 | 21373 / 17041 | 0 / 0 / 0 | 7.3x / 10.2x |  |
| spv_type4_org3 | 0.942 | 0 / 0 / 0 **bit-identical** | 6.96e-05 / 29574 | 4.58e-05 / 2.61e-06 | 6.96e-05 / 29574 | 5.06e-05 / 20736 | 24104 / 20736 | 0 / 0 / 0 | 7.5x / 9.9x |  |
| spv_type5_org4 | 0.759 | 0 / 0 / 0 **bit-identical** | 7.67e-05 / 27429 | 4.65e-05 / 2.30e-06 | 7.67e-05 / 27429 | 5.77e-05 / 18602 | 22829 / 18602 | 0 / 0 / 0 | 7.4x / 9.3x |  |
| spv_type6_sin | 0.845 | 0 / 0 / 0 **bit-identical** | 6.88e-05 / 28855 | 4.58e-05 / 2.49e-06 | 6.88e-05 / 28855 | 5.47e-05 / 19950 | 23292 / 19950 | 0 / 0 / 0 | 7.2x / 9.7x |  |
| spv_type7_random | 0.860 | 0 / 0 / 0 **bit-identical** | 5.66e-05 / 28138 | 5.20e-05 / 2.38e-06 | 5.66e-05 / 28138 | 4.94e-05 / 15238 | 24256 / 15238 | 0 / 0 / 0 | 7.2x / 9.8x |  |
| spv_type8_tri1 | 0.869 | 0 / 0 / 0 **bit-identical** | 6.26e-05 / 29738 | 4.58e-05 / 2.20e-06 | 6.26e-05 / 29738 | 5.76e-05 / 21038 | 23054 / 21038 | 0 / 0 / 0 | 7.2x / 10.2x |  |
| spv_type9_tri2 | 0.969 | 0 / 0 / 0 **bit-identical** | 6.75e-05 / 30587 | 4.58e-05 / 2.63e-06 | 6.75e-05 / 30587 | 5.76e-05 / 22072 | 25331 / 22072 | 0 / 0 / 0 | 6.8x / 10.0x |  |
| spv_type10_ot1 | 0.980 | 0 / 0 / 0 **bit-identical** | 6.59e-05 / 29259 | 4.19e-05 / 2.59e-06 | 6.59e-05 / 29259 | 5.77e-05 / 19897 | 22997 / 19897 | 0 / 0 / 0 | 6.3x / 8.0x |  |
| spv_type11_ot2 | 0.901 | 0 / 0 / 0 **bit-identical** | 6.27e-05 / 34832 | 4.58e-05 / 2.60e-06 | 6.27e-05 / 34832 | 5.77e-05 / 23725 | 29190 / 23725 | 0 / 0 / 0 | 6.9x / 9.0x |  |
| spv_type12_ot3 | 0.804 | 0 / 0 / 0 **bit-identical** | 5.89e-05 / 28754 | 4.12e-05 / 2.44e-06 | 5.89e-05 / 28754 | 5.44e-05 / 19081 | 24644 / 19081 | 0 / 0 / 0 | 7.3x / 9.9x |  |
| spv_type13_ot4 | 0.744 | 0 / 0 / 0 **bit-identical** | 7.45e-05 / 33292 | 4.58e-05 / 2.64e-06 | 7.45e-05 / 33292 | 6.87e-05 / 20534 | 28536 / 20534 | 0 / 0 / 0 | 6.9x / 7.9x |  |
| spv_type14_ot1p | 1.008 | 0 / 0 / 0 **bit-identical** | 6.21e-05 / 32397 | 4.58e-05 / 2.67e-06 | 6.21e-05 / 32397 | 5.39e-05 / 19284 | 27538 / 19284 | 0 / 0 / 0 | 7.1x / 10.2x |  |
| spv_type15_ot2p | 0.906 | 0 / 0 / 0 **bit-identical** | 6.16e-05 / 28170 | 4.58e-05 / 2.30e-06 | 6.16e-05 / 28170 | 5.42e-05 / 19113 | 23129 / 19113 | 0 / 0 / 0 | 7.4x / 9.8x |  |
| spv_type16_ot3p | 0.788 | 0 / 0 / 0 **bit-identical** | 5.99e-05 / 27514 | 5.29e-05 / 2.62e-06 | 5.99e-05 / 27514 | 5.34e-05 / 16824 | 22647 / 16824 | 0 / 0 / 0 | 7.6x / 10.2x |  |
| spv_type17_ot4p | 0.919 | 0 / 0 / 0 **bit-identical** | 6.86e-05 / 29519 | 4.11e-05 / 2.47e-06 | 6.86e-05 / 29519 | 5.40e-05 / 20049 | 23757 / 20049 | 0 / 0 / 0 | 7.1x / 10.1x |  |
| spv_type18_metal | 0.904 | 0 / 0 / 0 **bit-identical** | 6.28e-05 / 32664 | 4.58e-05 / 2.75e-06 | 6.28e-05 / 32664 | 5.77e-05 / 21036 | 27153 / 21036 | 0 / 0 / 0 | 7.5x / 10.0x |  |
| spv_res0_4096_h3 | 0.747 | 0 / 0 / 0 **bit-identical** | 5.56e-05 / 20486 | 4.07e-05 / 1.83e-06 | 5.56e-05 / 20486 | 5.52e-05 / 13613 | 15238 / 13613 | 0 / 0 / 0 | 7.2x / 9.9x |  |
| spv_res1_8192_h3 | 0.956 | 0 / 0 / 0 **bit-identical** | 6.79e-05 / 35131 | 4.62e-05 / 3.01e-06 | 6.79e-05 / 35131 | 6.16e-05 / 24993 | 28516 / 24993 | 0 / 0 / 0 | 7.3x / 9.8x |  |
| spv_res2_16384_h3 | 0.943 | 0 / 0 / 0 **bit-identical** | 8.14e-05 / 32220 | 4.58e-05 / 3.18e-06 | 8.14e-05 / 32220 | 5.77e-05 / 23432 | 29202 / 23432 | 0 / 0 / 0 | 7.1x / 9.9x |  |
| spv_res3_32768_h3 | 0.925 | 0 / 0 / 0 **bit-identical** | 1.73e-04 / 43792 | 4.58e-05 / 3.12e-06 | 1.73e-04 / 43792 | 8.37e-05 / 41790 | 43492 / 41790 | 0 / 0 / 0 | 7.5x / 9.0x |  |
| spv_res4_65536_h3 | 0.707 | 0 / 0 / 0 **bit-identical** | 1.11e-04 / 43435 | 4.58e-05 / 2.98e-06 | 1.11e-04 / 43435 | 7.81e-05 / 40300 | 42265 / 40300 | 0 / 0 / 0 | 7.0x / 10.1x |  |
| spv_res5_131072_h3 | 0.754 | 0 / 0 / 0 **bit-identical** | 1.33e-04 / 43232 | 4.58e-05 / 3.31e-06 | 1.33e-04 / 43232 | 8.63e-05 / 38883 | 42371 / 38883 | 0 / 0 / 0 | 7.5x / 10.1x |  |
| spv_correct_fft_h3 | 1.131 | 0 / 0 / 0 **bit-identical** | 5.43e-05 / 29040 | 4.58e-05 / 2.23e-06 | 5.43e-05 / 29040 | 5.34e-05 / 17528 | 21585 / 17528 | 0 / 0 / 0 | 6.6x / 9.9x |  |
| spv_correct_fft_metal_res3 | 0.663 | 0 / 0 / 0 **bit-identical** | 1.09e-04 / 41668 | 4.58e-05 / 1.76e-06 | 1.09e-04 / 41668 | 8.03e-05 / 36872 | 38528 / 36872 | 0 / 0 / 0 | 6.8x / 10.0x |  |
| spv_16_harmonics | 0.886 | 0 / 0 / 0 **bit-identical** | 6.30e-05 / 27311 | 4.58e-05 / 2.78e-06 | 6.30e-05 / 27311 | 4.71e-05 / 18441 | 22636 / 18441 | 0 / 0 / 0 | 5.8x / 9.3x |  |
| spv_16_harmonics_res4_HQ | 0.850 | 0 / 0 / 0 **bit-identical** | 1.00e-04 / 36200 | 3.17e-05 / 2.19e-06 | 1.00e-04 / 36200 | 6.34e-05 / 35724 | 31976 / 35724 | 0 / 0 / 0 | 11.1x / 17.8x |  |
| spv_edge_freqs | 0.892 | 0 / 0 / 0 **bit-identical** | 7.22e-05 / 33456 | 4.03e-05 / 2.33e-06 | 7.22e-05 / 33456 | 6.31e-05 / 24078 | 26908 / 24078 | 0 / 0 / 0 | 7.3x / 9.6x |  |
| spv_noenv_sustain_on | 0.743 | 0 / 0 / 0 **bit-identical** | 5.77e-05 / 19483 | 4.58e-05 / 2.01e-06 | 5.77e-05 / 19483 | 5.77e-05 / 12698 | 14468 / 12698 | 0 / 0 / 0 | 20.4x / 22.5x |  |
| spv_noenv_sustain_off | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 530.2x / 502.5x |  |
| spv_env_a100_r50 | 0.458 | 0 / 0 / 0 **bit-identical** | 3.42e-05 / 26270 | 2.47e-05 / 1.19e-06 | 3.42e-05 / 26270 | 3.20e-05 / 17838 | 20094 / 17838 | 0 / 0 / 0 | 8.9x / 12.7x |  |
| spv_sustain_off_a20_r200 | 0.629 | 0 / 0 / 0 **bit-identical** | 4.89e-05 / 30434 | 4.46e-05 / 1.85e-06 | 4.89e-05 / 30434 | 4.56e-05 / 21971 | 24344 / 21971 | 0 / 0 / 0 | 6.6x / 9.5x |  |
| spv_poly1_stealing | 0.422 | 0 / 0 / 0 **bit-identical** | 4.33e-05 / 13682 | 2.97e-05 / 1.13e-06 | 4.33e-05 / 13682 | 4.33e-05 / 8219 | 9461 / 8219 | 0 / 0 / 0 | 26.0x / 32.0x |  |
| spv_poly32_dense | 0.703 | 0 / 0 / 0 **bit-identical** | 4.02e-05 / 39705 | 2.56e-05 / 1.89e-06 | 4.02e-05 / 39705 | 3.17e-05 / 37186 | 37959 / 37186 | 0 / 0 / 0 | 1.9x / 2.7x |  |
| spv_pan_vol_changes | 1.775 | 0 / 0 / 0 **bit-identical** | 1.15e-04 / 30884 | 9.16e-05 / 3.68e-06 | 1.15e-04 / 30884 | 1.17e-04 / 22549 | 24844 / 22549 | 0 / 0 / 0 | 6.4x / 9.4x |  |
| spv_extreme_pitches | 1.209 | 0 / 0 / 0 **bit-identical** | 6.10e-05 / 20844 | 4.58e-05 / 2.43e-06 | 6.10e-05 / 20844 | 6.10e-05 / 14273 | 15734 / 14273 | 0 / 0 / 0 | 12.0x / 15.2x |  |
| spv_harmonic_change_midrun | 0.846 | 0 / 0 / 0 **bit-identical** | 7.20e-05 / 31391 | 4.58e-05 / 2.75e-06 | 7.20e-05 / 31391 | 6.57e-05 / 21233 | 26064 / 21482 | 7.08e-01 / 2.42e-02 / 512 | 4.3x / 7.7x | official sunvox.so rebuilds the table in a worker thread: the switch time inside the render call is not deterministic |
| spv_48k_h3 | 0.815 | 0 / 0 / 0 **bit-identical** | 6.20e-05 / 29659 | 4.14e-05 / 2.36e-06 | 6.20e-05 / 29659 | 4.58e-05 / 21367 | 23590 / 21367 | 0 / 0 / 0 | 7.7x / 10.4x |  |
| spv_96k_spline_res2 | 1.099 | 0 / 0 / 0 **bit-identical** | 6.87e-05 / 31164 | 4.74e-05 / 3.38e-06 | 6.87e-05 / 31164 | 5.76e-05 / 21713 | 28059 / 21713 | 0 / 0 / 0 | 3.2x / 4.5x |  |
| spv_22050_h3 | 0.934 | 0 / 0 / 0 **bit-identical** | 6.28e-05 / 31214 | 4.58e-05 / 2.53e-06 | 6.28e-05 / 31214 | 6.40e-05 / 22647 | 44099 / 44099 | 1.23e+00 / 2.94e-01 / 44099 | 14.0x / 18.1x | official sunvox.so renders rates < 44100 exactly as at 44100 (library-level, not the module): not comparable |

## FM

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| fm_default_melody | 0.821 | 0 / 0 / 0 **bit-identical** | 9.61e-07 / 18349 | 1.19e-06 / 1.52e-07 | 9.61e-07 / 18349 | 0 / 0 | 18349 / 0 | 0 / 0 / 0 | 4.3x / 17.1x |  |
| fm_mode_HQ_pan60 | 0.828 | 0 / 0 / 0 **bit-identical** | 1.88e-06 / 22547 | 2.22e-06 / 2.16e-07 | 1.88e-06 / 22547 | 0 / 0 | 22547 / 0 | 0 / 0 / 0 | 4.2x / 15.0x |  |
| fm_mode_HQmono_pan60 | 0.828 | 0 / 0 / 0 **bit-identical** | 1.88e-06 / 21542 | 2.22e-06 / 2.76e-07 | 1.88e-06 / 21542 | 0 / 0 | 21542 / 0 | 0 / 0 / 0 | 4.6x / 18.4x |  |
| fm_mode_LQ_pan60 | 0.826 | 0 / 0 / 0 **bit-identical** | 1.86e-06 / 22827 | 2.02e-06 / 2.17e-07 | 1.86e-06 / 22827 | 0 / 0 | 22827 / 0 | 0 / 0 / 0 | 5.4x / 21.6x |  |
| fm_mode_LQmono_pan60 | 0.826 | 0 / 0 / 0 **bit-identical** | 1.86e-06 / 21847 | 2.02e-06 / 2.78e-07 | 1.86e-06 / 21847 | 0 / 0 | 21847 / 0 | 0 / 0 / 0 | 6.2x / 23.4x |  |
| fm_selfmod1 | 0.855 | 0 / 0 / 0 **bit-identical** | 1.86e-06 / 22734 | 5.20e-06 / 4.87e-07 | 1.86e-06 / 22734 | 0 / 0 | 22734 / 0 | 0 / 0 / 0 | 3.8x / 15.8x |  |
| fm_selfmod64 | 0.841 | 0 / 0 / 0 **bit-identical** | 1.94e-06 / 22528 | 3.34e-05 / 3.09e-06 | 1.94e-06 / 22528 | 0 / 0 | 22528 / 0 | 0 / 0 / 0 | 3.7x / 14.5x |  |
| fm_selfmod256 | 0.855 | 0 / 0 / 0 **bit-identical** | 1.95e-06 / 22210 | 1.21e-04 / 1.23e-05 | 1.95e-06 / 22210 | 0 / 0 | 22210 / 0 | 0 / 0 / 0 | 3.6x / 14.7x |  |
| fm_ratio_c0_m1 | 0.857 | 0 / 0 / 0 **bit-identical** | 1.79e-06 / 21628 | 2.32e-06 / 3.04e-07 | 1.79e-06 / 21628 | 0 / 0 | 21628 / 0 | 0 / 0 / 0 | 4.9x / 18.4x |  |
| fm_ratio_c1_m0 | 0.855 | 0 / 0 / 0 **bit-identical** | 1.86e-06 / 21119 | 2.09e-06 / 2.98e-07 | 1.86e-06 / 21119 | 0 / 0 | 21119 / 0 | 0 / 0 / 0 | 4.8x / 18.4x |  |
| fm_ratio_c2_m3 | 0.854 | 0 / 0 / 0 **bit-identical** | 1.82e-06 / 21361 | 1.99e-06 / 3.04e-07 | 1.82e-06 / 21361 | 0 / 0 | 21361 / 0 | 0 / 0 / 0 | 4.7x / 17.6x |  |
| fm_ratio_c16_m16 | 0.862 | 0 / 0 / 0 **bit-identical** | 2.15e-06 / 22282 | 2.38e-06 / 3.05e-07 | 2.15e-06 / 22282 | 0 / 0 | 22282 / 0 | 0 / 0 / 0 | 4.8x / 17.5x |  |
| fm_ratio_c1_m7 | 0.845 | 0 / 0 / 0 **bit-identical** | 1.77e-06 / 21509 | 2.23e-06 / 3.04e-07 | 1.77e-06 / 21509 | 0 / 0 | 21509 / 0 | 0 / 0 / 0 | 4.8x / 17.9x |  |
| fm_ratio_c0_m0 | 0.836 | 0 / 0 / 0 **bit-identical** | 1.83e-06 / 22165 | 2.21e-06 / 3.04e-07 | 1.83e-06 / 22165 | 0 / 0 | 22165 / 0 | 0 / 0 / 0 | 4.6x / 18.9x |  |
| fm_mscale1 | 0.857 | 0 / 0 / 0 **bit-identical** | 1.85e-06 / 22101 | 2.92e-06 / 3.38e-07 | 1.85e-06 / 22101 | 0 / 0 | 22101 / 0 | 0 / 0 / 0 | 4.7x / 17.6x |  |
| fm_mscale2 | 0.839 | 0 / 0 / 0 **bit-identical** | 9.39e-07 / 18128 | 1.91e-06 / 1.93e-07 | 9.39e-07 / 18128 | 0 / 0 | 18128 / 0 | 0 / 0 / 0 | 4.6x / 17.6x |  |
| fm_mscale3 | 0.784 | 0 / 0 / 0 **bit-identical** | 8.49e-07 / 13935 | 1.16e-06 / 1.16e-07 | 8.49e-07 / 13935 | 0 / 0 | 13935 / 0 | 0 / 0 / 0 | 4.7x / 17.9x |  |
| fm_mscale4 | 0.738 | 0 / 0 / 0 **bit-identical** | 4.47e-07 / 9143 | 9.32e-07 / 7.60e-08 | 4.47e-07 / 9143 | 0 / 0 | 9143 / 0 | 0 / 0 / 0 | 4.7x / 17.8x |  |
| fm_env_zero_times | 0.553 | 0 / 0 / 0 **bit-identical** | 3.05e-07 / 14178 | 4.84e-07 / 6.98e-08 | 3.05e-07 / 14178 | 0 / 0 | 14178 / 0 | 0 / 0 / 0 | 9.0x / 33.5x |  |
| fm_env_long | 0.353 | 0 / 0 / 0 **bit-identical** | 9.09e-07 / 40892 | 1.01e-06 / 2.36e-07 | 9.09e-07 / 40892 | 0 / 0 | 40892 / 0 | 0 / 0 / 0 | 4.2x / 17.6x |  |
| fm_sustain0_mod_hot | 1.385 | 0 / 0 / 0 **bit-identical** | 7.26e-06 / 17899 | 1.08e-05 / 1.25e-06 | 7.26e-06 / 17899 | 0 / 0 | 17899 / 0 | 0 / 0 / 0 | 4.8x / 19.1x |  |
| fm_mvol0 | 0.826 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.49e-07 / 2.92e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 4.9x / 18.7x |  |
| fm_poly1_stealing | 0.324 | 0 / 0 / 0 **bit-identical** | 5.83e-07 / 5198 | 7.38e-07 / 5.31e-08 | 5.83e-07 / 5198 | 0 / 0 | 5198 / 0 | 0 / 0 / 0 | 14.8x / 53.5x |  |
| fm_poly16_dense | 0.924 | 0 / 0 / 0 **bit-identical** | 4.77e-07 / 32012 | 6.67e-07 / 1.11e-07 | 4.77e-07 / 32012 | 0 / 0 | 32012 / 0 | 0 / 0 / 0 | 1.2x / 5.0x |  |
| fm_ctl_changes | 0.858 | 0 / 0 / 0 **bit-identical** | 1.86e-05 / 23650 | 3.78e-05 / 2.55e-06 | 1.86e-05 / 23650 | 0 / 0 | 23650 / 0 | 0 / 0 / 0 | 5.6x / 21.4x |  |
| fm_extreme_pitches | 1.000 | 0 / 0 / 0 **bit-identical** | 9.98e-07 / 16120 | 1.18e-06 / 1.52e-07 | 9.98e-07 / 16120 | 0 / 0 | 16120 / 0 | 0 / 0 / 0 | 6.6x / 23.3x |  |
| fm_48k_selfmod | 0.905 | 0 / 0 / 0 **bit-identical** | 1.65e-05 / 40368 | 3.10e-05 / 3.10e-06 | 1.65e-05 / 40368 | 0 / 0 | 40368 / 0 | 0 / 0 / 0 | 2.7x / 12.3x |  |
| fm_96k_stereo | 0.984 | 0 / 0 / 0 **bit-identical** | 8.64e-07 / 35631 | 1.27e-06 / 1.30e-07 | 8.64e-07 / 35631 | 0 / 0 | 35631 / 0 | 0 / 0 / 0 | 2.2x / 8.8x |  |
| fm_22050 | 0.676 | 0 / 0 / 0 **bit-identical** | 8.72e-07 / 17107 | 1.18e-06 / 1.18e-07 | 8.72e-07 / 17107 | 0 / 0 | 44099 / 44099 | 1.39e+00 / 3.37e-01 / 44099 | 5.4x / 20.6x | official sunvox.so renders rates < 44100 exactly as at 44100 (library-level, not the module): not comparable |

## PitchShifter

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| ps_pitch+120_sweep | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.13e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 12.2x / 32.8x |  |
| ps_pitch-120_sweep | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.00e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 12.7x / 31.3x |  |
| ps_pitch+70_sweep | 0.899 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.35e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 11.3x / 33.5x |  |
| ps_pitch-50_sweep | 0.898 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.35e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 11.3x / 32.9x |  |
| ps_pitch+240_sweep | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.15e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 14.0x / 30.9x |  |
| ps_pitch-240_sweep | 0.899 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.37e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.2x / 30.1x |  |
| ps_pitch+1_sweep | 0.899 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.63e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.8x / 30.8x |  |
| ps_up7_saw | 0.497 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.22e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.1x / 28.5x |  |
| ps_up7_noise | 0.493 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.07e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.9x / 31.3x |  |
| ps_up7_burst | 0.490 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 5.47e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.0x / 33.0x |  |
| ps_up7_imp | 0.424 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.49e-08 / 5.02e-11 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 14.5x / 32.2x |  |
| ps_mode_HQ_down5_saw | 0.498 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.21e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.3x / 31.9x |  |
| ps_mode_HQmono_down5_saw | 0.498 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.17e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 20.2x / 50.6x |  |
| ps_mode_LQ_down5_saw | 0.498 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 9.55e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 24.4x / 49.8x |  |
| ps_mode_LQmono_down5_saw | 0.498 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 9.07e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 37.6x / 67.3x |  |
| ps_scale0_up12 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.4x / 32.9x |  |
| ps_scale50_up12 | 0.899 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.38e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.7x / 33.3x |  |
| ps_scale200_up12 | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.15e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.5x / 32.4x |  |
| ps_fb128_up5_burst | 0.633 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 6.80e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.2x / 27.9x |  |
| ps_fb256_up5_burst | 1.031 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 1.10e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 9.7x / 30.8x |  |
| ps_grain0_down12_saw | 0.500 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 8.75e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.6x / 33.2x |  |
| ps_grain16_down12_saw | 0.499 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 1.01e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.3x / 33.8x |  |
| ps_grain256_down12_saw | 0.496 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 8.87e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.0x / 33.1x |  |
| ps_pitch0_ret0_changes | 0.500 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.06e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 11.6x / 33.6x |  |
| ps_pitch0_ret1_changes | 0.500 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 9.48e-09 | 0 / 0 | 0 / 0 | 44100 / 44100 | 8.15e-01 / 3.11e-01 / 44100 | 10.3x / 30.6x | the SunVox API cannot preset controllers: "bypass if pitch=0" arrives as an event, so the official run starts with the processed->original crossfade (compare the _event_t0 twin) |
| ps_pitch0_ret2_changes | 0.500 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.01e-08 | 0 / 0 | 0 / 0 | 19218 / 19218 | 7.27e-01 / 1.20e-01 / 19218 | 10.5x / 31.2x | the SunVox API cannot preset controllers: "bypass if pitch=0" arrives as an event, so the official run starts with the processed->original crossfade (compare the _event_t0 twin) |
| ps_pitch0_ret1_event_t0 | 0.495 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.26e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.0x / 30.4x |  |
| ps_pitch0_ret2_event_t0 | 0.495 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.09e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.2x / 30.5x |  |
| ps_vol_changes | 0.978 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 1.26e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 10.9x / 30.2x |  |
| ps_midi_notes | 0.500 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 9.91e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 12.4x / 33.0x |  |
| ps_48k_up12_fb100 | 1.396 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.38e-07 / 2.95e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 9.5x / 27.2x |  |
| ps_96k_down7 | 0.498 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.16e-08 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 5.2x / 14.2x |  |
| ps_22050_up3 | 0.897 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.39e-08 | 0 / 0 | 0 / 0 | 43521 / 43521 | 1.75e+00 / 4.68e-01 / 43521 | 22.2x / 62.8x | official sunvox.so renders rates < 44100 exactly as at 44100 (library-level, not the module): not comparable |

