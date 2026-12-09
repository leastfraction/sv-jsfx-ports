#!/bin/sh
# Builds two reference renderers from the unmodified SunVox module sources:
#   svref_strict : -O2, IEEE-strict float (no fast-math, no FP contraction)
#   svref_fast   : -O3 -ffast-math -m64 (the flags lib_sundog/sundog_makefile.inc uses for x86_64 release builds)
# psynth_net.cpp is too entangled to link, so the temp-buffer + stream-resampler functions DrumSynth needs are
# extracted VERBATIM from it into build/svref_resampler.cpp (see the awk line).
set -e
cd "$(dirname "$0")"
S=../sunvox_lib/sunvox_lib
P=$S/lib_sunvox/psynth
mkdir -p gen
{ echo '#include "psynth_net.h"'; awk '/^PS_STYPE\* psynth_get_temp_buf/{on=1} /^void psynth_new_chunk\( uint mod_num, uint num, size_t size/{on=0} on' $P/psynth_net.cpp; } > gen/svref_resampler.cpp
DEF="-DPS_STYPE_FLOAT32 -DOS_LINUX -DOS_UNIX -DARCH_X86_64 -DSUNVOX_LIB -DNOVIDEO -DNOVCAP -DNOLIST -DNOFILEUTILS -DNOIMAGEFORMATS -DNOMIDI -DCOLOR16BITS"
DEF="$DEF -DSUNVOX_ENGINE_VERSION_FOR_REF=0x02010403"
INC="-I$S/lib_sundog -I$S/lib_sunvox -I$P -I$S/lib_dsp"
SRC="svref.cpp gen/svref_resampler.cpp $P/psynths_generator.cpp $P/psynths_filter.cpp $P/psynths_distortion.cpp $P/psynths_reverb.cpp $P/psynths_dc_blocker.cpp $P/psynths_drumsynth.cpp $P/psynth_dsp.cpp $S/lib_dsp/dsp_tables.cpp"
SRC="$SRC $P/psynths_spectravoice.cpp $P/psynths_fm.cpp $P/psynths_pitch_shifter.cpp $P/psynths_waveshaper.cpp $S/lib_dsp/dsp_functions.cpp"
g++ -w -O2 -ffp-contract=off $DEF $INC $SRC -lm -o svref_strict
g++ -w -O3 -ffast-math -m64 $DEF $INC $SRC -lm -o svref_fast
echo built svref_strict svref_fast
# renderer that drives the OFFICIAL prebuilt library (sunvox_lib/linux/lib_x86_64/sunvox.so) through its C API
gcc -O2 -w official/svofficial.c -ldl -o official/svofficial
echo built official/svofficial
