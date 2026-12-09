#!/usr/bin/env python3
"""Generates SunVox/SunVox_ReverbPlus.jsfx from tools/reverbplus_template.jsfx + tools/reverbplus_ui.eel.
Generated: the 26 hidden sliders (1-11 = SunVox Reverb controllers as in SunVox_Reverb.jsfx, 12-26 = extensions), the UI
metadata and the slider dispatch functions (ui_read / ui_write / ui_notify / ui_chg / ui_desc / ui_lbl).
usage: python3 tools/build_reverbplus.py [SH_G]"""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHG = sys.argv[1] if len(sys.argv) > 1 else open(os.path.join(R, 'tools/reverbplus_shg.txt')).read().strip()
PREC = 'bit-exact: source order (strict IEEE build),fast (double),bit-exact: official SunVox x86_64 build (-ffast-math order)'
MODE = 'HQ,HQmono,LQ,LQmono'; APF = 'off,on,on (improved)'; OFF = 'off,on'
INT = '+12 (octave),+7 (fifth),+12 & +7,+5 (fourth),-12 (octave down),+24 (2 octaves),-12 & +12'
# n: var, default, min, max, labels, name, wheel step, fmt (0 plain, 1 ms, 2 %, 3 Hz/20, 4 Hz)
S = {1: ('sv_dry', 256, 0, 256, None, 'Dry', 4, 0), 2: ('sv_wet', 40, 0, 256, None, 'Wet', 4, 0),
     3: ('sv_fb', 256, 0, 256, None, 'Feedback', 4, 0), 4: ('sv_damp', 128, 0, 256, None, 'Damp', 4, 0),
     5: ('sv_width', 256, 0, 256, None, 'Stereo width', 4, 0), 6: ('sv_freeze', 0, 0, 1, OFF, 'Freeze', 1, 0),
     7: ('sv_mode', 0, 0, 3, MODE, 'Mode', 1, 0), 8: ('sv_allpass', 1, 0, 2, APF, 'All-pass filter', 1, 0),
     9: ('sv_room', 16, 0, 128, None, 'Room size', 1, 0), 10: ('sv_seed', 0, 0, 32768, None, 'Random seed', 64, 0),
     11: ('sv_prec', 2, 0, 2, PREC, 'Precision', 1, 0),
     12: ('sv_pre', 0, 0, 500, None, 'Pre-delay', 5, 1), 13: ('sv_mrate', 10, 1, 100, None, 'Mod rate', 1, 3),
     14: ('sv_mdep', 0, 0, 100, None, 'Mod depth', 2, 2), 15: ('sv_sha', 0, 0, 100, None, 'Shimmer amount', 2, 2),
     16: ('sv_shi', 0, 0, 6, INT, 'Shimmer interval', 1, 0), 17: ('sv_sht', 65, 0, 100, None, 'Shimmer tone', 2, 2),
     18: ('sv_shlo', 120, 20, 500, None, 'Shimmer low cut', 5, 4), 19: ('sv_shw', 80, 30, 150, None, 'Shimmer window', 2, 1),
     20: ('sv_lod', 0, 0, 100, None, 'Low damp', 2, 2), 21: ('sv_lof', 200, 40, 800, None, 'Low damp freq', 10, 4),
     22: ('sv_hid', 0, 0, 100, None, 'High damp', 2, 2), 23: ('sv_hold', 0, 0, 1, OFF, 'Hold', 1, 0),
     24: ('sv_duck', 0, 0, 100, None, 'Duck amount', 2, 2), 25: ('sv_dr', 400, 50, 2000, None, 'Duck release', 20, 1),
     26: ('sv_shfade', 0, 0, 10000, None, 'Shimmer fade-in', 50, 5)}
