#!/usr/bin/env python3
"""Generates SunVox/SunVox_AnalogGenerator.jsfx from tools/analoggen_template.jsfx + tools/analoggen_ui.eel.
Generated parts: the 42 hidden sliders (1..22 = SunVox Analog generator controllers 0..21 with SunVox's ranges / defaults, 23 relative
note, 24 finetune, 25 precision, 26 bend range, 27 wave revision, 28..42 the option switches in SunVox's menu order) + the visible file
slider 43, the slider -> controller code (READCTL) and the @gfx UI metadata / dispatch functions.
usage: python3 tools/build_analoggen.py"""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WAVES = ('triangle,saw,square,noise (sampler),drawn,sin,hsin,asin,drawn spline,noise spline (sampler),white noise,pink noise,red noise,'
         'blue noise,violet noise,grey noise,harmonics')
FILT = 'off,LP 12dB,HP 12dB,BP 12dB,BR 12dB,LP 24dB,HP 24dB,BP 24dB,BR 24dB'
FENV = 'off,sustainOFF,sustainON'
MODES = 'HQ,HQmono,LQ,LQmono'
O2M = 'add,sub,mul,min,max,bitwise AND,bitwise XOR,min abs,max abs'
OFFON = 'off,on'
PREC = 'strict (bit-exact float32),fast (double),official (bit-exact; sunvox.so order)'
# n: (var, default(ui), min, max, labels, slider name, offset (raw = ui + offset), fmt, wheel step, controller variable, raw max)
# fmt: 0 plain, 1 signed, 7 'off'/'N st', 9 Hz, 10 1/64 semitone, 11 option toggle
S = {
 1: ('sv_vol', 80, 0, 256, None, 'Volume', 0, 0, 4, 'ctl_vol'),
 2: ('sv_type', 0, 0, 16, WAVES, 'Waveform', 0, 0, 1, 'ctl_type'),
 3: ('sv_pan_ui', 0, -128, 128, None, 'Panning', 128, 1, 4, 'ctl_pan'),
 4: ('sv_attack', 0, 0, 256, None, 'Attack', 0, 0, 4, 'ctl_attack'),
 5: ('sv_release', 0, 0, 256, None, 'Release', 0, 0, 4, 'ctl_release'),
 6: ('sv_sustain', 1, 0, 1, OFFON, 'Sustain', 0, 0, 1, 'ctl_sustain'),
 7: ('sv_exp', 1, 0, 1, OFFON, 'Exponential envelope', 0, 0, 1, 'ctl_exp'),
 8: ('sv_duty', 512, 0, 1024, None, 'Duty cycle', 0, 0, 16, 'ctl_duty'),
 9: ('sv_pitch2_ui', 0, -1000, 1000, None, 'Osc2 pitch (1/64 semitone)', 1000, 10, 16, 'ctl_pitch2'),
 10: ('sv_ftype', 0, 0, 8, FILT, 'Filter', 0, 0, 1, 'ctl_ftype'),
 11: ('sv_ffreq', 14000, 0, 14000, None, 'F.freq (Hz)', 0, 9, 100, 'ctl_ffreq'),
 12: ('sv_fres', 0, 0, 1530, None, 'F.resonance', 0, 0, 16, 'ctl_fres'),
 13: ('sv_fexp', 1, 0, 1, OFFON, 'F.exponential freq', 0, 0, 1, 'ctl_fexp'),
 14: ('sv_fatk', 0, 0, 256, None, 'F.attack', 0, 0, 4, 'ctl_fatk'),
 15: ('sv_frel', 0, 0, 256, None, 'F.release', 0, 0, 4, 'ctl_frel'),
 16: ('sv_fenv', 0, 0, 2, FENV, 'F.envelope', 0, 0, 1, 'ctl_fenv'),
 17: ('sv_poly', 16, 1, 32, None, 'Polyphony (ch)', 0, 0, 1, 'ctl_poly'),
 18: ('sv_mode', 1, 0, 3, MODES, 'Mode', 0, 0, 1, 'ctl_mode'),
 19: ('sv_noise', 0, 0, 256, None, 'Noise', 0, 0, 4, 'ctl_noise'),
 20: ('sv_o2vol', 32768, 0, 32768, None, 'Osc2 volume', 0, 0, 512, 'ctl_o2vol'),
 21: ('sv_o2mode', 0, 0, 8, O2M, 'Osc2 mode', 0, 0, 1, 'ctl_o2mode'),
 22: ('sv_o2phase', 0, 0, 32768, None, 'Osc2 phase', 0, 0, 512, 'ctl_o2phase'),
 23: ('sv_relnote', 0, -128, 128, None, 'Relative note (module property)', 0, 1, 1, 'relnote'),
 24: ('sv_finetune', 0, -256, 256, None, 'Finetune (module property)', 0, 1, 4, 'finetune'),
 25: ('sv_prec', 2, 0, 2, PREC, 'Precision', 0, 0, 1, None),
 26: ('sv_bendrange', 2, 0, 24, None, 'Bend range (semitones)', 0, 7, 1, None),
 27: ('sv_cwrev', 0, 0, 16777215, None, 'Wave table revision (marks the project dirty)', 0, 0, 1, None),
}
# options in SunVox's menu order: (SunVox option controller number, var suffix, name, default)
OPTS = [(127, 'venvsc', 'Volume envelope scaling per key', 0), (126, 'fenvsc', 'Filter envelope scaling per key', 0),
        (125, 'vsc', 'Volume scaling per key', 0), (124, 'fsc', 'Filter freq. scaling per key', 0),
        (120, 'fscr', 'Filter freq. scaling per key (reverse)', 0), (117, 'fpitch', 'Filter freq. = note freq.', 0),
        (123, 'fvel', 'Velocity-dependent filter frequency', 0), (116, 'rvel', 'Velocity-dependent filter resonance', 0),
        (122, 'fdiv', 'Frequency / 2', 0), (121, 'smooth', 'Smooth frequency change', 1),
        (114, 'facc', 'Increased freq. computation accuracy', 0), (119, 'retain', 'Retain phase', 0),
        (118, 'random', 'Random phase', 0), (115, 'fastzero', 'True zero attack/release', 0), (113, 'o2always', 'Always play Osc2', 0)]
