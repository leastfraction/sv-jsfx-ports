#!/bin/sh
# builds the EEL2 compile checker and the offline JSFX runner from WDL (portable target)
set -e
cd "$(dirname "$0")"
WDL=${WDL:-"$HOME/.cache/wdl"}
[ -d "$WDL/WDL/eel2" ] || git clone --depth 1 https://github.com/justinfrankel/WDL.git "$WDL"
E2=$WDL/WDL/eel2
SRC="$E2/nseel-compiler.c $E2/nseel-eval.c $E2/nseel-ram.c $E2/nseel-yylex.c $E2/nseel-cfunc.c $E2/nseel-caltab.c $E2/nseel-lextab.c"
gcc -O2 -w -DEEL_TARGET_PORTABLE -I$E2 -I$E2/.. jsfx_run.c $SRC -lm -o jsfx_run
gcc -O2 -w -DEEL_TARGET_PORTABLE -I$E2 -I$E2/.. gfx_run.c $SRC -lm -o gfx_run
gcc -O2 -w -DEEL_TARGET_PORTABLE -I$E2 -I$E2/.. compile_check.c $SRC -lm -o compile_check
echo built jsfx_run gfx_run compile_check
