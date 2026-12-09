#!/usr/bin/env python3
"""Generates SunVox/SunVox_Generator.jsfx from tools/generator_template.jsfx + tools/generator_ui.eel.
Generated parts: the 15 hidden sliders (slider n = SunVox Generator controller n-1 for 1..10, 11 relative note, 12 finetune, 13 precision
-- all numbers/ranges/defaults exactly as before the GUI -- plus 14 bend range and 15 drawn wave revision) + the visible file slider 16,
and the @gfx UI metadata / slider dispatch functions (ui_read / ui_write / ui_notify / ui_chg / ui_lbl / ui_cname / ui_desc).
usage: python3 tools/build_generator.py"""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WAVES = 'triangle,saw,square,noise (sampler),drawn,sin,hsin,asin,psin'
# n: (var, default(ui), min, max, labels, name, offset (raw = ui + offset), fmt, step, wheel step)
# fmt: 0 plain, 1 signed, 7 'off'/'N st', 8 seconds (v/256)
S = {
 1: ('sv_vol', 128, 0, 256, None, 'Volume', 0, 0, 4),
 2: ('sv_type', 0, 0, 8, WAVES, 'Waveform type', 0, 0, 1),
 3: ('sv_pan_ui', 0, -128, 128, None, 'Panning', 128, 1, 4),
 4: ('sv_attack', 0, 0, 512, None, 'Attack (sec/256)', 0, 8, 8),
 5: ('sv_release', 0, 0, 512, None, 'Release (sec/256)', 0, 8, 8),
 6: ('sv_poly', 8, 1, 16, None, 'Polyphony (ch)', 0, 0, 1),
 7: ('sv_mode', 1, 0, 1, 'stereo,mono', 'Mode', 0, 0, 1),
 8: ('sv_sustain', 1, 0, 1, 'off,on', 'Sustain', 0, 0, 1),
 9: ('sv_fm', 0, 0, 256, None, 'Freq.modulation by input', 0, 0, 4),
 10: ('sv_duty', 511, 0, 1022, None, 'Duty cycle', 0, 0, 16),
 11: ('sv_relnote', 0, -128, 128, None, 'Relative note (module property)', 0, 1, 1),
 12: ('sv_finetune', 0, -256, 256, None, 'Finetune (module property)', 0, 1, 4),
 13: ('sv_prec', 0, 0, 1, 'bit-exact (float32 emulation),fast (double)', 'Precision', 0, 0, 1),
 14: ('sv_bendrange', 2, 0, 24, None, 'Bend range (semitones)', 0, 7, 1),
 15: ('sv_cwrev', 0, 0, 16777215, None, 'Drawn wave revision (marks the project dirty)', 0, 0, 1),
}
NS = 15
SHORT = {'noise (sampler)': 'noise', 'bit-exact (float32 emulation)': 'exact', 'fast (double)': 'fast'}
# header cell labels / descriptions (by slider number)
LAB = {1: 'Volume', 2: 'Waveform', 3: 'Panning', 4: 'Attack', 5: 'Release', 6: 'Polyphony', 7: 'Mode', 8: 'Sustain', 9: 'FM by input',
       10: 'Duty cycle', 11: 'Relative note', 12: 'Finetune', 13: 'Precision', 14: 'Bend range'}
DESC = {1: 'Volume (0-256, 128 = SunVox default)', 2: 'Waveform type: triangle, saw, square, noise, drawn (your own 32-step wave), sin, hsin, asin, psin',
        3: 'Panning (-128 left .. +128 right)', 4: 'Attack time, 1/256 s units (0-512 = 0 - 2 s)', 5: 'Release time, 1/256 s units (0-512 = 0 - 2 s)',
        6: 'Polyphony: simultaneous voices (1-16)', 7: 'Stereo (right channel reads the noise 16384 samples later) or mono',
        8: 'Sustain: on = hold at full level until note-off, off = go straight into the release',
        9: 'Frequency modulation by the audio input (left channel); 0 = off',
        10: 'Duty cycle (square: pulse width; psin: how much of the period carries the sine)',
        11: 'Relative note in semitones (module property; -12 = standard pitch for MIDI note numbers)', 12: 'Finetune (1/256 semitone)',
        13: 'Precision: bit-exact float32 emulation of SunVox / fast plain double maths',
        14: 'Pitch bend range in semitones (MIDI pitch bend, per channel; 0 = bend off)', 15: 'Drawn wave revision'}
sets = {}; meta = []; wr = []; nt = []; chg = []; sl = []
for n in range(1, NS + 1):
    var, d, mn, mx, labs, name, off, fmt, step = S[n]
    ls = 0
    if labs:
        lt = tuple(SHORT.get(x, x) for x in labs.split(','))
        assert len(lt) == mx - mn + 1, (n, lt)
        ls = sets.setdefault(lt, len(sets) + 1)
    sl.append('slider%d:%s=%d<%d,%d,1%s>-%s' % (n, var, d, mn, mx, '{%s}' % labs if labs else '', name))
    meta.append('UMIN[%d]=%d;UMAX[%d]=%d;UDEF[%d]=%d;UST[%d]=%d;UL[%d]=%d;UFM[%d]=%d;' % (n, mn, n, mx, n, d, n, step, n, ls, n, fmt))
    wr.append('id === %d ? ( %s = v );' % (n, var))
    nt.append('id === %d ? ( e ? slider_automate(%s, 1) : slider_automate(%s) );' % (n, var, var))
    chg.append('id === %d ? sliderchange(%s);' % (n, var))
sl.append('slider16:/FMXWaves:none:Wave file for the drawn waveform (REAPER Data/FMXWaves, .wav .txt .raw, one file = one cycle)')
lbl = []
for labs, k in sets.items():
    for i, l in enumerate(labs): lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
rd = ['UV[%d] = %s;' % (n, S[n][0]) for n in range(1, NS + 1)]
cn = ['id === %d ? strcpy(s, "%s");' % (i, v) for i, v in LAB.items()]
ds = ['id === %d ? strcpy(s, "%s") :' % (i, v) for i, v in DESC.items()] + ['strcpy(s, "");']
funcs = ('function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) ( ' + '\n  '.join(wr) + ' );\n'
         'function ui_notify(id, e) ( ' + '\n  '.join(nt) + ' );   // slider_automate(var) = touch / change, (var, 1) = end touch\n'
         'function ui_chg(id) ( ' + '\n  '.join(chg) + ' );\n'
         'function ui_lbl(set, v, s) ( ' + '\n  '.join(lbl) + ' );\n'
         'function ui_cname(id, s) ( ' + ' '.join(cn) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n')
T = open(os.path.join(R, 'tools/generator_template.jsfx')).read()
T = T.replace('//@@SLIDERS@@', '\n'.join(sl))
T = T.replace('//@@UIMETA@@', '\n'.join(meta))
T = T.replace('//@@UIFUNCS@@', funcs)
T = T.replace('//@@UICODE@@', open(os.path.join(R, 'tools/generator_ui.eel')).read())
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
assert '//@@' not in T
open(os.path.join(R, 'SunVox/SunVox_Generator.jsfx'), 'w').write(T)
print('wrote SunVox/SunVox_Generator.jsfx (%d lines, %d bytes)' % (T.count('\n'), len(T)))