for k, (num, suf, name, d) in enumerate(OPTS):
    S[28 + k] = ('sv_o_' + suf, d, 0, 1, OFFON, name, 0, 11, 1, 'opt_' + suf)
NS = 42
SHORT = {'noise (sampler)': 'noise', 'noise spline (sampler)': 'noise spline', 'strict (bit-exact float32)': 'strict', 'fast (double)': 'fast',
         'official (bit-exact; sunvox.so order)': 'official'}
LAB = {1: 'Volume', 2: 'Waveform', 3: 'Panning', 4: 'Attack', 5: 'Release', 6: 'Sustain', 7: 'Exp. envelope', 8: 'Duty cycle',
       9: 'Pitch', 10: 'Filter type', 11: 'Freq', 12: 'Resonance', 13: 'Exp. freq', 14: 'F. attack', 15: 'F. release', 16: 'F. envelope',
       17: 'Polyphony', 18: 'Mode', 19: 'Noise', 20: 'Volume', 21: 'Mode', 22: 'Phase', 23: 'Relative note', 24: 'Finetune',
       25: 'Precision', 26: 'Bend range',
       28: 'Vol. env scaling / key', 29: 'Filter env scaling / key', 30: 'Volume scaling / key', 31: 'Filter freq scaling / key',
       32: 'Filter scaling / key (rev.)', 33: 'Filter freq = note freq', 34: 'Velocity -> filter freq', 35: 'Velocity -> resonance',
       36: 'Frequency / 2', 37: 'Smooth freq. change', 38: 'Increased freq. accuracy', 39: 'Retain phase', 40: 'Random phase',
       41: 'True zero attack/release', 42: 'Always play Osc2'}
