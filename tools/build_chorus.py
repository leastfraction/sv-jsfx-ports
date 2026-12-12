#!/usr/bin/env python3
"""Generates SunVox_Chorus.jsfx (SunVox Chorus, an original module) from tools/chorus_template.jsfx + tools/chorus_ui.eel.
Generated: the 23 hidden sliders, the UI metadata and the slider dispatch functions (ui_read / ui_write / ui_notify / ui_chg /
ui_desc / ui_lbl / ui_nm).   usage: python3 tools/build_chorus.py [OUT]   (default SunVox/SunVox_Chorus.jsfx)"""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = 'Manual,I,II,I+II,Ensemble'; VOI = '2 voices,3 voices'; WAVE = 'triangle,rounded,sine'
UNIT = 'Hz*0.05,ms,Hz,tick,line,line/2,line/3'; ONOFF = 'off,on'
# n: var, default, min, max, labels, name, wheel step, fmt (0 int, 1 %, 2 ms/100, 3 Hz/10, 4 dB/10, 5 kHz/10, 6 LFO freq, 7 tempo, 8 Hz, 9 off/%)
S = {1: ('sv_mode', 1, 0, 4, MODE, 'Mode', 1, 0),
     2: ('sv_depth', 50, 0, 100, None, 'Depth', 2, 1),
     3: ('sv_mix', 50, 0, 100, None, 'Mix', 2, 1),
     4: ('sv_out', 0, -240, 120, None, 'Output', 5, 4),
     5: ('sv_delay', 166, 50, 2000, None, 'Delay', 5, 2),
     6: ('sv_sweep', 370, 0, 1000, None, 'Sweep', 10, 2),
     7: ('sv_voices', 0, 0, 1, VOI, 'Voices', 1, 0),
     8: ('sv_vibr', 70, 30, 120, None, 'Vibrato rate', 1, 3),
     9: ('sv_vibd', 0, 0, 100, None, 'Vibrato depth', 2, 1),
     10: ('sv_wave', 0, 0, 2, WAVE, 'LFO waveform', 1, 0),
     11: ('sv_lfof', 10, 0, 512, None, 'LFO freq', 1, 6),
     12: ('sv_lfou', 0, 0, 6, UNIT, 'LFO freq unit', 1, 0),
     13: ('sv_lfop', 0, 0, 256, None, 'Set LFO phase', 2, 0),
     14: ('sv_bpm', 0, 0, 400, None, 'Tempo', 1, 7),
     15: ('sv_tpl', 6, 1, 31, None, 'Ticks per line', 1, 0),
     16: ('sv_resp', 128, 0, 256, None, 'Response', 4, 0),
     17: ('sv_lp', 90, 40, 160, None, 'BBD low-pass', 2, 5),
     18: ('sv_hp', 80, 20, 200, None, 'Wet high-pass', 5, 8),
     19: ('sv_sat', 25, 0, 100, None, 'Saturation', 2, 1),
     20: ('sv_hiss', 0, 0, 100, None, 'Hiss', 2, 9),
     21: ('sv_comp', 0, 0, 1, ONOFF, 'Compander', 1, 0),
     22: ('sv_byp', 0, 0, 1, ONOFF, 'Bypass', 1, 0),
     23: ('sv_restart', 0, 0, 1, ONOFF, 'Restart on note', 1, 0)}
