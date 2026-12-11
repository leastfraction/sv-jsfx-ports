#!/usr/bin/env python3
"""Generates SunVox/SunVox_Flanger.jsfx from tools/flanger_template.jsfx + tools/flanger_ui.eel.
Generated: the 13 hidden sliders (1-10 = SunVox Flanger controllers, 11-13 = extensions), the UI metadata and the slider dispatch
functions (ui_read / ui_write / ui_notify / ui_chg / ui_desc / ui_lbl / ui_nm).   usage: python3 tools/build_flanger.py"""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WAVE = 'hsin,sin'; UNIT = 'Hz*0.05,ms,Hz,tick,line,line/2,line/3'; PREC = 'bit-exact (float32 as SunVox),fast (double)'
# n: var, default, min, max, labels, name, wheel step, fmt (0 plain, 6 LFO freq with unit text, 7 tempo)
S = {1: ('sv_dry', 256, 0, 256, None, 'Dry', 4, 0), 2: ('sv_wet', 128, 0, 256, None, 'Wet', 4, 0),
     3: ('sv_fb', 128, 0, 256, None, 'Feedback', 4, 0), 4: ('sv_delay', 200, 8, 1000, None, 'Delay', 5, 0),
     5: ('sv_resp', 2, 0, 256, None, 'Response', 1, 0), 6: ('sv_lfof', 8, 0, 512, None, 'LFO freq', 1, 6),
     7: ('sv_lfoa', 32, 0, 256, None, 'LFO amp', 2, 0), 8: ('sv_lfow', 0, 0, 1, WAVE, 'LFO waveform', 1, 0),
     9: ('sv_lfop', 0, 0, 256, None, 'Set LFO phase', 2, 0), 10: ('sv_lfou', 0, 0, 6, UNIT, 'LFO freq unit', 1, 0),
     11: ('sv_bpm', 0, 0, 400, None, 'Tempo', 1, 7), 12: ('sv_tpl', 6, 1, 31, None, 'Ticks per line', 1, 0),
     13: ('sv_prec', 0, 0, 1, PREC, 'Precision', 1, 0)}
NS = len(S)
SETS = {WAVE: 1, UNIT: 2, PREC: 3}
SHORT = {PREC: 'bit-exact,fast'}
DESC = {1: 'Dry: level of the unprocessed input (0-256, 256 = full)',
        2: 'Wet: level of the delayed (flanged) signal (0-256, default 128)',
        3: 'Feedback: how much of the delayed signal is fed back into the delay line (0-256); more = stronger, ringing notches',
        4: 'Delay: centre of the delay sweep, 8-1000 = position in a 1/64 s line (1000 = 15.3 ms, default 200 = 3 ms)',
        5: 'Response: how fast the current delay moves to the LFO target (0 = frozen, small = smooth, 256 = instant)',
        6: 'LFO freq: speed of the sweep, in the unit chosen by LFO freq unit (0 = stopped for the ms / tick / line units)',
        7: 'LFO amp: depth of the sweep in delay units (0-256); the centre is moved so that the sweep stays inside 8-1000',
        8: 'LFO waveform: hsin = half sine (always positive, smooth), sin = full sine around the Delay value',
        9: 'Set LFO phase: moving it sets the LFO phase (0-256 = one cycle); every MIDI note-on restarts the LFO at this phase',
        10: 'LFO freq unit: Hz*0.05 (steps of 0.049 Hz), ms (period), Hz, tick / line / line/2 / line/3 (period in song ticks / lines)',
        11: 'Tempo (not in SunVox): BPM for the tick / line units; 0 = follow the host tempo (SunVox uses the song BPM, default 125)',
        12: 'Ticks per line (not in SunVox): the song speed for the line units (SunVox default 6)',
        13: 'Precision (not in SunVox): bit-exact emulates every float32 operation (identical to SunVox); fast uses doubles (~1e-7 off, less CPU)'}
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
    for i, l in enumerate(SHORT.get(labs, labs).split(',')):
        lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
nm = ['id === %d ? strcpy(s, "%s") :' % (n, S[n][5]) for n in S] + ['strcpy(s, "");']
funcs = ('function ui_nm(id, s) (\n  ' + '\n  '.join(nm) + '\n);\n'
         'function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) (\n  ' + '\n  '.join(wr) + '\n);\n'
         'function ui_notify(id, e) (   // slider_automate(var) = touch / change, (var, 1) = end touch\n  ' + '\n  '.join(nt) + '\n);\n'
         'function ui_chg(id) ( ' + ' '.join(chg) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n'
         'function ui_lbl(set, v, s) (\n  ' + '\n  '.join(lbl) + '\n);\n')
T = open(os.path.join(R, 'tools/flanger_template.jsfx')).read()
T = T.replace('//@@SLIDERS@@', '\n'.join(sl)).replace('//@@UIMETA@@', '\n'.join(meta)).replace('//@@UIFUNCS@@', funcs)
ui = os.path.join(R, 'tools/flanger_ui.eel')
T = T.replace('//@@UICODE@@', open(ui).read() if os.path.exists(ui) else 'function ui_frame() ( 0; );')
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
T = T.rstrip('\n') + '\n// Flanger extensions (Tempo, Ticks per line, Precision, note-on phase reset on MIDI, panel) are NOT part of SunVox.\n'
assert '//@@' not in T
out = os.path.join(R, 'SunVox/SunVox_Flanger.jsfx')
open(out, 'w').write(T)
print('wrote %s (%d lines, %d bytes)' % (out, T.count('\n'), len(T)))
