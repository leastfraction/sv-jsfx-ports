#!/bin/sh
# FMX (psynths_fm2.cpp + psynths_adsr.cpp) reference renderers, kept separate from build.sh so the other ports'
# references are untouched. svref_fmx.cpp = svref.cpp + fm2 handler, 256 controllers, handler-before-store order
# for controller events (as psynth_net), psynth_net's max_buf_size (capture length) and the base wavetable
# (psynth_get_base_wavetable extracted VERBATIM from psynth_net.cpp into gen/svref_basewave.cpp).
set -e
cd "$(dirname "$0")"
S=../sunvox_lib/sunvox_lib
P=$S/lib_sunvox/psynth
mkdir -p gen
[ -f gen/svref_resampler.cpp ] || { echo '#include "psynth_net.h"'; awk '/^PS_STYPE\* psynth_get_temp_buf/{on=1} /^void psynth_new_chunk\( uint mod_num, uint num, size_t size/{on=0} on' $P/psynth_net.cpp; } > gen/svref_resampler.cpp
awk '/^PS_STYPE\* psynth_get_base_wavetable\(\)/{on=1} on{print} on&&/^}/{exit}' $P/psynth_net.cpp > gen/svref_basewave.cpp
DEF="-DPS_STYPE_FLOAT32 -DOS_LINUX -DOS_UNIX -DARCH_X86_64 -DSUNVOX_LIB -DNOVIDEO -DNOVCAP -DNOLIST -DNOFILEUTILS -DNOIMAGEFORMATS -DNOMIDI -DCOLOR16BITS"
DEF="$DEF -DSUNVOX_ENGINE_VERSION_FOR_REF=0x02010403"
INC="-I$S/lib_sundog -I$S/lib_sunvox -I$P -I$S/lib_dsp"
SRC="svref_fmx.cpp gen/svref_resampler.cpp $P/psynths_generator.cpp $P/psynths_filter.cpp $P/psynths_distortion.cpp $P/psynths_reverb.cpp $P/psynths_dc_blocker.cpp $P/psynths_drumsynth.cpp $P/psynth_dsp.cpp $S/lib_dsp/dsp_tables.cpp"
SRC="$SRC $P/psynths_spectravoice.cpp $P/psynths_fm.cpp $P/psynths_pitch_shifter.cpp $S/lib_dsp/dsp_functions.cpp $P/psynths_fm2.cpp $P/psynths_adsr.cpp"
g++ -w -O2 -ffp-contract=off $DEF $INC $SRC -lm -o svref_fmx_strict
g++ -w -O3 -ffast-math -m64 $DEF $INC $SRC -lm -o svref_fmx_fast
echo built svref_fmx_strict svref_fmx_fast
gcc -O2 -w official/svofficial_fmx.c -ldl -o official/svofficial_fmx
echo built official/svofficial_fmx
