# SunVox port: numerical comparison

All renders: 1 s (44100 frames), host block 256, stereo float32; 44.1 kHz unless the case name says otherwise. References: the unmodified SunVox module source compiled by ref/build.sh (strict IEEE and -O3 -ffast-math) and the official prebuilt sunvox.so driven through its C API (ref/official).
"ndiff" = number of frames where L or R differ at all (float32 compare). Errors are absolute (full scale = 1.0). "RT" = realtime factor of the JSFX in the offline EEL2 runner (portable bytecode interpreter, exact / fast mode).

## Summary

| module | cases | JSFX exact == ref strict | JSFX exact == ref fast-math | JSFX "official" render == official sunvox.so (compared) | max abs err vs strict (exact mode) | max abs err fast mode | RT exact (min / median) | RT fast (median) |
|---|---|---|---|---|---|---|---|---|
| WaveShaper | 60 | 60 | 9 | 59 (60) | 0 | 1.57e-05 | 8.8x / 15.0x | 39.4x |

"official" render = the JSFX precision mode meant to match the official binary: Filter "-ffast-math order" (API-mode renders, see NOTES.md); Distortion / Reverb / DrumSynth / SpectraVoice / FM / PitchShifter "official x86_64 build" (sv_prec 2, direct renders; the official SpectraVoice runs get a 1024-frame pre-roll and a 300 ms wait after controller events, because SunVox builds the wavetable in a worker thread); Generator: bit-exact mode. Times are from the offline runner (EEL2 portable bytecode interpreter, not the REAPER JIT).

## WaveShaper

| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff | "-ffast-math order" mode vs ref fast-math: max / ndiff | official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |
|---|---|---|---|---|---|---|---|---|---|---|
| ws_default_sweep2 | 1.047 | 0 / 0 / 0 **bit-identical** | 2.51e-06 / 43673 | 3.70e-06 / 1.01e-06 | 2.51e-06 / 43673 | 0 / 0 | 43673 / 0 | 0 / 0 / 0 | 15.1x / 38.7x |  |
| ws_default_noise15 | 1.036 | 0 / 0 / 0 **bit-identical** | 2.38e-06 / 44040 | 3.22e-06 / 8.56e-07 | 2.38e-06 / 44040 | 0 / 0 | 44040 / 0 | 0 / 0 / 0 | 14.8x / 38.7x |  |
| ws_default_saw | 0.524 | 0 / 0 / 0 **bit-identical** | 1.20e-07 / 12245 | 4.47e-07 / 1.73e-07 | 1.20e-07 / 12245 | 0 / 0 | 12245 / 0 | 0 / 0 / 0 | 15.5x / 40.9x |  |
| ws_default_sweep09 | 0.932 | 0 / 0 / 0 **bit-identical** | 2.74e-06 / 44053 | 2.26e-06 / 7.67e-07 | 2.74e-06 / 44053 | 0 / 0 | 44053 / 0 | 0 / 0 / 0 | 14.0x / 38.8x |  |
| ws_default_imp | 0.900 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.39e-08 / 3.14e-09 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 14.8x / 37.0x |  |
| ws_default_tiny | 0.000 | 0 / 0 / 0 **bit-identical** | 1.43e-37 / 44092 | 1.38e-37 / 3.68e-38 | 1.43e-37 / 44092 | 0 / 0 | 44092 / 0 | 0 / 0 / 0 | 15.0x / 39.6x |  |
| ws_HQ_sym1_sweep2 | 1.047 | 0 / 0 / 0 **bit-identical** | 2.51e-06 / 43673 | 3.70e-06 / 1.01e-06 | 2.51e-06 / 43673 | 0 / 0 | 43673 / 0 | 0 / 0 / 0 | 13.8x / 36.8x |  |
| ws_HQ_sym1_noise15 | 1.036 | 0 / 0 / 0 **bit-identical** | 2.38e-06 / 44040 | 3.22e-06 / 8.56e-07 | 2.38e-06 / 44040 | 0 / 0 | 44040 / 0 | 0 / 0 / 0 | 14.5x / 38.6x |  |
| ws_HQ_sym0_sweep2 | 1.046 | 0 / 0 / 0 **bit-identical** | 1.55e-06 / 43433 | 2.92e-06 / 8.66e-07 | 1.55e-06 / 43433 | 0 / 0 | 43433 / 0 | 0 / 0 / 0 | 12.8x / 36.5x |  |
| ws_HQ_sym0_noise15 | 1.034 | 0 / 0 / 0 **bit-identical** | 2.21e-06 / 43814 | 2.56e-06 / 7.43e-07 | 2.21e-06 / 43814 | 0 / 0 | 43814 / 0 | 0 / 0 / 0 | 13.2x / 37.9x |  |
| ws_HQmono_sym1_sweep2 | 1.045 | 0 / 0 / 0 **bit-identical** | 2.44e-06 / 40909 | 2.68e-06 / 8.07e-07 | 2.44e-06 / 40909 | 0 / 0 | 40909 / 0 | 0 / 0 / 0 | 25.5x / 61.0x |  |
| ws_HQmono_sym1_noise15 | 1.035 | 0 / 0 / 0 **bit-identical** | 2.18e-06 / 42620 | 3.22e-06 / 9.60e-07 | 2.18e-06 / 42620 | 0 / 0 | 42620 / 0 | 0 / 0 / 0 | 25.3x / 61.6x |  |
| ws_HQmono_sym0_sweep2 | 1.043 | 0 / 0 / 0 **bit-identical** | 1.55e-06 / 37736 | 2.92e-06 / 9.90e-07 | 1.55e-06 / 37736 | 0 / 0 | 37736 / 0 | 0 / 0 / 0 | 23.3x / 63.7x |  |
| ws_HQmono_sym0_noise15 | 1.032 | 0 / 0 / 0 **bit-identical** | 1.67e-06 / 40234 | 2.56e-06 / 7.54e-07 | 1.67e-06 / 40234 | 0 / 0 | 40234 / 0 | 0 / 0 / 0 | 23.1x / 64.8x |  |
| ws_LQ_sym1_sweep2 | 1.047 | 0 / 0 / 0 **bit-identical** | 1.49e-08 / 4 | 2.38e-06 / 7.88e-07 | 1.49e-08 / 4 | 0 / 0 | 4 / 0 | 0 / 0 / 0 | 22.2x / 47.7x |  |
| ws_LQ_sym1_noise15 | 1.036 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 434 | 2.09e-06 / 5.66e-07 | 2.38e-07 / 434 | 0 / 0 | 434 / 0 | 0 / 0 / 0 | 22.3x / 47.4x |  |
| ws_LQ_sym0_sweep2 | 1.047 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 1094 | 2.62e-06 / 9.25e-07 | 2.38e-07 / 1094 | 0 / 0 | 1094 / 0 | 0 / 0 / 0 | 22.9x / 47.9x |  |
| ws_LQ_sym0_noise15 | 1.036 | 0 / 0 / 0 **bit-identical** | 2.68e-07 / 2480 | 2.32e-06 / 6.47e-07 | 2.68e-07 / 2480 | 0 / 0 | 2480 / 0 | 0 / 0 / 0 | 22.8x / 51.6x |  |
| ws_LQmono_sym1_sweep2 | 1.045 | 0 / 0 / 0 **bit-identical** | 7.45e-09 / 2 | 2.38e-06 / 8.19e-07 | 7.45e-09 / 2 | 0 / 0 | 2 / 0 | 0 / 0 / 0 | 36.1x / 75.2x |  |
| ws_LQmono_sym1_noise15 | 1.035 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 387 | 1.55e-06 / 5.45e-07 | 2.38e-07 / 387 | 0 / 0 | 387 / 0 | 0 / 0 / 0 | 38.4x / 81.6x |  |
| ws_LQmono_sym0_sweep2 | 1.045 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 1066 | 2.50e-06 / 8.64e-07 | 2.38e-07 / 1066 | 0 / 0 | 1066 / 0 | 0 / 0 / 0 | 39.5x / 84.4x |  |
| ws_LQmono_sym0_noise15 | 1.035 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 203 | 2.32e-06 / 6.62e-07 | 2.38e-07 / 203 | 0 / 0 | 203 / 0 | 0 / 0 / 0 | 39.8x / 81.8x |  |
| ws_invol0_sweep2 | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 15.4x / 36.0x |  |
| ws_outvol0_sweep2 | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 16.0x / 37.3x |  |
| ws_invol128_sweep2 | 1.035 | 0 / 0 / 0 **bit-identical** | 2.68e-06 / 44058 | 2.74e-06 / 8.01e-07 | 2.68e-06 / 44058 | 0 / 0 | 44058 / 0 | 0 / 0 / 0 | 12.7x / 35.1x |  |
| ws_outvol128_sweep2 | 0.524 | 0 / 0 / 0 **bit-identical** | 1.26e-06 / 43673 | 1.85e-06 / 5.07e-07 | 1.26e-06 / 43673 | 0 / 0 | 43673 / 0 | 0 / 0 / 0 | 13.5x / 34.4x |  |
| ws_invol512_sweep2 | 1.056 | 0 / 0 / 0 **bit-identical** | 2.44e-06 / 42827 | 2.92e-06 / 1.06e-06 | 2.44e-06 / 42827 | 0 / 0 | 42827 / 0 | 0 / 0 / 0 | 13.4x / 33.4x |  |
| ws_outvol512_sweep2 | 2.094 | 0 / 0 / 0 **bit-identical** | 5.02e-06 / 43673 | 7.39e-06 / 2.03e-06 | 5.02e-06 / 43673 | 0 / 0 | 43673 / 0 | 0 / 0 / 0 | 13.4x / 36.2x |  |
| ws_mix0_sweep2 | 2.071 | 0 / 0 / 0 **bit-identical** | 6.20e-06 / 44080 | 5.30e-06 / 1.79e-06 | 6.20e-06 / 44080 | 0 / 0 | 44080 / 0 | 0 / 0 / 0 | 11.2x / 31.0x |  |
| ws_mix64_sweep2 | 1.815 | 0 / 0 / 0 **bit-identical** | 4.33e-06 / 44024 | 5.72e-06 / 1.58e-06 | 4.33e-06 / 44024 | 0 / 0 | 44024 / 0 | 0 / 0 / 0 | 10.6x / 32.5x |  |
| ws_mix128_sweep2 | 1.559 | 0 / 0 / 0 **bit-identical** | 4.05e-06 / 44025 | 5.13e-06 / 1.34e-06 | 4.05e-06 / 44025 | 0 / 0 | 44025 / 0 | 0 / 0 / 0 | 11.4x / 32.3x |  |
| ws_dcoff_sweep2 | 0.996 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 22.0x / 51.7x |  |
| ws_dcoff_tiny | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 1.18e-38 / 1.07e-39 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 22.9x / 54.4x |  |
| ws_curve_inv_HQ_sym | 1.010 | 0 / 0 / 0 **bit-identical** | 4.77e-07 / 42459 | 1.01e-06 / 2.92e-07 | 4.77e-07 / 42459 | 0 / 0 | 42459 / 0 | 0 / 0 / 0 | 14.8x / 39.1x |  |
| ws_curve_inv_HQ_nonsym | 1.046 | 0 / 0 / 0 **bit-identical** | 5.36e-07 / 24405 | 3.04e-06 / 9.29e-07 | 5.36e-07 / 24405 | 0 / 0 | 24405 / 0 | 0 / 0 / 0 | 14.2x / 40.3x |  |
| ws_curve_clip_HQ_sym | 0.646 | 0 / 0 / 0 **bit-identical** | 1.25e-06 / 43801 | 1.85e-06 / 5.39e-07 | 1.25e-06 / 43801 | 0 / 0 | 43801 / 0 | 0 / 0 / 0 | 15.9x / 41.1x |  |
| ws_curve_clip_HQ_nonsym | 1.002 | 0 / 0 / 0 **bit-identical** | 1.13e-06 / 43725 | 1.43e-06 / 4.35e-07 | 1.13e-06 / 43725 | 0 / 0 | 43725 / 0 | 0 / 0 / 0 | 14.1x / 40.0x |  |
| ws_curve_s_HQ_sym | 1.052 | 0 / 0 / 0 **bit-identical** | 2.98e-06 / 43877 | 2.86e-06 / 1.00e-06 | 2.98e-06 / 43877 | 0 / 0 | 43877 / 0 | 0 / 0 / 0 | 14.1x / 38.8x |  |
| ws_curve_s_HQ_nonsym | 1.054 | 0 / 0 / 0 **bit-identical** | 2.68e-06 / 43519 | 3.46e-06 / 8.63e-07 | 2.68e-06 / 43519 | 0 / 0 | 43519 / 0 | 0 / 0 / 0 | 13.1x / 39.4x |  |
| ws_curve_max_HQ_sym | 1.061 | 0 / 0 / 0 **bit-identical** | 2.38e-07 / 1543 | 3.16e-06 / 1.04e-06 | 2.38e-07 / 1543 | 0 / 0 | 1543 / 0 | 0 / 0 / 0 | 13.9x / 38.2x |  |
| ws_curve_max_HQ_nonsym | 1.000 | 0 / 0 / 0 **bit-identical** | 4.18e-05 / 43357 | 4.77e-07 / 5.73e-08 | 4.18e-05 / 43357 | 0 / 0 | 43357 / 0 | 0 / 0 / 0 | 13.6x / 39.8x |  |
| ws_curve_zero_HQ_sym | 0.000 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 15.5x / 37.1x |  |
| ws_curve_zero_HQ_nonsym | 1.000 | 0 / 0 / 0 **bit-identical** | 4.18e-05 / 43085 | 4.17e-07 / 4.17e-08 | 4.18e-05 / 43085 | 0 / 0 | 43085 / 0 | 0 / 0 / 0 | 13.3x / 38.1x |  |
| ws_curve_step_HQ_sym | 1.054 | 0 / 0 / 0 **bit-identical** | 3.58e-07 / 6218 | 3.10e-06 / 8.39e-07 | 3.58e-07 / 6218 | 0 / 0 | 6218 / 0 | 0 / 0 / 0 | 12.4x / 39.8x |  |
| ws_curve_step_HQ_nonsym | 1.059 | 0 / 0 / 0 **bit-identical** | 2.26e-06 / 39937 | 9.42e-06 / 1.19e-06 | 2.26e-06 / 39937 | 0 / 0 | 39937 / 0 | 0 / 0 / 0 | 12.6x / 36.6x |  |
| ws_curve_rand_HQ_sym | 1.007 | 0 / 0 / 0 **bit-identical** | 1.37e-06 / 43833 | 1.61e-06 / 5.10e-07 | 1.37e-06 / 43833 | 0 / 0 | 43833 / 0 | 0 / 0 / 0 | 13.8x / 36.2x |  |
| ws_curve_rand_HQ_nonsym | 1.069 | 0 / 0 / 0 **bit-identical** | 1.13e-06 / 43451 | 1.57e-05 / 1.70e-06 | 1.13e-06 / 43451 | 0 / 0 | 43451 / 0 | 0 / 0 / 0 | 12.7x / 39.0x |  |
| ws_curve_inv_LQ_sym | 1.013 | 0 / 0 / 0 **bit-identical** | 7.45e-09 / 3 | 9.54e-07 / 2.66e-07 | 7.45e-09 / 3 | 0 / 0 | 3 / 0 | 0 / 0 / 0 | 20.8x / 48.4x |  |
| ws_curve_step_LQ_nonsym | 1.061 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 3.34e-06 / 1.06e-06 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 24.0x / 53.6x |  |
| ws_curve_s_HQmono | 1.039 | 0 / 0 / 0 **bit-identical** | 2.92e-06 / 41660 | 3.34e-06 / 9.78e-07 | 2.92e-06 / 41660 | 0 / 0 | 41660 / 0 | 0 / 0 / 0 | 23.3x / 63.3x |  |
| ws_dc0_sym_dcon_burst | 0.510 | 0 / 0 / 0 **bit-identical** | 2.09e-05 / 44097 | 1.01e-06 / 1.82e-07 | 2.09e-05 / 44097 | 0 / 0 | 44097 / 0 | 0 / 0 / 0 | 12.7x / 34.6x |  |
| ws_dc0_sym_dcoff_burst | 0.500 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 2.98e-08 / 4.17e-10 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 18.7x / 48.0x |  |
| ws_mid_nonsym_dcon_burst | 0.691 | 0 / 0 / 0 **bit-identical** | 4.18e-05 / 34071 | 6.03e-06 / 2.07e-07 | 4.18e-05 / 34071 | 0 / 0 | 34071 / 0 | 0 / 0 / 0 | 12.8x / 35.9x |  |
| ws_mid_nonsym_dcoff_burst | 0.695 | 0 / 0 / 0 **bit-identical** | 2.98e-08 / 73 | 5.36e-06 / 1.63e-07 | 2.98e-08 / 73 | 0 / 0 | 73 / 0 | 0 / 0 / 0 | 17.5x / 47.7x |  |
| ws_dc0_LQ_dcoff_burst | 0.496 | 0 / 0 / 0 **bit-identical** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | 30.6x / 62.3x |  |
| ws_changes | 1.563 | 0 / 0 / 0 **bit-identical** | 3.58e-06 / 40776 | 4.05e-06 / 1.12e-06 | 3.58e-06 / 40776 | 0 / 0 | 40776 / 0 | 0 / 0 / 0 | 8.8x / 25.7x |  |
| ws_curve_change | 1.042 | 0 / 0 / 0 **bit-identical** | 2.26e-06 / 42636 | 3.10e-06 / 6.84e-07 | 2.26e-06 / 42636 | 0 / 0 | 42636 / 0 | 0 / 0 / 0 | 13.3x / 34.8x |  |
| ws_48k_clip_HQmono | 0.639 | 0 / 0 / 0 **bit-identical** | 1.10e-06 / 40604 | 1.91e-06 / 5.64e-07 | 1.10e-06 / 40604 | 0 / 0 | 40604 / 0 | 0 / 0 / 0 | 23.6x / 59.6x |  |
| ws_96k_inv_LQmono_nonsym | 1.021 | 0 / 0 / 0 **bit-identical** | 9.31e-10 / 2 | 2.50e-06 / 9.58e-07 | 9.31e-10 / 2 | 0 / 0 | 2 / 0 | 0 / 0 / 0 | 18.2x / 38.0x |  |
| ws_22050_default | 1.079 | 0 / 0 / 0 **bit-identical** | 2.05e-06 / 43620 | 2.98e-06 / 7.22e-07 | 2.05e-06 / 43620 | 0 / 0 | 44099 / 44099 | 3.40e-02 / 9.37e-03 / 44099 | 29.3x / 74.9x | official sunvox.so renders rates < 44100 exactly as at 44100 (library-level, not the module): not comparable |

