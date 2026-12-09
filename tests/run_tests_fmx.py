#!/usr/bin/env python3
"""SunVox FMX (fm2) port: C reference (unmodified psynths_fm2.cpp + psynths_adsr.cpp) vs. JSFX port.
Renders every case through ref/svref_fmx_strict, ref/svref_fmx_fast, ref/official/svofficial_fmx (prebuilt sunvox.so)
and the JSFX (SunVox/SunVox_FMX.jsfx) in its three precision modes; writes tests/results_FMX.md + .csv.
usage: python3 tests/run_tests_fmx.py [--keep] [--only=substring]"""
import os, sys, re, subprocess, csv, math
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_fmx'); os.makedirs(W, exist_ok=True)
FR = 44100; BLOCK = 256
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
if not os.path.exists(os.path.join(R, 'ref/svref_fmx_fast')): sh(os.path.join(R, 'ref/build_fmx.sh'))
PREP = os.path.join(W, 'prep')
sh('python3', os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_FMX.jsfx'), PREP)
# regression baseline: the last 5-operator version (tests/baseline_fmx_v2, with pitch bend + custom wave); the 6-operator build
# with operator 1 off (or any one operator unused) must reproduce it bit for bit in all three precision modes
BASEF = os.path.join(T, 'baseline_fmx_v2/SunVox_FMX_v2.jsfx')
PREPB = os.path.join(W, 'prep_v2')
sh('python3', os.path.join(T, 'eel/jsfx_prep.py'), BASEF, PREPB)
OFFICIAL = os.path.join(R, 'ref/official/svofficial_fmx')
ONLY = None
for a in sys.argv:
    if a.startswith('--only='): ONLY = a[7:]

# slider var per SunVox ctl index (slider n = ctl n-1); sliders with a negative minimum show raw + min
def slmap(path):
    SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+)', open(path).read(), re.M)
    return {int(n) - 1: v for n, v, d, mn, mx in SL}, {int(n) - 1: int(mn) for n, v, d, mn, mx in SL if int(mn) < 0}
NAMES, OFF = slmap(os.path.join(R, 'SunVox/SunVox_FMX.jsfx'))      # 6-operator layout (controller n-1 = slider n)
ONAMES, OOFF = slmap(BASEF)                                     # SunVox / 5-operator layout
# SunVox controller (5 ops) -> 6-op controller + value. shift 1: SunVox op k = op k+1 (op 1 unused, the default mapping);
# shift 0: SunVox ops 1..4 = ops 1..4, SunVox op 5 = op 6 (op 5 unused: exercises operator 1 and routing into op 6)
def omap(o, shift): return o + 1 if shift else (o if o < 5 else 6)
def map6(i, v, shift):
    if 9 <= i < 114:
        p, o = (i - 9) // 5, (i - 9) % 5 + 1; return 9 + p * 6 + omap(o, shift) - 1, v
    if 114 <= i < 118:
        o = i - 113; nv = v & 1
        for b in range(1, 5):
            if v & (1 << b): nv |= 1 << (7 - omap(6 - b, shift))
        return 135 + omap(o, shift) - 1, nv
    if i == 118: return 140, v
    if i == 5: return 5, omap(v, shift) if v else 0
    return i, v
def C(o, p): return 9 + p * 5 + o - 1             # controller index of operator o (1..5), parameter p

# inputs (stereo float32, L = R: the FMX is mono by default and the official Input module mixes)
rng = np.random.default_rng(777)
t = np.arange(FR + BLOCK)
INPUTS = {}
def mkin(name, mono):
    mono = mono.copy(); mono[:BLOCK] = 0         # the JSFX hears its input one block late: the first block is silent in every render
    a = np.stack([mono, mono], 1).astype(np.float32)
    p = os.path.join(W, 'in_%s.f32' % name); a[:FR].tofile(p)
    pj = os.path.join(W, 'in_%s_js.f32' % name); a[BLOCK:FR + BLOCK].tofile(pj)   # JSFX uses its input one block late
    INPUTS[name] = (p, pj)
