# SunVox Chorus (original) offline tests

25 / 25 checks passed (`python3 tests/test_chorus.py`).

| check | result | detail |
|---|---|---|
| stability: 15 extreme combinations finite, no float32 subnormals | OK | peak 1.45 |
| decay: 11 s of silence after noise -> exact silence, no subnormals | OK | last-second peak 0 |
| hiss 40 %: tail is only the faint hiss (below -60 dBFS) | OK | -74.3 dBFS |
| mono compatibility: L + R == dry gain x (dry L + dry R), 15 cases | OK | max diff 5.6e-17 |
| depth 0: output == dry input (wet fully faded out) | OK | max diff 0 |
| depth taper (mode II): monotonic, 10 % tiny, 50 % ~ nominal 3.7 ms, top capped | OK | 10%: sweep 0.15 ms, 0.4 c; 25%: sweep 0.92 ms, 2.8 c; 50%: sweep 3.63 ms, 10.8 c; 75%: sweep 6.31 ms, 18.7 c; 100%: sweep 6.89 ms, 20.4 c (50 %: the pitch cap trims II by ~2 %) |
| pitch cap: depth 100 at the fastest / deepest settings stays <= ~21 cents | OK | worst 20.6 cents |
| ensemble: voices 1 and 2 differ (120 deg apart) | OK | max /d1 - d2/ 1.44 ms |
| mode I slow LFO at ~0.51 Hz, delay 1.66 - 5.36 ms | OK | 0.50 Hz, 1.66 - 5.35 ms |
| I+II: slow sweep plus a fast shimmer (vibrato component present) | OK | sweep 3.06 ms, shimmer +/-0.048 ms |
| sample rate: tap delay (ms) vs time identical at 44.1 / 48 / 96 kHz | OK | max diff 0.0000 ms |
| sample rate: wet response within 0.5 dB up to 6 kHz at 44.1 / 48 / 96 kHz | OK | 44.1k: -3.5 -2.0 -1.9 -1.9 -2.2 -7.7 -28.7 dB at 0.1/0.3/1/3/6/9/12 kHz; max dev 0.14 dB |
| BBD low-pass: 9 kHz default, >= 20 dB down at 12 kHz vs 1 kHz | OK | 1k -1.9, 6k -2.2, 12k -28.7 dB |
| wet high-pass: 100 Hz at least 3 dB below 1 kHz (80 Hz default) | OK | 100 Hz -3.5, 300 Hz -2.0 dB |
| tempo sync: host 120 BPM, 4 lines = 1 beat, minimum on the beat | OK | LFO 2.00 Hz (expect 2.00), min at beat phase 0.000 |
| tempo sync: host 100 BPM, 4 lines = 1 beat, minimum on the beat | OK | LFO 1.67 Hz (expect 1.67), min at beat phase 0.000 |
| tempo sync: Tempo slider 140 BPM, 4 lines = 1 beat, minimum on the beat | OK | LFO 2.33 Hz (expect 2.33), min at beat phase 0.000 |
| tempo sync: starting the song half a beat later shifts the LFO by half a beat | OK | max diff 0.0000 ms |
| Set LFO phase 128 starts the sweep half a cycle on (max instead of min) | OK | start 5.35 vs 1.66 ms |
| note-on restarts the slow LFO (Restart on note = on); MIDI passed through | OK | delay at note 1.66 ms (before 3.37), midisend=3 |
| bypass on: output == input | OK | max diff 0 |
| bypass switch is a crossfade (no step) | OK | max sample step 0.987 (input steps up to ~1) |
| block size 1 / 64 / 1000: identical output | OK |  |
| mode + depth jump glides (Response): no click | OK | max 2nd difference 0.0006 vs 0.0006 before |
| CPU (interpreter, stereo 44.1 kHz) | OK | default (I) 17.6x realtime; Ensemble + compander + hiss + saturation 14.5x realtime |
