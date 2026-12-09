# Vocal Filter

**SunVox Vocal Filter (port).** Port of `psynths_vocal_filter.cpp`.

Up to five parallel band-passes (RBJ biquads with a constant 0 dB peak). Centre frequency, bandwidth and gain follow the formants of a sung vowel. Four voice types — soprano, alto, tenor, bass — each have a table of five vowels (a e i o u) by five formants (frequency, bandwidth, level).

Vowel (0..256) slides along the five slots Vowel1..Vowel5. Each slot picks one of a, e, i, o, u (the default row is a e i o u). Frequency, bandwidth and level of every formant are interpolated linearly between the neighbouring slots.

Formant width scales table bandwidth (128 = the table's bandwidth). Intensity is added to every formant's level, clipped at 256, before Volume. Formants 1..5 drops the higher formants. A formant whose level rounds to 0 is skipped and its filter state is left as it was.

Channels: stereo (the default) or mono (left input only, copied to both outputs). Random frequency moves each formant by an amount taken from the control, reproducibly from the seed, the voice type, the vowel and the formant index, and mirrors the result at 100 Hz and 8000 Hz. Random frequency 0 is off.

After four seconds of silent input the module goes silent, as in SunVox. SunVox counts whole engine buffers, so the cut can differ by up to one buffer. The tail below that is under about −128 dBFS in the tests. A formant at or above Nyquist (only reachable below about 16 kHz, and only with the random control or a low sample rate) is clamped to 0.49× the sample rate. SunVox's filter can go unstable there. The clamp does not run at 44.1 kHz and above, where formants stay at or below 8000 Hz.

## Sliders

All hidden. Slider n is SunVox controller n−1 for 1..14. Slider 15 is Precision.

| Slider | Name | Range (default) |
|---|---|---|
| 1 | Volume | 0..512 (256) |
| 2 | Formant width | 0..256 (128) |
| 3 | Intensity | 0..256 (128) |
| 4 | Formants | 1..5 (5) |
| 5 | Vowel | 0..256 (0). Position along Vowel1..Vowel5 |
| 6 | Voice type | soprano, alto, tenor, bass |
| 7 | Channels | stereo / mono (mono uses the left input) |
| 8 | Random frequency | 0..1024 (0) |
| 9 | Random seed | 0..32768 (0). Greyed in the panel while random frequency is 0 |
| 10..14 | Vowel1..Vowel5 | a, e, i, o, u |
| 15 | Precision | source order / fast / official build (default) |

## Panel

`@gfx 640 400`, scaled to the window, HiDPI. Extra width goes to the display. At about 1000 logical pixels wide the controls fit on one row.

- Formant display: combined response, log Hz from 60 to 12 kHz or Nyquist, −48..+12 dB. Each formant is a coloured line, a label such as `F1 669`, a dot on the curve and a bandwidth bar. Level 0 is drawn grey. Formants past the Formants count are not drawn. Hover shows frequency and dB.
- Vowel map: the five slots in F1/F2, the path the Vowel control travels, and the current vowel.
- Vowel bar: click or drag for an absolute position. The slots that are blended are underlined in proportion. Under the ticks, the five vowel slots.
- Control grid, plus a readout of the current vowel (for example `u > o 34%`).

The display is computed from the slider values in the panel's own copy of the formant maths, so it does not call the audio-thread functions. It updates when a value changes, including with the transport stopped.