mkin('saw', ((t * 110.0 / 44100) % 1.0) - 0.5)
mkin('sin', 0.7 * np.sin(2 * np.pi * 220.0 * t / 44100))
mkin('noise', rng.uniform(-0.5, 0.5, FR + BLOCK))

melody = [(0, 'on', 57, 127), (5000, 'on', 64, 100), (9000, 'on', 69, 64), (14000, 'off', 57, 0),
          (17777, 'on', 76, 90), (22050, 'off', 64, 0), (26000, 'off', 69, 0), (30001, 'on', 45, 127),
          (35000, 'off', 76, 0), (40000, 'off', 45, 0)]
NZN = 'official binary seeds the noise from the wall clock: not reproducible'
cases = []
def case(name, ctl, notes=melody, changes=(), inp=None, sr=44100, official=True, note='', shift=1):
    cases.append(dict(name='fmx_' + name, ctl=ctl, notes=notes, changes=list(changes), inp=inp, sr=sr, official=official, note=note, shift=shift))

case('default', {})
for w in range(1, 10):
    case('wave%d' % w, {C(5, 13): w, C(4, 13): w, C(4, 0): 12000})
for mt in range(12):
    case('mod%02d' % mt, {C(5, 20): mt, C(4, 0): 20000, C(4, 16): 2000, C(5, 19): 6000, C(4, 18): 3000})
    case('mod%02d_fbchange' % mt, {C(5, 20): mt, C(4, 0): 20000, C(4, 16): 1500, C(4, 20): mt if mt not in (2, 7, 10) else 3},
         changes=[(10240, C(5, 19), 12000), (20480, C(5, 18), 9000), (30720, C(5, 19), 0)])
case('route_complex', {C(1, 21): 4, C(2, 21): 5, C(3, 21): 2, C(4, 21): 3, C(1, 0): 9000, C(2, 0): 6000, C(3, 0): 14000,
                       C(1, 16): 3000, C(2, 16): 500, C(3, 16): 2000, C(4, 16): 7000, C(2, 13): 3, C(3, 13): 5})
case('route_additive', {C(1, 21): 1, C(2, 21): 1, C(3, 21): 1, C(4, 21): 1, C(1, 16): 2000, C(2, 16): 3000, C(3, 16): 4000,
                        C(4, 16): 500, C(1, 0): 8000, C(2, 0): 8000, C(3, 0): 8000, C(4, 0): 8000, C(5, 0): 8000,
                        C(1, 4): 800, C(2, 1): 300, C(3, 8): 1, C(1, 8): 1})
for cv in range(12):
    case('curve%02d' % cv, {C(5, 1): 200, C(5, 2): 300, C(5, 3): 8000, C(5, 4): 300, C(5, 5): cv, C(5, 6): cv, C(5, 7): cv,
                            C(4, 1): 150, C(4, 5): cv, C(4, 8): 1})
case('sustain_repeat', {C(5, 8): 2, C(5, 1): 60, C(5, 2): 80, C(5, 3): 4000, C(4, 8): 2, C(4, 1): 30, C(4, 2): 120})
case('pedal', {C(5, 9): 1, C(5, 4): 400, C(4, 9): 1, C(4, 8): 1})
case('scalings', {C(5, 10): 128 + 100, C(5, 11): 128 - 80, C(5, 12): 0, C(4, 10): 128 - 60, C(4, 11): 128 + 90, C(4, 12): 256,
                  C(4, 8): 1, C(5, 1): 300, C(5, 2): 500, C(5, 3): 10000})
