#!/bin/sh
# FFT (psynths_fft.cpp) reference renderers, kept separate from build.sh so the other ports' references are untouched.
# svref_fft.cpp = svref.cpp + the fft handler. Builds svref_fft_strict / svref_fft_fast (unmodified psynths_fft.cpp,
# dsp_functions.cpp fft() + dsp_window_function) and official/svofficial_fft (svofficial.c with module fft -> "FFT").
set -e
cd "$(dirname "$0")"
S=../sunvox_lib/sunvox_lib
P=$S/lib_sunvox/psynth
mkdir -p gen
[ -f gen/svref_resampler.cpp ] || { echo '#include "psynth_net.h"'; awk '/^PS_STYPE\* psynth_get_temp_buf/{on=1} /^void psynth_new_chunk\( uint mod_num, uint num, size_t size/{on=0} on' $P/psynth_net.cpp; } > gen/svref_fft_resampler.cpp
[ -f gen/svref_resampler.cpp ] && cp gen/svref_resampler.cpp gen/svref_fft_resampler.cpp
DEF="-DPS_STYPE_FLOAT32 -DOS_LINUX -DOS_UNIX -DARCH_X86_64 -DSUNVOX_LIB -DNOVIDEO -DNOVCAP -DNOLIST -DNOFILEUTILS -DNOIMAGEFORMATS -DNOMIDI -DCOLOR16BITS"
DEF="$DEF -DSUNVOX_ENGINE_VERSION_FOR_REF=0x02010403"
INC="-I$S/lib_sundog -I$S/lib_sunvox -I$P -I$S/lib_dsp"
SRC="svref_fft.cpp gen/svref_fft_resampler.cpp $P/psynths_fft.cpp $P/psynth_dsp.cpp $S/lib_dsp/dsp_tables.cpp $S/lib_dsp/dsp_functions.cpp"
g++ -w -O2 -ffp-contract=off $DEF $INC $SRC -lm -o svref_fft_strict
g++ -w -O3 -ffast-math -m64 $DEF $INC $SRC -lm -o svref_fft_fast
echo built svref_fft_strict svref_fft_fast
sed 's/!strcmp(module, "fm") ? "FM"/!strcmp(module, "fm") ? "FM" : !strcmp(module, "fft") ? "FFT"/' official/svofficial.c > official/svofficial_fft.c
gcc -O2 -w official/svofficial_fft.c -ldl -o official/svofficial_fft
echo built official/svofficial_fft
