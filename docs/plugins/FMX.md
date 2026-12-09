# FMX (6 operators)

**SunVox FMX (port).** Port of SunVox's FMX, `psynths_fm2.cpp` (internal name fm2), plus `psynths_adsr.cpp` and the base wavetables from `psynth_net.cpp`.

SunVox's FMX has five operators. This build has six. SunVox operators 1..5 are operators 2..6 here. Operator 1 is the extra one, at the bottom of the upward routing, and the default patch leaves it routed nowhere, so it is not rendered. The default sound is SunVox's: operator 5 into operator 6 into the output, operator 6 sustain on, operators 1..4 off. With operator 1 off, the header states that the output is bit-identical to SunVox's FMX with the same settings on operators 2..6. The published comparison (De-click off) was 107/107 against a strict build of the five-operator source and 107/107 against the last five-operator JSFX, in all three precision modes.

146 sliders. REAPER 6.74 or newer is required. 6.79 or newer is recommended.

Each operator: a 256-point wavetable oscillator (custom, triangle, triangle³, saw, saw³, square, sin, hsin, asin, sin³; linear interpolation, 24-bit phase), noise, start phase, frequency multiplier (×0.000 .. ×32.000) or a constant pitch, self-modulation, feedback, and an ADSR (12 curves, sustain off / on / repeat, sustain pedal, key scaling of time and volume, velocity sensitivity). The modulation type says how the signal arriving from lower operators acts: phase, frequency, amplitude (mul), add, sub, min, max, bitwise AND, bitwise XOR, phase+, min abs, max abs. Output mode is a bit mask: to the main output and/or to any higher-numbered operator. Operator 6 always goes to the output.

The module runs at its own sample rate (default 44100 Hz, or the host rate) and resamples with SunVox's 4-point spline when that differs from the host. MIDI note N is SunVox note N, so MIDI 60 is C5 at 523 Hz. Velocity is `floor(v * 128 / 127) * 2`. CC123 releases notes. CC120 is all sound off. Polyphony is 1..32. CC64 (sustain pedal) is ignored, as in SunVox's FMX; the per-operator sustain pedal is a slider, not that CC.

The left audio input can feed one operator, or be captured into the custom wavetable (one cycle, or continuously). It arrives one host block late. No delay compensation is reported for that.

Noise is deterministic from init, not seeded from the clock.

## De-click

Not in SunVox. Slider 146, and a title-bar button. Default **on**.

A note struck again restarts its own voice instead of stacking a second one. Every restart of a sounding voice, whether the same note or a steal, crossfades over 4 ms: the old sound fades out in a tail slot (16 slots) while the restarted voice fades in, raised cosine, the two gains summing to 1. At most polyphony + 16 voices render. Off is SunVox's cut, and the bit-exact tests were run with it off. With it on, output differs after a restart or a steal.

## Algorithm picker

Not in SunVox. The 32 classic 6-operator routing diagrams. DX operator k is FMX operator 7−k, so DX operator 1, the bottom carrier, is FMX operator 6, which is always a carrier. Picking an algorithm sets the five output masks and moves the largest current feedback amount onto that algorithm's feedback operator, as one undo point. The label shows the matching algorithm, or "custom".

Algorithms 4 and 6 in the usual diagrams have a feedback loop through several operators. FMX only has self-feedback, so those two use self-feedback on the loop's source operator. There is no Yamaha patch import. The word DX appears on the picker, not in the plugin name.

## Pitch bend

Not in SunVox. Per MIDI channel, 14-bit, range 0..24 semitones (default 2). About 4 ms of smoothing, evaluated every 64 frames. Constant-pitch operators ignore it. CC121 glides back to centre. At centre the bend code does not run.

## Custom waveform

256 points. Edit it in the panel (Custom wave in the title, or click a custom operator's waveform picture), capture it from the input, or load a file. The file slider reads REAPER's `Data/FMXWaves`: `.wav` (first channel), `.txt` (one number per line, −1..1), or `.raw`. The whole file is one cycle, resampled to 256 points, and peaks above 1 are scaled down. The wave is stored with `@serialize`. A project saved before the feature has no wave data and starts from silence. Continuous capture does not make undo points. There is no save-to-file.

Example waves ship in `SunVox/FMXWaves/`. Copy them into `Data/FMXWaves` to load them. See that folder's README.

## Sliders

Sliders 1–144 are hidden. Slider 145 is the visible file slider. Slider 146 is De-click.

Globals are sliders 1–9 (SunVox controllers 0–8, with Input → Operator extended to operator 6):

| Slider | Name | Default |
|---|---|---|
| 1 | Volume | 16384, range 0..32768 |
| 2 | Panning | 0, shown −128..128 |
| 3 | Sample rate | 44100 Hz. Also 8000, 11025, 16000, 22050, 32000, or native (host rate) |
| 4 | Polyphony | 4, range 1..32 |
| 5 | Channels | mono |
| 6 | Input → Operator | off, or operator 1..6 |
| 7 | Input → Custom waveform | off / single cycle / continuous |
| 8 | ADSR smooth transitions | restart (smoother) and volume change. Also off, restart and volume change, volume change only |
| 9 | Noise filter | 32768 = off, range 0..32768 |

Operator parameters use six sliders per parameter, operators 1..6 in order. Volume starts at slider 10. Then attack, decay, sustain level, release (milliseconds, 0..10000, defaults 100 / 100 / 16384 / 100, except the routing defaults below), attack curve, decay curve, release curve (12 curves: linear, exp1, exp2, −exp1, −exp2, sin, rect, smooth rect, bit2..bit5), sustain (off / on / repeat; operator 6 defaults to on), sustain pedal, envelope scaling per key (−128..128), volume scaling per key, velocity sensitivity (−128..128, default 64), waveform (sin is the default), noise, phase, frequency multiplier (1000 = ×1, range 0..32000), constant pitch (0 = off, 64 = one semitone, −8192..8192), self-modulation, feedback, modulation type.

Output masks are sliders 136–140 for operators 1..5. Bit 0 is the main output. Higher bits route to higher operators. Operator 5's default is 2, which is operator 6. Operator 6 has no mask; it always goes to the output.

| Slider | Name | Default |
|---|---|---|
| 141 | Envelope gain | 1000 = ×1, range 0..8000 |
| 142 | Precision | official build. 0 source order, 1 fast, 2 official |
| 143 | Bend range | 2 semitones, 0..24 |
| 144 | Custom wave revision | hidden dirty-flag |
| 145 | Custom wave file | `Data/FMXWaves` |
| 146 | De-click | on. Off is SunVox's behaviour |

Fast precision can diverge to full scale when an operator has feedback or phase+ self-modulation, because a 1-ulp difference grows. Use the default precision on those patches.

## Panel

`@gfx 780 620`, scaled with `min(w/780, h/620)`, HiDPI. The title shows 6-operator FM, the module rate, bend when active, and the voice count. Custom wave (with a thumbnail) and De-click sit in the title.

Under that: the global controls, and a routing diagram (operators 1..6 and OUT, links under the boxes, feedback loops above). The diagram's title is the algorithm picker: `<` / `>` or the wheel steps, click the name or right-click for the list of 32. A feedback loop is drawn dimmed while that operator's feedback is 0.

Then an envelope table, one row per operator, with a small envelope picture, and an oscillator table with a one-cycle picture. Click a routing box to toggle it. Right-click an operator number to reset, copy or paste that operator. Routing is not pasted. Fixed pitch is shown as a note name. Output-to boxes only list higher operators and Out.

Draw only rectangles and text. The pictures are columns of 1-pixel bars.
