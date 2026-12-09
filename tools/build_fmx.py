#!/usr/bin/env python3
"""Generates SunVox/SunVox_FMX.jsfx from tools/fmx_template.jsfx + tools/fmx_ui.eel.
Generated parts: the 144 hidden sliders (slider n = controller n-1 of the 6-operator layout, 142 = precision, 143 = bend range, 144 = custom wave revision) + the file slider 145, their copy into
the raw controller array, the 9 base wavetables of psynth_get_base_wavetable() (dumped bit-exactly by
ref/svref_fmx_strict --dump-basewaves; float32 values written as exact EEL2 expressions), and the @gfx UI
metadata / slider dispatch functions.
usage: python3 tools/build_fmx.py   (needs ref/svref_fmx_strict: ref/build_fmx.sh)"""
import os, re, math, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def exact(x):
    if x == 0: return '0'
    m, e = math.frexp(abs(x)); M = int(m * 2 ** 24); E = e - 24
    while M % 2 == 0: M //= 2; E += 1
    assert M * 2.0 ** E == abs(x)
    s = '-' if x < 0 else ''
    return '%s%d' % (s, M) if E == 0 else '%s%d*(2^(%d))' % (s, M, E)

bw = subprocess.run([os.path.join(R, 'ref/svref_fmx_strict'), '--dump-basewaves'], capture_output=True, text=True, check=True).stdout.split()
assert len(bw) == 9 * 256, len(bw)
waves = []
for t in range(9):
    row = ['WT[%d]=%s;' % (t * 257 + i, exact(float.fromhex(bw[t * 256 + i]))) for i in range(256)]
    waves += [' '.join(row[i:i + 8]) for i in range(0, 256, 8)]

CURVES = 'linear,exp1,exp2,-exp1,-exp2,sin,rect,smooth rect,bit2,bit3,bit4,bit5'
WAVES = 'custom,triangle,triangle^3,saw,saw^3,square,sin,hsin,asin,sin^3'
MODS = 'phase,frequency,amplitude (mul),add,sub,min,max,bitwise AND,bitwise XOR,phase+,min abs,max abs'
# per global: var, default(ui), min, max, labels, name, offset (raw = ui + offset), fmt, step
G = [('sv_vol', 16384, 0, 32768, None, 'Volume', 0, 0, 512),
     ('sv_pan_ui', 0, -128, 128, None, 'Panning', 128, 1, 4),
     ('sv_srate', 5, 0, 6, '8000 Hz,11025 Hz,16000 Hz,22050 Hz,32000 Hz,44100 Hz,native (host rate)', 'Sample rate', 0, 0, 1),
     ('sv_poly', 4, 1, 32, None, 'Polyphony (voices)', 0, 0, 1),
     ('sv_stereo', 0, 0, 1, 'mono,stereo', 'Channels', 0, 0, 1),
     ('sv_in2op', 0, 0, 6, 'off,operator 1,operator 2,operator 3,operator 4,operator 5,operator 6', 'Input -> Operator', 0, 0, 1),
     ('sv_capture', 0, 0, 2, 'off,single cycle,continuous', 'Input -> Custom waveform', 0, 0, 1),
     ('sv_smooth', 2, 0, 3, 'off,restart & volume change,restart (smoother) & volume change,volume change', 'ADSR smooth transitions', 0, 0, 1),
     ('sv_nfilter', 32768, 0, 32768, None, 'Noise filter (32768 = off)', 0, 6, 512)]
# per operator parameter: suffix, default, min, max, labels, name, offset, fmt, step
P = [('vol', 32768, 0, 32768, None, 'volume', 0, 0, 512),
     ('a', 100, 0, 10000, None, 'attack (ms)', 0, 0, 10),
     ('d', 100, 0, 10000, None, 'decay (ms)', 0, 0, 10),
     ('s', 16384, 0, 32768, None, 'sustain level', 0, 0, 512),
     ('r', 100, 0, 10000, None, 'release (ms)', 0, 0, 10),
     ('ac', 0, 0, 11, CURVES, 'attack curve', 0, 0, 1),
     ('dc', 0, 0, 11, CURVES, 'decay curve', 0, 0, 1),
     ('rc', 0, 0, 11, CURVES, 'release curve', 0, 0, 1),
     ('sus', 0, 0, 2, 'off,on,repeat', 'sustain', 0, 0, 1),
     ('ped', 0, 0, 1, 'off,on', 'sustain pedal', 0, 0, 1),
     ('escl', 0, -128, 128, None, 'envelope scaling (per key)', 128, 1, 4),
     ('vscl', 0, -128, 128, None, 'volume scaling (per key)', 128, 1, 4),
     ('vel', 64, -128, 128, None, 'velocity sensitivity', 128, 1, 4),
     ('wave', 6, 0, 9, WAVES, 'waveform', 0, 0, 1),
     ('noise', 0, 0, 32768, None, 'noise', 0, 0, 512),
     ('phase', 0, 0, 32768, None, 'phase', 0, 0, 512),
     ('fmul', 1000, 0, 32000, None, 'frequency multiplier (1/1000)', 0, 2, 100),
     ('cpitch', 0, -8192, 8192, None, 'constant pitch (0 = off; 64 = semitone)', 8192, 3, 64),
     ('self', 0, 0, 32768, None, 'self-modulation', 0, 0, 512),
     ('fb', 0, 0, 32768, None, 'feedback', 0, 0, 512),
     ('mod', 0, 0, 11, MODS, 'modulation type', 0, 0, 1),
     ('out', 0, 0, 31, None, 'output mode (bit0 = out, bits 1..5 = op 6..2)', 0, 0, 1)]
