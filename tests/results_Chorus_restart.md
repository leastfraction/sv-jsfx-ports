# SunVox Chorus: Restart on note toggle + restart crossfade

10 / 10 checks passed (`python3 tests/test_chorus_restart.py`).

| check | result | detail |
|---|---|---|
| toggle off (default): output with MIDI == without MIDI == v1, every mode, 44.1 + 96 kHz | OK | 10 / 10 identical |
| MIDI pass-through with the toggle off (6 events incl. note-off and CC) | OK |  |
| toggle on: note-on restarts the slow LFO (probe: phase 0 at the note), MIDI passed through | OK | phase before 0.347, at note 0.000, midisend 1 |
| restart click: worst high-frequency click energy ratio, before (v1) vs after (v2, 8 ms crossfade), 5 modes x 2 depths x 3 rates x 3 notes | OK | before worst 8.63 (median 2.80), after worst 0.89 (median 0.40); worst step in the difference signal before 0.1873, after 0.0565 |
| from 60 ms after the restart (crossfade + wet high-pass decay) v2 == v1 restarted output | OK | max diff 1e-11 |
| during the crossfade the output is a blend (differs from the hard restart) | OK | max diff 0.164 |
| rapid retriggers (gaps 1-20 ms, 6 notes, chords on one sample, note-off), all modes: no click | OK | 25 runs, worst HF ratio 0.84 |
| mono compatibility kept through restarts | OK | max diff 1.1e-16 |
| block size 1 / 64 / 1000 with restarts: identical output | OK |  |
| toggling the switch during playback: finite, bounded | OK | peak 0.76 |
