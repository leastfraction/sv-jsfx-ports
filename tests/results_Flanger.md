# SunVox Flanger port vs official sunvox.so

93 / 93 cases bit-identical (float32 outputs compared with np.array_equal): 89 / 89 against the official sunvox.so, 4 / 4 (rows marked [strict build]) against the strict IEEE build of the unmodified source, because the official library renders rates below 44.1 kHz at 44.1 kHz.

| case | srate | frames | result | max abs diff | differing samples | peak |
|---|---|---|---|---|---|---|
| defaults | 44100 | 88200 | identical | 0 | 0 | 0.886 |
| defaults, tone, block 256 | 44100 | 88200 | identical | 0 | 0 | 0.696 |
| unit 0 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.878 |
| unit 0 freq 64 | 44100 | 110250 | identical | 0 | 0 | 0.871 |
| unit 0 freq 512 | 44100 | 110250 | identical | 0 | 0 | 0.862 |
| unit 1 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.874 |
| unit 1 freq 97 | 44100 | 110250 | identical | 0 | 0 | 0.863 |
| unit 1 freq 500 | 44100 | 110250 | identical | 0 | 0 | 0.866 |
| unit 2 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.839 |
| unit 2 freq 5 | 44100 | 110250 | identical | 0 | 0 | 0.872 |
| unit 2 freq 200 | 44100 | 110250 | identical | 0 | 0 | 0.909 |
| unit 2 freq 512 | 44100 | 110250 | identical | 0 | 0 | 0.860 |
| unit 1 freq 0 | 44100 | 110250 | identical | 0 | 0 | 0.898 |
| unit 3 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.901 |
| unit 3 freq 3 | 44100 | 110250 | identical | 0 | 0 | 0.861 |
| unit 3 freq 64 | 44100 | 110250 | identical | 0 | 0 | 0.871 |
| unit 4 freq 1 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.868 |
| unit 4 freq 2 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.871 |
| unit 4 freq 5 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.863 |
| unit 4 freq 32 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.869 |
| unit 5 freq 1 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.857 |
| unit 5 freq 2 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.898 |
| unit 5 freq 5 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.873 |
| unit 5 freq 32 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.886 |
| unit 6 freq 1 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.863 |
| unit 6 freq 2 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.874 |
| unit 6 freq 5 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.884 |
| unit 6 freq 32 (bpm 125, tpl 6) | 44100 | 132300 | identical | 0 | 0 | 0.885 |
| tempo 60/3 unit 3 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.881 |
| tempo 60/3 unit 4 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.859 |
| tempo 60/3 unit 5 freq 3 | 44100 | 110250 | identical | 0 | 0 | 0.856 |
| tempo 60/3 unit 6 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.857 |
| tempo 140/6 unit 3 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.869 |
| tempo 140/6 unit 4 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.887 |
| tempo 140/6 unit 5 freq 3 | 44100 | 110250 | identical | 0 | 0 | 0.865 |
| tempo 140/6 unit 6 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.863 |
| tempo 200/12 unit 3 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.880 |
| tempo 200/12 unit 4 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.893 |
| tempo 200/12 unit 5 freq 3 | 44100 | 110250 | identical | 0 | 0 | 0.854 |
| tempo 200/12 unit 6 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.865 |
| tempo 90/31 unit 3 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.872 |
| tempo 90/31 unit 4 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.857 |
| tempo 90/31 unit 5 freq 3 | 44100 | 110250 | identical | 0 | 0 | 0.856 |
| tempo 90/31 unit 6 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.871 |
| tempo 300/1 unit 3 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.899 |
| tempo 300/1 unit 4 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.853 |
| tempo 300/1 unit 5 freq 3 | 44100 | 110250 | identical | 0 | 0 | 0.869 |
| tempo 300/1 unit 6 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.876 |
| host tempo 100, tpl 6, unit 3 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.881 |
| host tempo 175, tpl 4, unit 4 freq 1 | 44100 | 110250 | identical | 0 | 0 | 0.880 |
| host tempo 83, tpl 9, unit 5 freq 2 | 44100 | 110250 | identical | 0 | 0 | 0.852 |
| host tempo 240, tpl 6, unit 6 freq 3 | 44100 | 110250 | identical | 0 | 0 | 0.859 |
| waveform sin | 44100 | 110250 | identical | 0 | 0 | 0.864 |
| waveform sin, big amp | 44100 | 110250 | identical | 0 | 0 | 0.854 |
| hsin, amp 256, delay 8 | 44100 | 110250 | identical | 0 | 0 | 0.867 |
| hsin, amp 256, delay 1000 | 44100 | 110250 | identical | 0 | 0 | 0.865 |
| phase 0 (unit 0) | 44100 | 88200 | identical | 0 | 0 | 0.894 |
| phase 64 (unit 0) | 44100 | 88200 | identical | 0 | 0 | 0.860 |
| phase 128 (unit 0) | 44100 | 88200 | identical | 0 | 0 | 0.857 |
| phase 200 (unit 0) | 44100 | 88200 | identical | 0 | 0 | 0.887 |
| phase 256 (unit 0) | 44100 | 88200 | identical | 0 | 0 | 0.872 |
| phase 77 unit ms | 44100 | 88200 | identical | 0 | 0 | 0.886 |
| dry 0 wet 256 fb 256 | 44100 | 88200 | identical | 0 | 0 | 5.490 |
| dry 256 wet 256 fb 200 | 44100 | 88200 | identical | 0 | 0 | 1.639 |
| dry 100 wet 0 fb 0 | 44100 | 88200 | identical | 0 | 0 | 0.195 |
| fb 256, silent tail | 44100 | 132300 | identical | 0 | 0 | 3.045 |
| fb 150, silent tail (decays) | 44100 | 176400 | identical | 0 | 0 | 0.916 |
| response 0, delay target moves | 44100 | 110250 | identical | 0 | 0 | 0.860 |
| response 1, delay target moves | 44100 | 110250 | identical | 0 | 0 | 0.872 |
| response 7, delay target moves | 44100 | 110250 | identical | 0 | 0 | 0.862 |
| response 64, delay target moves | 44100 | 110250 | identical | 0 | 0 | 0.872 |
| response 256, delay target moves | 44100 | 110250 | identical | 0 | 0 | 0.872 |
| response 1, delay 1000 -> 8 | 44100 | 110250 | identical | 0 | 0 | 0.882 |
| mid-run changes of everything | 44100 | 110250 | identical | 0 | 0 | 1.075 |
| unit changes mid-run (tick units) | 44100 | 110250 | identical | 0 | 0 | 0.906 |
| phase set while running (unit 2) | 44100 | 88200 | identical | 0 | 0 | 0.847 |
| sample rate 22050, defaults [strict build] | 22050 | 33075 | identical | 0 | 0 | 0.852 |
| sample rate 22050, unit line, resp 30 [strict build] | 22050 | 44100 | identical | 0 | 0 | 1.096 |
| sample rate 32000, defaults [strict build] | 32000 | 48000 | identical | 0 | 0 | 0.875 |
| sample rate 32000, unit line, resp 30 [strict build] | 32000 | 64000 | identical | 0 | 0 | 1.105 |
| sample rate 48000, defaults | 48000 | 72000 | identical | 0 | 0 | 0.868 |
| sample rate 48000, unit line, resp 30 | 48000 | 96000 | identical | 0 | 0 | 1.064 |
| sample rate 88200, defaults | 88200 | 132300 | identical | 0 | 0 | 0.885 |
| sample rate 88200, unit line, resp 30 | 88200 | 176400 | identical | 0 | 0 | 1.214 |
| sample rate 96000, defaults | 96000 | 144000 | identical | 0 | 0 | 0.878 |
| sample rate 96000, unit line, resp 30 | 96000 | 192000 | identical | 0 | 0 | 1.086 |
| sample rate 192000, defaults | 192000 | 288000 | identical | 0 | 0 | 0.882 |
| sample rate 192000, unit line, resp 30 | 192000 | 384000 | identical | 0 | 0 | 1.173 |
| note-on restarts the LFO (phase 0) | 44100 | 88200 | identical | 0 | 0 | 0.878 |
| note-on restarts the LFO (phase 100, unit ms) | 44100 | 88200 | identical | 0 | 0 | 0.871 |
| note-on with tick unit (phase set after the speed change) | 44100 | 88200 | identical | 0 | 0 | 0.856 |
| random mix 1 | 44100 | 88200 | identical | 0 | 0 | 2.068 |
| random mix 2 | 44100 | 88200 | identical | 0 | 0 | 0.659 |

fast (double) mode vs official: max abs diff 1.19e-07
