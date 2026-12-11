#!/bin/sh
# Flanger (psynths_flanger.cpp) reference renderers, kept separate from build.sh / build_fmx.sh / build_vocal.sh so the other
# ports' references are untouched. svref_flanger.cpp = svref.cpp + the flanger handler. Same flags as build.sh.
# ${CXX:-g++} builds the strict / fast references; any C++ compiler with -ffp-contract=off semantics works (for example clang, also via zig).
# Also builds official/svofficial_flanger = svofficial.c with module "flanger" -> "Flanger" and `speed bpm tpl` / `speed t bpm tpl`
# sent as the BPM (0x1F) and speed (0x0F) pattern effects, so the tempo units can be compared with the real sunvox.so.
set -e
cd "$(dirname "$0")"
S=../sunvox_lib/sunvox_lib
P=$S/lib_sunvox/psynth
mkdir -p gen
[ -f gen/svref_resampler.cpp ] || { echo '#include "psynth_net.h"'; awk '/^PS_STYPE\* psynth_get_temp_buf/{on=1} /^void psynth_new_chunk\( uint mod_num, uint num, size_t size/{on=0} on' $P/psynth_net.cpp; } > gen/svref_resampler.cpp
DEF="-DPS_STYPE_FLOAT32 -DOS_LINUX -DOS_UNIX -DARCH_X86_64 -DSUNVOX_LIB -DNOVIDEO -DNOVCAP -DNOLIST -DNOFILEUTILS -DNOIMAGEFORMATS -DNOMIDI -DCOLOR16BITS"
DEF="$DEF -DSUNVOX_ENGINE_VERSION_FOR_REF=0x02010403"
INC="-I$S/lib_sundog -I$S/lib_sunvox -I$P -I$S/lib_dsp"
SRC="svref_flanger.cpp gen/svref_resampler.cpp $P/psynths_flanger.cpp $P/psynth_dsp.cpp $S/lib_dsp/dsp_tables.cpp"
cat > gen/svref_flanger_stubs.cpp <<'EOS'
#include "psynth.h"
#define H(n) PS_RETTYPE n( PSYNTH_MODULE_HANDLER_PARAMETERS ) { return 0; }
H(psynth_generator) H(psynth_filter) H(psynth_distortion) H(psynth_reverb) H(psynth_drumsynth) H(psynth_spectravoice) H(psynth_fm) H(psynth_pitch_shifter) H(psynth_waveshaper) H(psynth_vfilter)
EOS
SRC="$SRC gen/svref_flanger_stubs.cpp"
${CXX:-g++} -w -O2 -ffp-contract=off $DEF $INC $SRC -lm -o svref_flanger_strict
${CXX:-g++} -w -O3 -ffast-math -m64 $DEF $INC $SRC -lm -o svref_flanger_fast
echo built svref_flanger_strict svref_flanger_fast
gcc -O2 -w official/svofficial_flanger.c -ldl -o official/svofficial_flanger
echo built official/svofficial_flanger
