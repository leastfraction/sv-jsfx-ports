# SunVox port: numerical comparison

All renders: 1 s (44100 frames), host block 256, stereo float32; 44.1 kHz unless the case name says otherwise. References: the unmodified SunVox module source compiled by ref/build.sh (strict IEEE and -O3 -ffast-math) and the official prebuilt sunvox.so driven through its C API (ref/official).
"ndiff" = number of frames where L or R differ at all (float32 compare). Errors are absolute (full scale = 1.0). "RT" = realtime factor of the JSFX in the offline EEL2 runner (portable bytecode interpreter, exact / fast mode).

## Summary

| module | cases | JSFX exact == ref strict | JSFX exact == ref fast-math | JSFX "official" render == official sunvox.so (compared) | max abs err vs strict (exact mode) | max abs err fast mode | RT exact (min / median) | RT fast (median) |
|---|---|---|---|---|---|---|---|---|
| Generator | 52 | 42 | 42 | 39 (49) | 2.38e-07 | 4.77e-07 | 3.1x / 23.4x | 35.2x |

"official" render = the JSFX precision mode meant to match the official binary: Filter "-ffast-math order" (API-mode renders, see NOTES.md); Distortion / Reverb / DrumSynth / SpectraVoice / FM / PitchShifter "official x86_64 build" (sv_prec 2, direct renders; the official SpectraVoice runs get a 1024-frame pre-roll and a 300 ms wait after controller events, because SunVox builds the wavetable in a worker thread); Generator: bit-exact mode. Times are from the offline runner (EEL2 portable bytecode interpreter, not the REAPER JIT).

