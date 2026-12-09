#!/bin/sh
# Vocal filter (psynths_vocal_filter.cpp) reference renderers, kept separate from build.sh / build_fmx.sh so the other
# ports' references are untouched. svref_vocal.cpp = svref.cpp + the vfilter handler. Same flags as build.sh.
set -e
cd "$(dirname "$0")"
S=../sunvox_lib/sunvox_lib
P=$S/lib_sunvox/psynth
mkdir -p gen
[ -f gen/svref_resampler.cpp ] || { echo '#include "psynth_net.h"'; awk '/^PS_STYPE\* psynth_get_temp_buf/{on=1} /^void psynth_new_chunk\( uint mod_num, uint num, size_t size/{on=0} on' $P/psynth_net.cpp; } > gen/svref_resampler.cpp
DEF="-DPS_STYPE_FLOAT32 -DOS_LINUX -DOS_UNIX -DARCH_X86_64 -DSUNVOX_LIB -DNOVIDEO -DNOVCAP -DNOLIST -DNOFILEUTILS -DNOIMAGEFORMATS -DNOMIDI -DCOLOR16BITS"
DEF="$DEF -DSUNVOX_ENGINE_VERSION_FOR_REF=0x02010403"
INC="-I$S/lib_sundog -I$S/lib_sunvox -I$P -I$S/lib_dsp"
SRC="svref_vocal.cpp gen/svref_resampler.cpp $P/psynths_vocal_filter.cpp $P/psynth_dsp.cpp $S/lib_dsp/dsp_tables.cpp"
# stubs in svref_vocal.cpp reference the other handlers; link tiny stand-ins for them
cat > gen/svref_vocal_stubs.cpp <<'EOS'
#include "psynth.h"
#define H(n) PS_RETTYPE n( PSYNTH_MODULE_HANDLER_PARAMETERS ) { return 0; }
H(psynth_generator) H(psynth_filter) H(psynth_distortion) H(psynth_reverb) H(psynth_drumsynth) H(psynth_spectravoice) H(psynth_fm) H(psynth_pitch_shifter) H(psynth_waveshaper)
EOS
SRC="$SRC gen/svref_vocal_stubs.cpp"
g++ -w -O2 -ffp-contract=off $DEF $INC $SRC -lm -o svref_vocal_strict
g++ -w -O3 -ffast-math -m64 $DEF $INC $SRC -lm -o svref_vocal_fast
echo built svref_vocal_strict svref_vocal_fast
sed -e '1s#^#/* svofficial_vocal.c: standalone copy of svofficial.c (taken 2026-12-02) with module "vocal_filter" -> "Vocal filter". */\n#' \
    -e 's#^    const char\* mtype = !strcmp(module, "filter")#    const char* mtype = !strcmp(module, "vocal_filter") ? "Vocal filter" : !strcmp(module, "filter")#' official/svofficial.c > official/svofficial_vocal.c
grep -c '"Vocal filter"' official/svofficial_vocal.c
gcc -O2 -w official/svofficial_vocal.c -ldl -o official/svofficial_vocal
echo built official/svofficial_vocal
