#!/bin/sh
# compile-checks all nine JSFX (all sections, REAPER order) with the offline EEL2 checker; writes tests/compile_check.txt
cd "$(dirname "$0")"
[ -x eel/compile_check ] || sh eel/build.sh
R=$(cd .. && pwd)
{
for m in Generator Filter Distortion Reverb DrumSynth SpectraVoice FM PitchShifter WaveShaper; do
  echo "== $m"; rm -rf /tmp/cc_$m
  ./eel/compile_check $(python3 eel/prep.py "$R/SunVox/SunVox_$m.jsfx" /tmp/cc_$m $m "$R/SunVox")
done
} 2>&1 | tee compile_check.txt