## Generator

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|
| gen_0_triangle_default | 0.966 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.8x / 35.0x |  |
| gen_1_saw_default | 1.029 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.5x / 40.2x |  |
| gen_2_square_default | 1.141 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.1x / 38.6x |  |
| gen_3_noise_default | 1.102 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 29.7x / 36.0x |  |
| gen_4_drawn_default | 0.925 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.1x / 38.5x |  |
| gen_5_sin_default | 1.043 | 1.19e-07 / 3.29e-09 / 620  | 1.19e-07 / 9955 | 1.79e-07 / 3.54e-08 | 1.19e-07 / 10066 | 10066 / 0 | 1.19e-07 / 1.69e-08 / 9955 | 21.8x / 35.3x |  |
| gen_6_hsin_default | 1.043 | 1.19e-07 / 2.31e-09 / 333  | 1.19e-07 / 4853 | 1.19e-07 / 1.73e-08 | 1.19e-07 / 5009 | 5009 / 0 | 1.19e-07 / 1.17e-08 / 4853 | 22.2x / 35.2x |  |
| gen_7_asin_default | 1.096 | 1.19e-07 / 3.73e-09 / 449  | 1.19e-07 / 6979 | 1.19e-07 / 2.69e-08 | 1.19e-07 / 7149 | 7149 / 0 | 1.19e-07 / 1.84e-08 / 6979 | 21.5x / 33.6x |  |
| gen_8_psin_default | 1.052 | 5.96e-08 / 2.26e-09 / 329  | 1.19e-07 / 3410 | 1.19e-07 / 1.20e-08 | 1.19e-07 / 3474 | 3474 / 0 | 1.19e-07 / 1.01e-08 / 3410 | 23.4x / 34.3x |  |
| gen_0_triangle_stereo_pan_env | 1.509 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 1.09e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 11.8x / 17.2x |  |
| gen_1_saw_stereo_pan_env | 1.618 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 1.11e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.4x / 21.9x |  |
| gen_2_square_stereo_pan_env | 1.781 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 2.05e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.0x / 22.0x |  |
| gen_3_noise_stereo_pan_env | 1.722 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 8.77e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.4x / 21.2x |  |
| gen_5_sin_stereo_pan_env | 1.513 | 2.38e-07 / 4.26e-09 / 863  | 2.38e-07 / 863 | 2.98e-07 / 4.42e-08 | 0 / 0 | 0 / 0 | 2.38e-07 / 4.26e-09 / 863 | 8.6x / 18.0x |  |
| gen_8_psin_stereo_pan_env | 1.644 | 1.19e-07 / 2.78e-09 / 478  | 2.38e-07 / 6946 | 2.38e-07 / 1.75e-08 | 2.38e-07 / 6571 | 6571 / 0 | 2.38e-07 / 8.78e-09 / 6946 | 9.9x / 16.6x |  |
| gen_saw_sustain_off_env | 0.490 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 1.99e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 43.5x / 58.3x |  |
| gen_tri_sustain_off_noenv | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 103.8x / 129.9x |  |
| gen_sq_poly4_stealing_release | 1.586 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 7.35e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 14.2x / 19.3x |  |
| gen_sin_poly16_dense | 2.906 | 2.38e-07 / 1.11e-08 / 1299  | 2.38e-07 / 1299 | 4.77e-07 / 8.12e-08 | 0 / 0 | 0 / 0 | 2.38e-07 / 1.11e-08 / 1299 | 3.1x / 5.6x |  |
| gen_square_duty100 | 1.141 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 31.0x / 39.6x |  |
| gen_psin_duty100 | 0.259 | 1.49e-08 / 5.55e-10 / 173  | 1.49e-08 / 136 | 1.49e-08 / 1.39e-09 | 1.49e-08 / 57 | 57 / 0 | 1.49e-08 / 5.25e-10 / 136 | 27.5x / 35.4x |  |
| gen_square_duty900 | 1.141 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 31.1x / 39.6x |  |
| gen_psin_duty900 | 1.096 | 1.19e-07 / 3.51e-09 / 398  | 1.19e-07 / 6903 | 1.19e-07 / 2.35e-08 | 1.19e-07 / 7004 | 7004 / 0 | 1.19e-07 / 1.81e-08 / 6903 | 21.2x / 33.3x |  |
| gen_saw_extreme_pitches | 1.424 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a | 34.1x / 42.7x |  |
| gen_tri_fm128 | 1.062 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 15.4x / 21.0x |  |
| gen_sin_fm256_env | 0.989 | 1.19e-07 / 3.08e-09 / 571  | 1.19e-07 / 1156 | 1.92e-07 / 3.53e-08 | 5.96e-08 / 594 | 594 / 0 | 1.19e-07 / 4.51e-09 / 1156 | 16.4x / 26.0x |  |
| gen_noise_stereo | 1.127 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 22.5x / 31.5x |  |
| gen_saw_relnote-12_finetune37 | 0.998 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a | 31.6x / 40.0x |  |
| gen_tri_48k_env | 0.899 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 1.10e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 8.1x / 12.4x |  |
| gen_square_96k_poly3 | 1.266 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 6.93e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 8.1x / 11.4x |  |
| gen_saw_volume_change | 1.662 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 31.4x / 40.4x |  |
| gen_drawn_rand | 0.949 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.2x / 38.6x |  |
| gen_drawn_sin32 | 0.953 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.3x / 38.7x |  |
| gen_drawn_saw32 | 0.857 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.3x / 38.1x |  |
| gen_drawn_extremes_-128_127 | 1.141 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.2x / 38.3x |  |
| gen_drawn_all_zero | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 29.9x / 38.3x |  |
| gen_drawn_dc127 | 1.132 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.3x / 38.5x |  |
| gen_drawn_rand_stereo_pan_env | 1.611 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 9.92e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.0x / 20.9x |  |
| gen_drawn_poly4_stealing_release | 1.202 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.71e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 13.8x / 18.5x |  |
| gen_drawn_poly16_dense | 2.551 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.38e-07 / 3.32e-08 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 4.6x / 6.3x |  |
| gen_drawn_fm256_env | 1.006 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 2.77e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 21.6x / 26.9x |  |
| gen_drawn_sustain_off_env | 0.458 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 7.45e-09 / 2.19e-10 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 43.5x / 57.5x |  |
| gen_drawn_noenv_sustain_off | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 104.3x / 130.1x |  |
| gen_drawn_relnote-12_finetune37 | 0.985 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a | 30.2x / 38.4x |  |
| gen_drawn_48k_env | 1.022 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 6.42e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 9.5x / 15.1x |  |
| gen_drawn_96k_poly3 | 1.111 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 3.50e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 8.1x / 11.0x |  |
| gen_drawn_volume_change | 1.907 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.4x / 38.4x |  |
| gen_drawn_wave_changed_midnote | 1.049 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.19e-07 / 7.64e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 15.2x / 23.6x |  |
| gen_drawn_wave_changed_midnote_poly | 1.407 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 5.96e-08 / 4.25e-09 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 8.0x / 14.6x |  |
| gen_drawn_type_switch | 0.949 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.0x / 38.5x |  |
| gen_tri_with_custom_drawn_loaded | 0.966 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 27.9x / 35.2x |  |
| gen_noise_with_custom_drawn_loaded | 1.127 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 22.4x / 30.6x |  |

