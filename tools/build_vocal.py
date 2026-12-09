#!/usr/bin/env python3
"""Generates SunVox/SunVox_VocalFilter.jsfx from tools/vocal_template.jsfx + tools/vocal_ui.eel.
Generated parts: the 15 hidden sliders (slider n = SunVox Vocal filter controller n-1, 15 = precision), the vowel
tables (parsed from psynths_vocal_filter.cpp: g_vowels1..4, 4 x 5 vowels x (5 freq, 5 bandwidth, 5 level)), the UI
metadata and the slider dispatch functions (ui_read / ui_write / ui_notify / ui_lbl).
usage: python3 tools/build_vocal.py"""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, 'sunvox_lib/sunvox_lib/lib_sunvox/psynth/psynths_vocal_filter.cpp')).read()
vow = []
for n in range(1, 5):
    m = re.search(r'g_vowels%d\[[^\]]*\]\s*=\s*\{(.*?)\};' % n, src, re.S)
    vals = [int(x) for x in re.findall(r'\d+', m.group(1))]
    assert len(vals) == 75, (n, len(vals))
    vow += vals
assert len(vow) == 300
vl = []
for i in range(0, 300, 15):
    vl.append(' '.join('VOW[%d]=%d;' % (i + j, vow[i + j]) for j in range(15)))

PREC = 'bit-exact: source order (strict IEEE build),fast (double),bit-exact: official SunVox x86_64 build (-ffast-math order)'
VOWS = 'a,e,i,o,u'
# slider n: var, default, min, max, labels, name, step (wheel)
S = {1: ('sv_vol', 256, 0, 512, None, 'Volume', 8),
     2: ('sv_bw', 128, 0, 256, None, 'Formant width', 4),
     3: ('sv_int', 128, 0, 256, None, 'Intensity', 4),
     4: ('sv_nform', 5, 1, 5, None, 'Formants', 1),
     5: ('sv_vowel', 0, 0, 256, None, 'Vowel (a,e,i,o,u)', 4),
     6: ('sv_voice', 0, 0, 3, 'soprano,alto,tenor,bass', 'Voice type', 1),
     7: ('sv_chan', 0, 0, 1, 'stereo,mono', 'Channels', 1),
     8: ('sv_rnd', 0, 0, 1024, None, 'Random frequency', 16),
     9: ('sv_seed', 0, 0, 32768, None, 'Random seed', 64)}
for i in range(5): S[10 + i] = ('sv_v%d' % (i + 1), i, 0, 4, VOWS, 'Vowel%d' % (i + 1), 1)
S[15] = ('sv_prec', 2, 0, 2, PREC, 'Precision', 1)
SETS = {'stereo,mono': 1, 'soprano,alto,tenor,bass': 2, VOWS: 3, PREC: 4}
SHORT = {PREC: 'source,fast,official'}
sl = []; meta = []; rd = []; wr = []; nt = []
for n in range(1, 16):
    var, d, mn, mx, labs, name, st = S[n]
    sl.append('slider%d:%s=%d<%d,%d,1%s>-%s' % (n, var, d, mn, mx, '{%s}' % labs if labs else '', name))
    meta.append('UMIN[%d]=%d;UMAX[%d]=%d;UDEF[%d]=%d;UST[%d]=%d;UL[%d]=%d;' % (n, mn, n, mx, n, d, n, st, n, SETS[labs] if labs else 0))
    rd.append('UV[%d] = %s;' % (n, var))
    wr.append('id === %d ? ( %s = v );' % (n, var))
    nt.append('id === %d ? ( e ? slider_automate(%s, 1) : slider_automate(%s) );' % (n, var, var))
DESC = {1: 'Volume: scales every formant level (0-512, 256 = 1x)',
        2: 'Formant width: bandwidth = table bandwidth x width / 128 (0-256, 128 = the table)',
        3: 'Intensity: added to every formant level, up to 256, before Volume (0-256)',
        4: 'Formants: how many formant filters run (1-5); the higher ones are dropped',
        5: 'Vowel: position along the five vowel slots below (0-256); drag the bar',
        6: 'Voice type: which formant table is used (soprano, alto, tenor, bass); click = next',
        7: 'Channels: stereo, or mono (left input only, sent to both outputs)',
        8: 'Random frequency: moves every formant by a seeded random amount (0-1024, 0 = off)',
        9: 'Random seed: the same seed gives the same offsets (0-32768); no effect while Random frequency is 0',
        15: 'Precision: bit-exact source order / fast (double) / bit-exact official SunVox x86_64 build'}
for i in range(5): DESC[10 + i] = 'Vowel %d: the vowel of the table (a e i o u) that sits at position %d of the Vowel bar' % (i + 1, 64 * i)
ds = ['id === %d ? strcpy(s, "%s") :' % (i, v) for i, v in DESC.items()] + ['strcpy(s, "");']
chg = ['id === %d ? sliderchange(%s);' % (n, S[n][0]) for n in range(1, 16)]
lbl = []
for labs, k in SETS.items():
    for i, l in enumerate(SHORT.get(labs, labs).split(',')):
        lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
funcs = ('function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) (\n  ' + '\n  '.join(wr) + '\n);\n'
         'function ui_notify(id, e) (   // slider_automate(var) = touch / change, (var, 1) = end touch\n  ' + '\n  '.join(nt) + '\n);\n'
         'function ui_chg(id) ( ' + ' '.join(chg) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n'
         'function ui_lbl(set, v, s) (\n  ' + '\n  '.join(lbl) + '\n);\n')
T = open(os.path.join(R, 'tools/vocal_template.jsfx')).read()
T = T.replace('//@@SLIDERS@@', '\n'.join(sl))
T = T.replace('//@@VOWELS@@', '// vowel tables = g_vowels1..4 of psynths_vocal_filter.cpp (soprano, alto, tenor, bass)\n' + '\n'.join(vl))
T = T.replace('//@@UIMETA@@', '\n'.join(meta))
T = T.replace('//@@UIFUNCS@@', funcs)
uipath = os.path.join(R, 'tools/vocal_ui.eel')
T = T.replace('//@@UICODE@@', open(uipath).read() if os.path.exists(uipath) else 'function ui_frame() ( 0; );')
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
assert '//@@' not in T
open(os.path.join(R, 'SunVox/SunVox_VocalFilter.jsfx'), 'w').write(T)
print('wrote SunVox/SunVox_VocalFilter.jsfx (%d lines, %d bytes)' % (T.count('\n'), len(T)))
