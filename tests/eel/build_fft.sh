#!/bin/sh
# builds the offline JSFX runner with REAPER's native fft() available (jsfx_run_fft; the FFT port's fast mode uses it)
set -e
cd "$(dirname "$0")"
WDL=${WDL:-"$HOME/.cache/wdl"}
E2=$WDL/WDL/eel2
SRC="$E2/nseel-compiler.c $E2/nseel-eval.c $E2/nseel-ram.c $E2/nseel-yylex.c $E2/nseel-cfunc.c $E2/nseel-caltab.c $E2/nseel-lextab.c $WDL/WDL/fft.c"
gcc -O2 -w -DWDL_FFT_REALSIZE=8 -DEEL_TARGET_PORTABLE -I$E2 -I$E2/.. jsfx_run_fft.c $SRC -lm -o jsfx_run_fft
gcc -O2 -w -DWDL_FFT_REALSIZE=8 -DEEL_TARGET_PORTABLE -I$E2 -I$E2/.. gfx_run_fft.c $SRC -lm -o gfx_run_fft
echo built jsfx_run_fft gfx_run_fft