case('const_pitch', {C(4, 17): 8192 + 3000, C(5, 16): 3500, C(4, 0): 25000, C(3, 17): 8192 - 2500, C(3, 21): 2, C(3, 0): 9000})
case('ctl_changes', {C(4, 8): 1}, changes=[(4096, C(5, 15), 8192), (8192, C(4, 16), 3000), (12288, C(5, 0), 12000),
                                          (16384, C(5, 1), 2000), (16640, C(5, 2), 50), (20480, C(5, 8), 0),
                                          (24576, C(3, 21), 2), (24576, C(3, 0), 20000), (28672, C(4, 15), 16000),
                                          (32768, C(5, 13), 3), (36864, C(4, 17), 8192 + 640), (36864, 8, 1)])
case('poly2_steal', {3: 2, C(5, 4): 2000})
case('poly1', {3: 1})
case('stereo_pan', {4: 1, 1: 60}, changes=[(20480, 1, 220)])
case('stereo_poly8', {4: 1, 3: 8, C(5, 20): 1, C(4, 0): 9000})
for s in range(6):
    case('srate%d' % s, {2: s, C(4, 0): 16000})
case('srate_change', {}, changes=[(10240, 2, 2), (20480, 2, 6), (30720, 2, 0)])
case('host48k', {}, sr=48000)
case('host96k', {C(5, 20): 3}, sr=96000)
case('host48k_srate3', {2: 3}, sr=48000)
case('host22k', {}, sr=22050, official=False, note='official sunvox.so renders below 44.1 kHz at 44.1 kHz')
case('noise', {C(5, 14): 16000, C(4, 14): 30000}, official=False, note=NZN)
case('noise_filter', {C(5, 14): 32768, 8: 6000}, official=False, note=NZN)
case('noise_filter_change', {C(5, 14): 20000, C(5, 13): 3}, changes=[(10240, 8, 2000), (20480, 8, 32768)], official=False, note=NZN)
case('input_op4', {5: 4, C(4, 0): 32768}, inp='sin')
case('input_op5', {5: 5}, inp='saw')
case('capture_cont', {6: 2, C(5, 13): 0}, inp='saw')
case('capture_single', {C(5, 13): 0}, inp='sin', changes=[(2560, 6, 1)])
case('capture_fm', {6: 2, C(4, 13): 0, C(4, 0): 20000}, inp='saw')
retrig = [(i * 3000, 'on', 60 + (i % 3) * 7, 127 - i * 9) for i in range(12)] + [(37000, 'off', 60, 0)]
for sm in range(4):
    case('retrig_smooth%d' % sm, {7: sm, 3: 2, C(5, 1): 30, C(5, 4): 500, C(4, 1): 300}, notes=retrig)
case('envgain3000', {118: 3000})
case('envgain300', {118: 300, C(5, 8): 2})
case('zero_attack', {C(5, 1): 0, C(5, 2): 0, C(4, 1): 0, C(5, 4): 0, C(4, 4): 0, C(4, 8): 1})
case('selfmod', {C(5, 18): 12000, C(4, 18): 30000, C(4, 0): 6000})
case('selfmod_mul', {C(5, 18): 12000, C(5, 20): 2, C(4, 18): 10000}, changes=[(15360, C(5, 18), 2000)])
case('phase_plus_simple', {C(5, 20): 9, C(5, 18): 9000, C(4, 21): 0})
case('phase_plus_selfmod', {C(5, 20): 9, C(5, 18): 9000, C(5, 19): 3000, C(4, 18): 5000, C(4, 20): 9})
case('phase_plus_env', {C(5, 20): 9, C(5, 19): 20000, C(4, 20): 9, C(4, 19): 15000, C(4, 8): 1, C(4, 2): 400, C(4, 3): 2000})
case('fmul_zero_and_high', {C(4, 16): 0, C(5, 16): 32000, C(4, 0): 32768}, notes=[(0, 'on', 30, 127), (20000, 'off', 30, 0), (21000, 'on', 100, 80)])
case('vol_loud', {0: 32768, C(4, 0): 32768, C(5, 20): 3})
# (the official harness drives the .so through 16 tracks, so at most 16 notes overlap)
dense = []
for i in range(40): dense += [(i * 700, 'on', 40 + (i * 7) % 50, 30 + (i * 13) % 97), (i * 700 + 9000, 'off', 40 + (i * 7) % 50, 0)]
case('dense_poly32_stereo', {3: 32, 4: 1}, notes=sorted(dense))
case('dense_poly6_steal', {3: 6}, notes=sorted(dense))
# the same SunVox patches played with operator 1 in use (op 5 unused instead)
for c in list(cases):
    if c['name'][4:] in ('default', 'route_complex', 'route_additive', 'mod00', 'mod01_fbchange', 'mod09', 'const_pitch', 'ctl_changes',
                         'input_op4', 'capture_fm', 'selfmod', 'phase_plus_env', 'stereo_poly8', 'srate3', 'host48k'):
        cases.append(dict(c, name=c['name'] + '_op1', shift=0))