S = {}   # slider number -> (var, def, min, max, labels, name, offset, fmt, step, op, par)
for i, g in enumerate(G): S[i + 1] = g + (0, -1)
for p, d in enumerate(P):
    for o in range(1, 7):
        if p == 21 and o == 6: continue
        dd = d[1]
        if p == 8 and o == 6: dd = 1                     # op 6 sustain on (= SunVox's op 5)
        if p == 21 and o == 5: dd = 2                    # op 5 -> op 6 (= SunVox's default op 4 -> op 5)
        mx = d[3] if p != 21 else (63 >> (o - 1))
        S[10 + p * 6 + o - 1] = ('o%d_%s' % (o, d[0]), dd, d[2], mx, d[4], 'Op%d %s' % (o, d[5]), d[6], d[7], d[8], o, p)
S[141] = ('sv_envgain', 1000, 0, 8000, None, 'Envelope gain (1/1000)', 0, 5, 100, 0, -1)
S[142] = ('sv_prec', 2, 0, 2, 'bit-exact: source order (strict IEEE build),fast (double),bit-exact: official SunVox x86_64 build (-ffast-math order)',
          'Precision', 0, 0, 1, 0, -1)
S[143] = ('sv_bendrange', 2, 0, 24, None, 'Bend range (semitones)', 0, 7, 1, 0, -1)
S[144] = ('sv_cwrev', 0, 0, 16777215, None, 'Custom wave revision (marks the project dirty)', 0, 0, 1, 0, -1)
NS = 144
assert sorted(S) == list(range(1, NS + 1))
sl = []; rc = []
for n in range(1, NS + 1):
    var, d, mn, mx, labs, name, off = S[n][:7]
    sl.append('slider%d:%s=%d<%d,%d,1%s>-%s' % (n, var, d, mn, mx, '{%s}' % labs if labs else '', name))
    if n <= 141:
        rc.append('CTLN[%d] = max(%d, min(%d, floor(%s + 0.5)))%s;' % (n - 1, mn + off, mx + off, var, ' + %d' % off if off else ''))
        if off: rc[-1] = 'CTLN[%d] = max(%d, min(%d, floor(%s + 0.5))) + %d;' % (n - 1, mn, mx, var, off)
T = open(os.path.join(R, 'tools/fmx_template.jsfx')).read()
sl.append('slider145:/FMXWaves:none:Custom wave file (REAPER Data/FMXWaves, .wav .txt .raw, one file = one cycle)')   # file slider, not hidden
sl.append('slider146:sv_declick=1<0,1,1{off (SunVox: cut + 0.7 ms ramp),on (5 ms fade-out)}>-Voice steal de-click')   # not in SunVox; title-bar button
T = T.replace('//@@SLIDERS@@', '\n'.join(sl))
T = T.replace('//@@WAVES@@', '\n'.join(waves))
T = T.replace('//@@READCTL@@', '\n'.join('  ' + x for x in rc))

SHORT = {'bit-exact: source order (strict IEEE build)': 'exact (strict)', 'fast (double)': 'fast',
         'bit-exact: official SunVox x86_64 build (-ffast-math order)': 'exact (official)',
         'restart & volume change': 'restart+vol', 'restart (smoother) & volume change': 'restart2+vol', 'volume change': 'vol only',
         'native (host rate)': 'native', 'operator 1': 'op 1', 'operator 2': 'op 2', 'operator 3': 'op 3', 'operator 4': 'op 4', 'operator 5': 'op 5', 'operator 6': 'op 6',
         'single cycle': 'single', 'continuous': 'contin.', 'smooth rect': 's.rect', 'triangle': 'tri', 'triangle^3': 'tri^3',
         'frequency': 'freq', 'amplitude (mul)': 'mul', 'bitwise AND': 'AND', 'bitwise XOR': 'XOR', 'repeat': 'repeat'}
