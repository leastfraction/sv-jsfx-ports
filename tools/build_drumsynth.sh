#!/bin/sh
# Rebuilds SunVox/SunVox_DrumSynth.jsfx = tools/drum_template.jsfx + note presets translated from the C source + MIT notice
cd "$(dirname "$0")/.." || exit 1
python3 tools/drum_noteon_gen.py sunvox_lib/sunvox_lib/lib_sunvox/psynth/psynths_drumsynth.cpp > /tmp/drum_noteon.eel || exit 1
python3 - <<'PY'
t = open('tools/drum_template.jsfx').read()
g = '\n'.join('  ' + l for l in open('/tmp/drum_noteon.eel').read().splitlines())
open('SunVox/SunVox_DrumSynth.jsfx', 'w').write(t.replace('//@@NOTEON@@', g) + open('tools/mit_footer.txt').read())
PY
echo "wrote SunVox/SunVox_DrumSynth.jsfx"