if ONLY: cases = [c for c in cases if ONLY in c['name']]

def write_specs(c):
    base = os.path.join(W, c['name'])
    sv = ['module fm2', 'srate %d' % c['sr'], 'frames %d' % FR, 'block %d' % BLOCK, 'output %s_REF.f32' % base, 'speed 125 6']
    js = ['srate %d' % c['sr'], 'frames %d' % FR, 'block %d' % BLOCK, 'tempo 125', 'output %s_JS.f32' % base]
    jo = list(js)                                                 # same spec for the 5-operator baseline (SunVox layout)
    js.append('slider -1 sv_declick 0')                           # SunVox behaviour (the de-click option is tested in click_test_fmx.py)
    def jsl(tt, i, v):
        j, w = map6(i, v, c['shift'])
        js.append('slider %s %s %d' % (tt, NAMES[j], w + OFF.get(j, 0))); jo.append('slider %s %s %d' % (tt, ONAMES[i], v + OOFF.get(i, 0)))
    if c['inp']: sv.append('input ' + INPUTS[c['inp']][0]); js.append('input ' + INPUTS[c['inp']][1]); jo.append('input ' + INPUTS[c['inp']][1])
    if c['shift'] == 0:                                           # SunVox default op 4 -> op 5 is op 4 -> op 6 here; op 5 unused
        js += ['slider -1 o4_out 2', 'slider -1 o5_out 0']
    for i, v in sorted(c['ctl'].items()):
        sv.append('ctl -1 %d %d' % (i, v)); jsl(-1, i, v)
    for (tt, i, v) in c['changes']:
        assert tt % BLOCK == 0
        sv.append('ctl %d %d %d' % (tt, i, v)); jsl(tt, i, v)
    js.append('slider -1 sv_prec 0'); jo.append('slider -1 sv_prec 0')
    for (tt, kind, note, vel) in c['notes']:
        if kind == 'on':
            sv.append('on %d %d %d %d' % (tt, note, 30720 - note * 256, (vel * 128 // 127) * 2)); js.append('midi %d 144 %d %d' % (tt, note, vel))
        else:
            sv.append('off %d %d' % (tt, note)); js.append('midi %d 128 %d 0' % (tt, note))
    open(base + '.sv', 'w').write('\n'.join(sv) + '\n')
    open(base + '.js', 'w').write('\n'.join(js) + '\n')
    open(base + '_fast.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JSF.f32') + '\nslider -1 sv_prec 1\n')
    open(base + '_ffm.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JSM.f32') + '\nslider -1 sv_prec 2\n')
    for l in js:
        if l.startswith('midi '): jo.append(l)
    open(base + '_B.js', 'w').write('\n'.join(jo).replace('_JS.f32', '_JS_V1.f32') + '\n')
    open(base + '_B_fast.js', 'w').write('\n'.join(jo).replace('_JS.f32', '_JSF_V1.f32') + '\nslider -1 sv_prec 1\n')
    open(base + '_B_ffm.js', 'w').write('\n'.join(jo).replace('_JS.f32', '_JSM_V1.f32') + '\nslider -1 sv_prec 2\n')
    return base
def rd(p): return np.fromfile(p, dtype=np.float32).reshape(-1, 2).astype(np.float64)
def jsrun(spec, prep=None):
    r = subprocess.run([os.path.join(T, 'eel/jsfx_run'), prep or PREP, spec], check=True, capture_output=True, text=True)
    m = re.search(r'\(([\d.]+)x realtime', r.stderr)
    return float(m.group(1)) if m else 0.0
def cmp(a, b):
    d = np.abs(a - b)
    return d.max(), math.sqrt((d ** 2).mean()), int((a != b).any(axis=1).sum())
rows = []
for c in cases:
    base = write_specs(c)
    sh(os.path.join(R, 'ref/svref_fmx_strict'), base + '.sv', capture_output=True); os.replace(base + '_REF.f32', base + '_REFS.f32')
    sh(os.path.join(R, 'ref/svref_fmx_fast'), base + '.sv', capture_output=True); os.replace(base + '_REF.f32', base + '_REFF.f32')
    rt_e = jsrun(base + '.js'); rt_f = jsrun(base + '_fast.js'); jsrun(base + '_ffm.js')
    v1 = {}
    for sfx, o in (('.js', '_JS'), ('_fast.js', '_JSF'), ('_ffm.js', '_JSM')):      # baseline renders of the same specs
        bs = base + '_B' + sfx; jsrun(bs, PREPB); os.remove(bs)
        v1[o] = cmp(rd(base + o + '.f32'), rd(base + o + '_V1.f32'))[2]
    off = None
    if c['official']:
        open(base + '_off.sv', 'w').write(open(base + '.sv').read().replace('_REF.f32', '_OFF.f32'))
        subprocess.run([OFFICIAL, base + '_off.sv'], check=True, capture_output=True, cwd=os.path.dirname(OFFICIAL))
        off = rd(base + '_OFF.f32')
    rs, rf, js, jf, jm = (rd(base + s) for s in ('_REFS.f32', '_REFF.f32', '_JS.f32', '_JSF.f32', '_JSM.f32'))
    m1 = cmp(js, rs); m2 = cmp(jm, rf); m3 = cmp(jf, rs); m4 = cmp(rs, rf)
    mo = cmp(jm, off) if off is not None else None
    mos = cmp(off, rs) if off is not None else None
    mof = cmp(off, rf) if off is not None else None
    rows.append(dict(case=c['name'], sr=c['sr'], peak=np.abs(rs).max(),
                     exact_vs_strict_max=m1[0], exact_vs_strict_ndiff=m1[2], ffm_vs_fastbuild_max=m2[0], ffm_vs_fastbuild_ndiff=m2[2],
                     fastjs_vs_strict_max=m3[0], fastjs_vs_strict_rms=m3[1], strict_vs_fastbuild_ndiff=m4[2],
                     official_vs_strict_ndiff='' if mos is None else mos[2], official_vs_fastbuild_ndiff='' if mof is None else mof[2],
                     jsfx_vs_official_max='' if mo is None else mo[0], jsfx_vs_official_ndiff='' if mo is None else mo[2],
                     v1_exact=v1['_JS'], v1_fast=v1['_JSF'], v1_official=v1['_JSM'],
                     rt_exact=rt_e, rt_fast=rt_f, note=c['note']))
    print('%-28s peak %.3f | exact vs strict: %.3g/%d | official mode vs fast build: %.3g/%d | fast JSFX %.2g | strict-vs-fastbuild %d | official: %s (off vs strict %s) | %.1fx/%.1fx' %
          (c['name'], rows[-1]['peak'], m1[0], m1[2], m2[0], m2[2], m3[0], m4[2], '-' if mo is None else '%.3g/%d' % (mo[0], mo[2]),
           '-' if mos is None else mos[2], rt_e, rt_f), flush=True)
    if '--keep' not in sys.argv:
        for s in ('_REFS.f32', '_REFF.f32', '_JS.f32', '_JSF.f32', '_JSM.f32', '_OFF.f32', '_JS_V1.f32', '_JSF_V1.f32', '_JSM_V1.f32'):
            if os.path.exists(base + s): os.remove(base + s)
if ONLY: sys.exit(0)
with open(os.path.join(T, 'results_FMX.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def fmt(x): return '0' if x == 0 else '%.2e' % x
mo = [r for r in rows if r['jsfx_vs_official_ndiff'] != '']
rte = sorted(r['rt_exact'] for r in rows); rtf = sorted(r['rt_fast'] for r in rows)
L = ['# SunVox FMX port: numerical comparison', '',
     'All renders: 1 s (%d frames), host block %d, stereo float32. References: psynths_fm2.cpp + psynths_adsr.cpp compiled by ref/build_fmx.sh (strict IEEE and -O3 -ffast-math), and the official prebuilt sunvox.so (ref/official/svofficial_fmx). JSFX modes: exact = sv_prec 0 (strict order), fast = sv_prec 1 (double), official = sv_prec 2 (default). "ndiff" = frames where L or R differ at all.' % (FR, BLOCK), '',
     '## Summary', '',
     '- cases: %d' % len(rows),
     '- JSFX exact (sv_prec 0) bit-identical to the strict build: %d / %d' % (sum(r['exact_vs_strict_ndiff'] == 0 for r in rows), len(rows)),
     '- 6-operator build (one operator unused) bit-identical to the last 5-operator version in exact / fast / official mode: %d / %d, %d / %d, %d / %d' % (
         sum(r['v1_exact'] == 0 for r in rows), len(rows), sum(r['v1_fast'] == 0 for r in rows), len(rows), sum(r['v1_official'] == 0 for r in rows), len(rows)),
     '- JSFX official mode (sv_prec 2) bit-identical to the -ffast-math build: %d / %d' % (sum(r['ffm_vs_fastbuild_ndiff'] == 0 for r in rows), len(rows)),
     '- JSFX official mode bit-identical to the official sunvox.so: %d / %d compared (%d not comparable: %s)' % (
         sum(r['jsfx_vs_official_ndiff'] == 0 for r in mo), len(mo), len(rows) - len(mo), '; '.join(sorted({r['note'] for r in rows if r['jsfx_vs_official_ndiff'] == ''}))),
     '- max abs error, fast mode (sv_prec 1) vs strict: %s' % fmt(max(r['fastjs_vs_strict_max'] for r in rows)),
     '- offline runner speed (EEL2 bytecode interpreter, not REAPER\'s JIT): exact min %.1fx / median %.1fx realtime; fast median %.1fx' % (rte[0], rte[len(rte) // 2], rtf[len(rtf) // 2]),
     '', '| case | sr | peak | exact vs strict (max / ndiff) | official mode vs fast build | fast JSFX vs strict (max / rms) | strict vs fast build ndiff | official .so vs strict / fast build ndiff | JSFX official mode vs .so (max / ndiff) | RT exact / fast | note |',
     '|---|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    L.append('| %s | %d | %.3f | %s / %d | %s / %d | %s / %s | %d | %s | %s | %.1fx / %.1fx | %s |' % (
        r['case'], r['sr'], r['peak'], fmt(r['exact_vs_strict_max']), r['exact_vs_strict_ndiff'], fmt(r['ffm_vs_fastbuild_max']), r['ffm_vs_fastbuild_ndiff'],
        fmt(r['fastjs_vs_strict_max']), fmt(r['fastjs_vs_strict_rms']), r['strict_vs_fastbuild_ndiff'],
        'n/a' if r['official_vs_strict_ndiff'] == '' else '%d / %d' % (r['official_vs_strict_ndiff'], r['official_vs_fastbuild_ndiff']),
        'n/a' if r['jsfx_vs_official_ndiff'] == '' else '%s / %d' % (fmt(r['jsfx_vs_official_max']), r['jsfx_vs_official_ndiff']),
        r['rt_exact'], r['rt_fast'], r['note']))
open(os.path.join(T, 'results_FMX.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[4:12]))