DESC = {1: 'Volume (0-256; SunVox default 80)', 2: 'Waveform of both oscillators (17 types; drawn / drawn spline / harmonics use the editable 32-value table)',
        3: 'Panning (-128 left .. +128 right)', 4: 'Volume attack (0-256: 0 = fastest; the time is shown in the envelope picture)',
        5: 'Volume release (0-256: 0 = fastest)', 6: 'Sustain: on = hold until note-off; off = release right after the attack',
        7: 'Exponential envelope: the envelope level is squared (sounds more natural)',
        8: 'Duty cycle of the square wave (0-1024, 512 = 50 %)', 9: 'Osc2 pitch offset in 1/64 semitones (0 = same pitch: Osc2 is off unless "Always play Osc2")',
        10: 'Filter type: off, low pass / high pass / band pass / band reject (notch), 12 or 24 dB/oct', 11: 'Filter cutoff frequency (Hz; with Exp. freq the response is quadratic)',
        12: 'Filter resonance (0-1530)', 13: 'Exponential frequency: cutoff = freq^2 / 14000 (finer control of low frequencies)',
        14: 'Filter envelope attack (0-256)', 15: 'Filter envelope release (0-256)',
        16: 'Filter envelope: off; sustainOFF = attack then release; sustainON = attack, hold until note-off, release',
        17: 'Polyphony: number of voices (1-32)', 18: 'Mode: HQ = antialiased oscillators + 2x oversampled filter, LQ = cheaper; mono = 1 output channel',
        19: 'Noise mixed into the oscillators (0-256)', 20: 'Osc2 volume (0-32768)', 21: 'Osc2 mode: how Osc2 combines with Osc1',
        22: 'Osc2 start phase (0-32768 = one period)', 23: 'Relative note in semitones (module property; -12 = standard pitch for MIDI note numbers)',
        24: 'Finetune (1/256 semitone; module property)', 25: 'Precision: strict / fast (double) / official (bit-exact to the official sunvox library, default)',
        26: 'Pitch bend range in semitones (MIDI pitch bend, per channel; 0 = bend off)', 27: 'Wave table revision',
        28: 'Option: volume envelope gets faster for high notes', 29: 'Option: filter envelope gets faster for high notes',
        30: 'Option: volume scaling per key (higher notes louder)', 31: 'Option: filter frequency follows the key (higher notes brighter)',
        32: 'Option: filter frequency follows the key in reverse (higher notes darker)', 33: 'Option: filter frequency = note frequency (replaces the key scaling options)',
        34: 'Option: velocity scales the filter frequency', 35: 'Option: velocity scales the filter resonance', 36: 'Option: frequency / 2 (one octave down)',
        37: 'Option: smooth frequency change (only for SunVox pitch slides: no effect with MIDI)', 38: 'Option: increased frequency accuracy (keeps the 2 lowest delta bits)',
        39: 'Option: retain phase (a new note continues the oscillator phase)', 40: 'Option: random start phase', 41: 'Option: true zero attack / release (no 1.5 ms ramp, no anticlick)',
        42: 'Option: always play Osc2 (also at pitch offset 0)'}
sets = {}; meta = []; wr = []; nt = []; chg = []; sl = []; rc = []
for n in range(1, NS + 1):
    var, d, mn, mx, labs, name, off, fmt, step, cv = S[n]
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
    if cv:
        if fmt == 11:
            rc.append('  %s = %s >= 0.5;' % (cv, var))
        else:
            rc.append('  %s = max(%d, min(%d, floor(%s + 0.5))) + %d;' % (cv, mn, mx, var, off))
rc.append('  opt_retain = opt_retain && !opt_random;          // SunVox: the two switches exclude each other')
sl.append('slider43:/FMXWaves:none:Wave file for the drawn wave / harmonics table (REAPER Data/FMXWaves, .wav .txt .raw, one file = one cycle)')
lbl = []
for labs, k in sets.items():
    for i, l in enumerate(labs): lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
rd = ['UV[%d] = %s;' % (n, S[n][0]) for n in range(1, NS + 1)]
cn = ['id === %d ? strcpy(s, "%s");' % (i, v) for i, v in LAB.items()]
ds = ['id === %d ? strcpy(s, "%s") :' % (i, v.replace('"', "'")) for i, v in DESC.items()] + ['strcpy(s, "");']
funcs = ('function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) ( ' + '\n  '.join(wr) + ' );\n'
         'function ui_notify(id, e) ( ' + '\n  '.join(nt) + ' );   // slider_automate(var) = touch / change, (var, 1) = end touch\n'
         'function ui_chg(id) ( ' + '\n  '.join(chg) + ' );\n'
         'function ui_lbl(set, v, s) ( ' + '\n  '.join(lbl) + ' );\n'
         'function ui_cname(id, s) ( ' + ' '.join(cn) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n')
T = open(os.path.join(R, 'tools/analoggen_template.jsfx')).read()
T = T.replace('//@@SLIDERS@@', '\n'.join(sl))
T = T.replace('//@@READCTL@@', '\n'.join(rc))
T = T.replace('//@@UIMETA@@', 'UNS = %d;\n' % NS + '\n'.join(meta))
T = T.replace('//@@UIFUNCS@@', funcs)
T = T.replace('//@@UICODE@@', open(os.path.join(R, 'tools/analoggen_ui.eel')).read())
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
assert '//@@' not in T
open(os.path.join(R, 'SunVox/SunVox_AnalogGenerator.jsfx'), 'w').write(T)
print('wrote SunVox/SunVox_AnalogGenerator.jsfx (%d lines, %d bytes)' % (T.count('\n'), len(T)))
