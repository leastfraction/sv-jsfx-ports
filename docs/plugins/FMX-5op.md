# FMX 5-op classic

**SunVox FMX 5-op classic (port).** File: [`variants/SunVox_FMX_5op.jsfx`](../../variants/SunVox_FMX_5op.jsfx).

This is the earlier FMX port, five operators, matching SunVox's FMX (`psynths_fm2.cpp`). The plugin in `SunVox/SunVox_FMX.jsfx` replaced it as the maintained build and added a sixth operator, the algorithm picker and De-click. See [FMX](FMX.md).

The browser name is **SunVox FMX 5-op classic (port)** so the two can be installed together. The panel title is the same string. The Custom wave button is shifted right so that title fits on the bar. No DSP was changed.

Copy the file into the same Effects folder as the other plugins, next to `sunvox_lib/`. It does not load from the `variants/` directory, because the imports are relative.

123 sliders. REAPER 6.74 or newer is required. 6.79 or newer is recommended.

## What is different from the 6-op build

- Five operators. Operator 5 is the top and goes to the output. The default patch is operator 4 into operator 5 into the output, operators 1..3 off. That is SunVox's default.
- No De-click slider. Voice stealing is SunVox's cut.
- No algorithm picker.
- Input → Operator offers operators 1..5.
- The file slider is slider 123, not 145.
- Slider layout is SunVox's: controller c is slider c+1. Operator parameters are packed as five sliders per parameter (`9 + 5p + (op−1)` in controller index, which is slider `10 + 5p + (op−1)`).

## Sliders

Same parameters as [FMX](FMX.md), with five operators instead of six. Sliders 1–122 are hidden. Slider 123 is the file slider.

| Slider | Name | Default |
|---|---|---|
| 1 | Volume | 16384, range 0..32768 |
| 2 | Panning | 0, shown −128..128 |
| 3 | Sample rate | 44100 Hz, or 8000 / 11025 / 16000 / 22050 / 32000 / native |
| 4 | Polyphony | 4, range 1..32 |
| 5 | Channels | mono |
| 6 | Input → Operator | off, or 1..5 |
| 7 | Input → Custom waveform | off / single cycle / continuous |
| 8 | ADSR smooth transitions | restart (smoother) and volume change |
| 9 | Noise filter | 32768 = off |
| 10..118 | per-operator parameters | volume, A, D, S, R, three curves, sustain, pedal, envelope scaling, volume scaling, velocity sensitivity (64), waveform (sin), noise, phase, frequency multiplier (×1), constant pitch, self-modulation, feedback, modulation type, and output mode on operators 1..4. Operator 4's output mode defaults to 2, which routes to operator 5. Operator 5's sustain defaults to on |
| 119 | Envelope gain | 1000 = ×1 |
| 120 | Precision | official build |
| 121 | Bend range | 2 semitones. Not in SunVox |
| 122 | Custom wave revision | hidden dirty-flag |
| 123 | Custom wave file | `Data/FMXWaves` |

Pitch bend, the custom waveform and the one-block-late audio input behave as on the 6-op build. The panel is the five-operator layout (`@gfx` sized for five rows and a diagram of operators 1..5 plus OUT).

The development notes record this five-operator build, with bend at centre, as 92/92 against the strict C build and bit-identical to the official library on every comparable case. The 6-operator tests keep that file as `tests/baseline_fmx_v2/` and, with De-click off, match it 107/107. The result file published for the current FMX is the 6-operator one.