NS = len(S)
SETS = {MODE: 1, VOI: 2, WAVE: 3, UNIT: 4, ONOFF: 5}
SHORT = {MODE: 'Manual,I,II,I+II,Ens.'}
DESC = {1: 'Mode: Manual uses the Voices / LFO knobs; I, II, I+II and Ensemble are fixed Juno / ensemble-style settings (Depth still scales them)',
        2: 'Depth: tapered (50 % = the nominal sweep of the mode); low = barely there, the pitch wobble is capped at about 21 cents',
        3: 'Mix: 0 = dry only, 50 % = dry + wet at full level (Juno style), 100 = wet only (L = dry + wet, R = dry - wet)',
        4: 'Output: output level, -24 .. +12 dB',
        5: 'Delay (Manual): shortest delay of the voices, 0.5 - 20 ms',
        6: 'Sweep (Manual): how far the slow LFO moves the delay (peak to peak, at Depth 50 %), 0 - 10 ms',
        7: 'Voices (Manual): 2 voices with opposite slow LFOs, or 3 voices 120 deg apart (ensemble)',
        8: 'Vibrato rate (Manual): speed of the fast LFO (shimmer), 3 - 12 Hz',
        9: 'Vibrato depth (Manual): depth of the fast LFO, 100 % = 0.25 ms peak at Depth 50 %; 0 = off',
        10: 'LFO waveform (all modes): triangle (classic BBD chorus), rounded triangle, or sine for the slow LFO',
        11: 'LFO freq (Manual): speed of the slow LFO, in the unit chosen by LFO freq unit',
        12: 'LFO freq unit (Manual): Hz*0.05 (steps of 0.049 Hz), ms (period), Hz, tick / line / line/2 / line/3 (tempo sync, locked to the song position)',
        13: 'Set LFO phase: moving it sets the slow LFO phase (0-256 = one cycle); every MIDI note-on restarts the LFO at this phase',
        14: 'Tempo: BPM for the tick / line units; 0 = host tempo, locked to the song position while playing; a set Tempo free-runs',
        15: 'Ticks per line: song speed for the line units (SunVox default 6; a tick is 1/24 beat)',
        16: 'Response: how fast delay, depth and level changes glide (0 = about 3 s, 128 = about 0.1 s, 256 = instant)',
        17: 'BBD low-pass: 4-pole low-pass before and after the delay line (BBD anti-alias / reconstruction style), 4 - 16 kHz',
        18: 'Wet high-pass: removes lows from the chorus signal only, 20 - 200 Hz',
        19: 'Saturation: gentle soft clipping of the signal entering the delay line (wet path only)',
        20: 'Hiss: faint BBD-style noise in the wet path (off by default; -90 .. -50 dB)',
        21: 'Compander: 2:1 compress before the line, expand after it (NE570 style): hiss falls with the signal, slight breathing',
        22: 'Bypass: 20 ms crossfade to the unprocessed input (the chorus keeps running, so it comes back without a click)',
        23: 'Restart LFO on note: on = every MIDI note-on restarts the slow LFO at Set LFO phase, with an 8 ms crossfade (no click); off = the LFO free-runs (default)'}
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
funcs = ('// ================= panel (not part of the DSP) =================\n'
         'function ui_nm(id, s) (\n  ' + '\n  '.join(nm) + '\n);\n'
         'function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) (\n  ' + '\n  '.join(wr) + '\n);\n'
         'function ui_notify(id, e) (   // slider_automate(var) = touch / change, (var, 1) = end touch\n  ' + '\n  '.join(nt) + '\n);\n'
         'function ui_chg(id) ( ' + ' '.join(chg) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n'
         'function ui_lbl(set, v, s) (\n  ' + '\n  '.join(lbl) + '\n);\n')
T = open(os.path.join(R, 'tools/chorus_template.jsfx')).read()
T = T.replace('//@@SLIDERS@@', '\n'.join(sl)).replace('//@@UIMETA@@', '\n'.join(meta)).replace('//@@UIFUNCS@@', funcs)
T = T.replace('//@@UICODE@@', open(os.path.join(R, 'tools/chorus_ui.eel')).read())
T = T.rstrip('\n') + '\n\n' + open(os.path.join(R, 'tools/chorus_footer.txt')).read()
assert '//@@' not in T
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'SunVox/SunVox_Chorus.jsfx')
open(out, 'w').write(T)
print('wrote %s (%d lines, %d bytes)' % (out, T.count('\n'), len(T)))
