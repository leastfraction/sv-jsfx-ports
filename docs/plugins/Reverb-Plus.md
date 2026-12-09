# Reverb+

**SunVox Reverb+ (port-based).** The [Reverb](Reverb.md) port, plus extensions that are not in SunVox.

Sliders 1–11 are the SunVox controls, same order, ranges, defaults and precision modes. Sliders 12–26 are the extensions. With every extension neutral (pre-delay 0, mod depth 0, shimmer 0, fade-in 0, low damp 0, high damp 0, hold off, duck 0) the original float32 path runs, and the plugin is written to be bit-identical to `SunVox_Reverb.jsfx`. While any extension is active or still settling, the core runs in double precision and Precision only selects the DC-blocker order. Switching between the two paths is continuous, but not bit-exact at the moment of the switch.

Signal path when extensions are on: input, DC blocker, mono sum, pre-delay, hold mute, plus shimmer feedback, into 16 combs (fractional reads when modulated, SunVox damping, low and high damping, hold forces feedback to 1), then 8 all-passes. A wet tap feeds the shimmer: low cut, one or two dual-head pitch shifters, a 2-pole low-pass, a soft limiter, back into the comb input. The wet output is ducked, soft-clipped, mixed with the undelayed dry signal, then stereo width is applied.

Shimmer is a Strymon-style regen pitch shift inside the feedback loop, and it also receives a send of the pre-delayed dry input, so a note produces a shifted bloom even when Feedback and Wet are modest. Fade-in ramps only the signal entering the shifter. Shimmer already in the tank is not cut. At fade-in 0 that multiply is skipped.

SunVox's Freeze (slider 6) is unchanged: the input keeps feeding the tail. Hold is the true freeze.

## Extension sliders

| Slider | Name | Range (default) | Control |
|---|---|---|---|
| 12 | Pre-delay | 0..500 ms (0) | Delays the signal entering the reverb. Dry is not delayed |
| 13 | Mod rate | 1..100 (10) | Rate = value/20 Hz, so 0.05..5 Hz |
| 14 | Mod depth | 0..100% (0) | Delay-length modulation, up to 10 ms, own LFO phase per comb |
| 15 | Shimmer amount | 0..100% (0) | |
| 16 | Shimmer interval | seven choices (octave up) | +12, +7, +12 and +7, +5, −12, +24, −12 and +12 |
| 17 | Shimmer tone | 0..100 (65) | 2-pole low-pass, 800 Hz .. 20 kHz |
| 18 | Shimmer low cut | 20..500 Hz (120) | 1-pole high-pass before the shifter |
| 19 | Shimmer window | 30..150 ms (80) | The second voice uses 1.17× this, for decorrelation |
| 20 | Low damp | 0..100% (0) | In-loop low cut |
| 21 | Low damp freq | 40..800 Hz (200) | |
| 22 | High damp | 0..100% (0) | Extra 1-pole low-pass per comb, 20 kHz down to 3 kHz |
| 23 | Hold | off / on | Input and shimmer muted over 20 ms, feedback 1, damping and tone bypassed |
| 24 | Duck amount | 0..100% (0) | Wet ducked by a peak follower on the dry input (5 ms attack) |
| 25 | Duck release | 50..2000 ms (400) | |
| 26 | Shimmer fade-in | 0..10000 ms (0) | After a quiet gap, new shimmer ramps in with an S-curve. 0 is immediate. Wheel step 50 ms |

## Panel

`@gfx 640 400`, scaled to the window, HiDPI. All sliders are hidden and edited here.

- Wet level history: peak per 50 ms over 10 seconds, with input and ducking overlaid.
- Tail estimate: RT60 from Feedback and Room size, before Damp. Shown as infinite when Freeze or Hold is on.
- Rows for the SunVox core, pre-delay / modulation, in-loop tone, shimmer, and hold / duck.

The development notes record that a pure tone through the two-head shifter flutters at (ratio − 1) / window Hz, and that inside the reverb this blurs into the wash. Window, tone, low cut, high damp and mod depth are the tuning controls.
