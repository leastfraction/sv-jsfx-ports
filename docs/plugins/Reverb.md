# Reverb

**SunVox Reverb (port).** Faithful port of SunVox's Reverb (`psynths_reverb.cpp` plus the DC blocker in `psynths_dc_blocker.cpp`).

Freeverb-style. The input is DC-blocked (5 Hz one-pole) and summed to mono, then feeds eight parallel damped combs per channel. The right channel's delays are the left channel's plus 23 samples. The sum goes through four series all-passes, then Wet. Dry is mixed in, and Stereo width mixes left and right. LQ modes use every other comb and all-pass and raise the wet gain. Mono modes process the left input only and copy the result to both outputs.

Freeze sets comb feedback to 1 and turns damping off. The input still feeds the tank. Room size and the sample rate scale the delay lengths. Random seed 0 keeps the classic Freeverb lengths; any other seed replaces them with pseudo-random lengths from SunVox's LCG.

The input is treated as always present, so SunVox's tail-end auto-stop does not run.

## Sliders

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Dry | 0..256 (256) |
| 2 | Wet | 0..256 (40) |
| 3 | Feedback | 0..256 (256). Comb feedback is (179 + 71·fb/256) / 256 |
| 4 | Damp | 0..256 (128). One-pole low-pass inside the combs |
| 5 | Stereo width | 0..256 (256) |
| 6 | Freeze | off / on |
| 7 | Mode | HQ, HQ mono, LQ, LQ mono |
| 8 | All-pass filter | off, on (default), on (improved) |
| 9 | Room size | 0..128 (16). Lengths scale by max(1, room) / 16 |
| 10 | Random seed | 0..32768 (0) |
| 11 | Precision | source order / fast / official build (default) |

There is no custom panel. For the extended version see [Reverb+](Reverb-Plus.md).