NS = len(S)
SETS = {MODE: 1, APF: 2, PREC: 3, OFF: 4, INT: 5}
SHORT = {PREC: 'source,fast,official', INT: '+12,+7,+12 & +7,+5,-12,+24,-12 & +12'}
DESC = {1: 'Dry: level of the unprocessed input (0-256, 256 = full)',
        2: 'Wet: level of the reverb (0-256, default 40). Mode / all-pass change the internal gain as in SunVox',
        3: 'Feedback: reverb decay, comb feedback (179 + 71 x fb / 256) / 256; 256 = very long tail',
        4: 'Damp: one-pole low-pass inside the combs (SunVox); higher = darker, faster-dying highs',
        5: 'Stereo width: 256 = full stereo, 0 = mono',
        6: 'Freeze (SunVox): feedback 1 and no damping, but the input still feeds the reverb. See Hold for a true freeze',
        7: 'Mode: HQ / HQ mono (left input only) / LQ (half the filters) / LQ mono',
        8: 'All-pass filter: off / on / on (improved), as in SunVox',
        9: 'Room size: scales every delay length (1-128, 16 = classic Freeverb)',
        10: 'Random seed: 0 = classic Freeverb lengths, otherwise pseudo-random lengths',
        11: 'Precision: bit-exact source order / fast (double) / bit-exact official SunVox build. Only matters while no extension is active',
        12: 'Pre-delay: delays the signal going into the reverb (0-500 ms); the dry signal is not delayed',
        13: 'Mod rate: speed of the delay-length modulation (0.05-5 Hz)',
        14: 'Mod depth: modulates every comb delay (up to 10 ms, each comb out of phase) for a lush, moving tail; 0 = off',
        15: 'Shimmer amount: how much pitch-shifted tail is fed back into the reverb (0-100%); each pass climbs by the interval',
        16: 'Shimmer interval: +12 octave, +7 fifth, +12 & +7 (both), +5 fourth, -12 octave down, +24, -12 & +12',
        17: 'Shimmer tone: low-pass of the shimmer path (0 = 800 Hz, 100 = 20 kHz); lower = softer, less fizz',
        18: 'Shimmer low cut: high-pass in front of the shifter (20-500 Hz) keeps bass out of the climbing loop',
        19: 'Shimmer window: shifter grain length (30-150 ms); longer = smoother, smearier; shorter = tighter, more flutter',
        20: 'Low damp: in-loop low cut (0-100%); how fast the bass dies away relative to the mids',
        21: 'Low damp frequency: crossover of the low damping (40-800 Hz)',
        22: 'High damp: extra in-loop low-pass (0-100%, 20 kHz down to 3 kHz) on top of Damp; each trip around the loop gets darker',
        23: 'Hold: infinite freeze. The input and shimmer are muted, feedback = 1, damping bypassed; the tail sustains forever',
        24: 'Duck amount: lowers the wet signal while the dry input is playing (0-100%); the tail returns when you stop',
        25: 'Duck release: how long the reverb takes to come back after the input stops (50-2000 ms)',
        26: 'Shimmer fade-in: after a quiet gap (350 ms below -50 dBFS), new shimmer swells from silence to full over this time (0-10 s, smooth S-curve); 0 = immediate. Shimmer already in the tail is not cut'}
sl = []; meta = []; rd = []; wr = []; nt = []; chg = []; lbl = []
for n in range(1, NS + 1):
    var, d, mn, mx, labs, name, st, fm = S[n]
    sl.append('slider%d:%s=%d<%d,%d,1%s>-%s' % (n, var, d, mn, mx, '{%s}' % labs if labs else '', name))
    meta.append('UMIN[%d]=%d;UMAX[%d]=%d;UDEF[%d]=%d;UST[%d]=%d;UL[%d]=%d;UF[%d]=%d;' % (n, mn, n, mx, n, d, n, st, n, SETS[labs] if labs else 0, n, fm))
    rd.append('UV[%d] = %s;' % (n, var))
    wr.append('id === %d ? ( %s = v );' % (n, var))
    nt.append('id === %d ? ( e ? slider_automate(%s, 1) : slider_automate(%s) );' % (n, var, var))
    chg.append('id === %d ? sliderchange(%s);' % (n, var))
ds = ['id === %d ? strcpy(s, "%s") :' % (i, v) for i, v in DESC.items()] + ['strcpy(s, "");']
for labs, k in SETS.items():
    for i, l in enumerate(SHORT.get(labs, labs).split(',') if labs not in (INT,) else INT.split(',')):
        lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
# short interval labels for the cell (last set 6 = short)
for i, l in enumerate(SHORT[INT].split(',')): lbl.append('set === 6 && v === %d ? strcpy(s, "%s");' % (i, l))
nm = ['id === %d ? strcpy(s, "%s") :' % (n, S[n][5]) for n in S] + ['strcpy(s, "");']
funcs = ('function ui_nm(id, s) (\n  ' + '\n  '.join(nm) + '\n);\n'
         'function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) (\n  ' + '\n  '.join(wr) + '\n);\n'
         'function ui_notify(id, e) (   // slider_automate(var) = touch / change, (var, 1) = end touch\n  ' + '\n  '.join(nt) + '\n);\n'
         'function ui_chg(id) ( ' + ' '.join(chg) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n'
         'function ui_lbl(set, v, s) (\n  ' + '\n  '.join(lbl) + '\n);\n')
T = open(os.path.join(R, 'tools/reverbplus_template.jsfx')).read()
T = T.replace('//@@SLIDERS@@', '\n'.join(sl)).replace('//@@SHG@@', SHG)
T = T.replace('//@@UIMETA@@', '\n'.join(meta)).replace('//@@UIFUNCS@@', funcs)
ui = os.path.join(R, 'tools/reverbplus_ui.eel')
T = T.replace('//@@UICODE@@', open(ui).read() if os.path.exists(ui) else 'function ui_frame() ( 0; );')
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
T = T.rstrip('\n') + '\n// Reverb+ extensions (pre-delay, shimmer, modulation, in-loop tone, hold, ducking, panel) are NOT part of SunVox.\n'
assert '//@@' not in T
out = os.path.join(R, 'SunVox/SunVox_ReverbPlus.jsfx')
open(out, 'w').write(T)
print('wrote %s (%d lines, %d bytes) SH_G=%s' % (out, T.count('\n'), len(T), SHG))
