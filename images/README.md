# Panel renders

Every PNG in this folder is an offline render of a plugin's own `@gfx` drawing code (WDL EEL2, replayed with PIL and Liberation Sans). They are not REAPER screenshots. Fonts and anti-aliasing differ from REAPER. Several of the files say so in a banner along the top.

The renders were produced by `tests/render_gfx*.py`. Names follow `<module>_ui_mock_<state>.png`: default, hover, wide, small, hidpi, and editor states where that module has an editor.

The README uses these as the main views:

| File | What it shows |
|---|---|
| `fmx6_ui_mock.png` | FMX, 6 operators, DX algorithm 5, De-click on |
| `reverbplus_ui_mock.png` | Reverb+ with pre-delay, modulation, shimmer and fade-in engaged |
| `analoggen_ui_mock.png` | Analog Generator, saw plus a detuned second oscillator and a low-pass |
| `spectravoice_ui_mock.png` | SpectraVoice harmonic table |
| `vocalfilter_ui_mock.png` | Vocal Filter, tenor, vowel between u and o |
| `fft_ui_mock.png` | FFT spectrum display and controls. The spectrum in this render is a demo draw, not a captured REAPER analysis |
| `generator_ui_mock.png` | Generator with the drawn waveform editor closed and a drawn wave showing |
| `flanger_ui_mock.png` | Flanger with the LFO sweep display, wet 160, feedback 190, delay 300, LFO unit line |
| `chorus_ui_mock.png` | Chorus (original), Ensemble mode, three voices |