HLAB = ['Volume', 'Panning', 'Sample rate', 'Polyphony', 'Channels', 'Input > Op', 'Input > Wave', 'ADSR smooth', 'Noise filter',
        'Env gain', 'Precision', 'Bend range']
COLS = [['Vol', 'Attack', 'Decay', 'Sustain', 'Release', 'A curve', 'D curve', 'R curve', 'Sustain', 'Pedal', 'Env scl', 'Vol scl', 'Vel sens'],
        ['Waveform', 'Noise', 'Phase', 'Freq mul', 'Fix pitch', 'Self-mod', 'Feedback', 'Mod type', 'Output to']]
GDESC = {1: 'Volume (0-32768; 16384 = SunVox default)', 2: 'Panning (-128 left .. +128 right)',
         3: 'Internal sample rate (lower = lo-fi, resampled to the host rate)', 4: 'Polyphony: simultaneous voices (1-32)',
         5: 'Mono or stereo processing (stereo: per-voice panning)', 6: 'Feed the audio input into an operator (instead of its oscillator)',
         7: 'Capture the audio input as the custom waveform (single cycle / continuous)', 8: 'ADSR smooth transitions (restart / volume change)',
         9: 'Noise filter cutoff (32768 = off)', 141: 'Envelope gain x1/1000 (scales attack / decay / release times)',
         142: 'Precision: bit-exact strict build / fast / bit-exact official SunVox x86_64 (default)',
         143: 'Pitch bend range in semitones (MIDI pitch bend, per channel; 0 = bend off)', 144: 'Custom waveform revision'}
PDESC = ['volume (0-32768)', 'attack time (ms)', 'decay time (ms)', 'sustain level (0-32768)', 'release time (ms)',
         'attack curve (click = next, right-click = menu)', 'decay curve', 'release curve',
         'sustain: off / on (hold until note-off) / repeat (loop the envelope)', 'sustain pedal (hold after note-off)',
         'envelope scaling: shorter envelopes on higher keys (+) or lower keys (-)', 'volume scaling by key',
         'velocity sensitivity (64 = SunVox default)', 'waveform (custom = captured input)', 'noise amount mixed into the oscillator',
         'oscillator phase (resets on change)', 'frequency multiplier (x1.000 = note pitch)',
         'constant pitch: ignore the note (0 = off; 64 per semitone, C5 = 0 Hz offset)', 'self-modulation amount',
         'feedback amount (output into its own modulation input)', 'how the incoming modulation is applied',
         'output routing: click a box to send to a higher operator or Out']
sets = {}; meta = []; wr = []; nt = []; chg = []
for n in range(1, NS + 1):
    var, d, mn, mx, labs, name, off, fmt, step, o, p = S[n]
    ls = 0
    if labs:
        lt = tuple(SHORT.get(x, x) for x in labs.split(','))
        assert len(lt) == mx - mn + 1, (n, lt)
        ls = sets.setdefault(lt, len(sets) + 1)
    meta.append('UMIN[%d]=%d;UMAX[%d]=%d;UDEF[%d]=%d;UST[%d]=%d;UL[%d]=%d;UFM[%d]=%d;UOP[%d]=%d;UPAR[%d]=%d;' %
                (n, mn, n, mx, n, d, n, step, n, ls, n, fmt, n, o, n, p))
    wr.append('id === %d ? ( %s = v );' % (n, var))
    nt.append('id === %d ? ( e ? slider_automate(%s, 1) : slider_automate(%s) );' % (n, var, var))
    chg.append('id === %d ? sliderchange(%s);' % (n, var))
rd = ['UV[%d] = %s;' % (n, S[n][0]) for n in range(1, NS + 1)]
lbl = []
for labs, k in sets.items():
    for i, l in enumerate(labs): lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
hl = ['k === %d ? strcpy(s, "%s");' % (i, l) for i, l in enumerate(HLAB)]
ch = ['t === %d && k === %d ? strcpy(s, "%s");' % (t, i, l) for t in range(2) for i, l in enumerate(COLS[t])]
ds = ['id === %d ? strcpy(s, "%s") :' % (i, v) for i, v in GDESC.items()]
for p, v in enumerate(PDESC): ds.append('UPAR[id] === %d ? sprintf(s, "Operator %%d %s", UOP[id]) :' % (p, v))
ds.append('strcpy(s, "");')
funcs = ('function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) ( ' + '\n  '.join(wr) + ' );\n'
         'function ui_notify(id, e) ( ' + '\n  '.join(nt) + ' );   // slider_automate(var) = touch / change, (var, 1) = end touch\n'
         'function ui_chg(id) ( ' + '\n  '.join(chg) + ' );\n'
         'function ui_lbl(set, v, s) ( ' + '\n  '.join(lbl) + ' );\n'
         'function ui_hlabel(k, s) ( ' + ' '.join(hl) + ' );\n'
         'function ui_colhdr(t, k, s) ( ' + ' '.join(ch) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n')
# ---- DX-style algorithms 1..32: functional routing diagrams (modulator -> modulated, carriers, feedback operator), DX numbering
# (op 1 = bottom carrier). FMX routes only upward, so DX op k = FMX op 7 - k. The two loops through several operators
# (algorithm 4: op 4 -> op 6, algorithm 6: op 5 -> op 6) become self-feedback on the loop's source operator (DX op 4 / 5).
ALGS = {1: ('21 6543', [1, 3], 6), 2: ('21 6543', [1, 3], 2), 3: ('321 654', [1, 4], 6), 4: ('321 654', [1, 4], 4),
        5: ('21 43 65', [1, 3, 5], 6), 6: ('21 43 65', [1, 3, 5], 5), 7: ('21 43 53 65', [1, 3], 6), 8: ('21 43 53 65', [1, 3], 4),
        9: ('21 43 53 65', [1, 3], 2), 10: ('321 54 64', [1, 4], 3), 11: ('321 54 64', [1, 4], 6), 12: ('21 43 53 63', [1, 3], 2),
        13: ('21 43 53 63', [1, 3], 6), 14: ('21 43 54 64', [1, 3], 6), 15: ('21 43 54 64', [1, 3], 2), 16: ('21 31 431 651', [1], 6),
        17: ('21 31 431 651', [1], 2), 18: ('21 31 6541', [1], 3), 19: ('321 64 65', [1, 4, 5], 6), 20: ('31 32 54 64', [1, 2, 4], 3),
        21: ('31 32 64 65', [1, 2, 4, 5], 3), 22: ('21 63 64 65', [1, 3, 4, 5], 6), 23: ('32 64 65', [1, 2, 4, 5], 6),
        24: ('63 64 65', [1, 2, 3, 4, 5], 6), 25: ('64 65', [1, 2, 3, 4, 5], 6), 26: ('32 54 64', [1, 2, 4], 6), 27: ('32 54 64', [1, 2, 4], 3),
        28: ('21 543', [1, 3, 6], 5), 29: ('43 65', [1, 2, 3, 5], 6), 30: ('543', [1, 2, 3, 6], 5), 31: ('65', [1, 2, 3, 4, 5], 6),
        32: ('', [1, 2, 3, 4, 5, 6], 6)}
ameta = []
for a in range(1, 33):
    chains, car, fbop = ALGS[a]
    edges = set()
    for ch in chains.split():
        for i in range(len(ch) - 1): edges.add((int(ch[i]), int(ch[i + 1])))
    mods = {m for m, _ in edges}
    assert set(car) | mods == set(range(1, 7)), a                  # every operator is used
    assert not (set(car) & mods), a                                 # DX: an operator is a carrier or a modulator
    assert 1 in car, a                                              # DX op 1 = FMX op 6 (always to the output)
    mask = [0] * 6
    for (m, t) in edges:
        fm, ft = 7 - m, 7 - t
        assert ft > fm, (a, m, t)                                   # upward only (valid DAG in FMX)
        mask[fm - 1] |= 1 << (6 - (ft - 1))                         # bit of target op index j: 6 - j
    for c in car:
        if c != 1: mask[7 - c - 1] |= 1
    for i in range(5): assert 0 <= mask[i] <= (63 >> i), (a, i)
    assert mask[5] == 0
    ffb = 7 - fbop
    ameta.append(' '.join('ALGM[%d]=%d;' % ((a - 1) * 8 + i, mask[i]) for i in range(5)) + ' ALGF[%d]=%d;' % (a - 1, ffb))
assert len({(tuple(m.split()[:5])) + (m.split()[5],) for m in ameta}) == 32           # 32 distinct (routing, feedback op) pairs
T = T.replace('//@@UIMETA@@', '\n'.join(meta + ameta))
T = T.replace('//@@UIFUNCS@@', funcs)
T = T.replace('//@@UICODE@@', open(os.path.join(R, 'tools/fmx_ui.eel')).read())
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
assert '//@@' not in T
open(os.path.join(R, 'SunVox/SunVox_FMX.jsfx'), 'w').write(T)
print('wrote SunVox/SunVox_FMX.jsfx (%d lines, %d bytes)' % (T.count('\n'), len(T)))
