#!/usr/bin/env python3
"""SunVox Analog generator (generator2) port: C reference (unmodified psynths_generator2.cpp) vs. JSFX port.
Renders every case through ref/svref_gen2_strict, ref/svref_gen2_fast, ref/official/svofficial_gen2 (prebuilt sunvox.so) and the
JSFX (SunVox/SunVox_AnalogGenerator.jsfx) in its three precision modes; writes tests/results_AnalogGenerator.md + .csv.
usage: python3 tests/run_tests_analoggen.py [--keep] [--only=substring]"""
import os, sys, re, subprocess, csv, math
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_analoggen'); os.makedirs(W, exist_ok=True)
FR = 44100; BLOCK = 256
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
if not os.path.exists(os.path.join(R, 'ref/svref_gen2_fast')): sh(os.path.join(R, 'ref/build_gen2.sh'))
JSFX = os.path.join(R, 'SunVox/SunVox_AnalogGenerator.jsfx')
PREP = os.path.join(W, 'prep')
sh('python3', os.path.join(T, 'eel/jsfx_prep.py'), JSFX, PREP)
OFFICIAL = os.path.join(R, 'ref/official/svofficial_gen2')
ONLY = None
for a in sys.argv:
    if a.startswith('--only='): ONLY = a[7:]

SRC = open(JSFX).read()
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+)', SRC, re.M)
NAMES = {int(n) - 1: v for n, v, d, mn, mx in SL if int(n) <= 22}
OFF = {int(n) - 1: int(mn) for n, v, d, mn, mx in SL if int(n) <= 22 and int(mn) < 0}
# option controllers: SunVox number N (113..127) = ctl index N-1; slider 28.. in SunVox's menu order
OPTNUM = [127, 126, 125, 124, 120, 117, 123, 116, 122, 121, 114, 119, 118, 115, 113]
SLV = {int(n): v for n, v, d, mn, mx in SL}
for k, num in enumerate(OPTNUM): NAMES[num - 1] = SLV[28 + k]
VOL, TYPE, PAN, ATK, REL, SUS, EXP, DUTY, P2, FT, FF, FRS, FEXP, FATK, FREL, FENV, POLY, MODE, NOISE, O2V, O2M, O2PH = range(22)
def OPT(num): return num - 1

melody = [(0, 'on', 57, 127), (5000, 'on', 64, 100), (9000, 'on', 69, 64), (14000, 'off', 57, 0),
          (17777, 'on', 76, 90), (22050, 'off', 64, 0), (26000, 'off', 69, 0), (30001, 'on', 45, 127),
          (35000, 'off', 76, 0), (40000, 'off', 45, 0)]
NZN = 'official binary seeds its noise / random phase from the wall clock: not reproducible'
cases = []
def case(name, ctl, notes=melody, changes=(), sr=44100, official=True, note='', table=None, relnote=0, finetune=0):
    cases.append(dict(name='ag_' + name, ctl=ctl, notes=notes, changes=list(changes), sr=sr, official=official, note=note, table=table,
                      relnote=relnote, finetune=finetune))
NOISY = {3: False, 9: False}
case('default', {})
for t in range(17):
    nz = 10 <= t <= 15
    case('type%02d' % t, {TYPE: t}, official=not nz, note=NZN if nz else '')
    case('type%02d_lq' % t, {TYPE: t, MODE: 2}, official=not nz, note=NZN if nz else '')
    if t in (0, 1, 2, 4, 5, 6, 7, 16):
        case('type%02d_stereo_o2' % t, {TYPE: t, MODE: 0, P2: 1000 + 700, O2V: 20000, PAN: 60, ATK: 40, REL: 60})
case('square_duty', {TYPE: 2, DUTY: 200}, changes=[(10240, DUTY, 900), (20480, DUTY, 0), (30720, DUTY, 1024)])
for ft in range(1, 9):
    case('filt%d' % ft, {FT: ft, FF: 3000, FRS: 800})
    case('filt%d_lq' % ft, {FT: ft, FF: 3000, FRS: 800, MODE: 3})
    case('filt%d_env' % ft, {FT: ft, FF: 9000, FRS: 1200, FENV: 1 + ft % 2, FATK: 120, FREL: 150, TYPE: 1, MODE: 0})
case('filt_zero_freq', {FT: 1, FF: 0, TYPE: 1}, changes=[(15360, FT, 3), (25600, FT, 2)])
case('filt_noexp_res', {FT: 5, FF: 700, FRS: 1530, FEXP: 0, TYPE: 2})
case('filt_sweep', {FT: 1, FRS: 1000, TYPE: 1}, changes=[(i * 2048, FF, (i * 1531) % 14001) for i in range(1, 20)])
case('filt_env_lq', {FT: 6, FF: 6000, FRS: 600, FENV: 2, FATK: 60, FREL: 30, MODE: 2, TYPE: 4})
for m in range(9):
    case('osc2_mode%d' % m, {P2: 1000 + 700, O2M: m, O2V: 20000, TYPE: 1})
    case('osc2_mode%d_sin' % m, {P2: 1000 - 300, O2M: m, O2V: 28000, TYPE: 5, O2PH: 9000})
case('osc2_volchange', {P2: 1003, O2V: 5000}, changes=[(10240, O2V, 30000), (20480, O2V, 32768), (30720, O2M, 2)])
case('osc2_phase', {P2: 1000, OPT(113): 1, O2PH: 16384, TYPE: 2})
case('osc2_phase_max', {P2: 1000, OPT(113): 1, O2PH: 32768, TYPE: 0})
case('osc2_harmonics', {P2: 1000 + 960, TYPE: 16, O2PH: 3000})
case('env_slow', {ATK: 150, REL: 180})
case('env_lin_nosus', {ATK: 90, REL: 120, EXP: 0, SUS: 0})
case('env_change', {ATK: 30, REL: 200}, changes=[(10240, ATK, 200), (20480, REL, 20), (25600, SUS, 0)])
for k, num in enumerate(OPTNUM):
    if num in (121, 118): continue
    ctl = {OPT(num): 1, ATK: 60, REL: 100, FT: 1, FF: 5000, FRS: 700, FENV: 1, FATK: 100, FREL: 100}
    if num == 117: ctl[FT] = 3
    case('opt%d' % num, ctl)
case('opt118_random_phase', {OPT(118): 1, P2: 1010}, official=False, note=NZN)
case('opt121_off', {OPT(121): 0})
case('opt119_retain', {OPT(119): 1, TYPE: 2, P2: 1010})
case('noise_ctl', {NOISE: 120}, official=False, note=NZN)
case('vol_pan', {VOL: 256, PAN: 200, MODE: 0}, changes=[(15360, PAN, 20), (25600, VOL, 30)])
TBL = [((i * 37) % 255) - 127 for i in range(32)]
for t in (4, 8, 16):
    case('table_type%02d' % t, {TYPE: t}, table=TBL)
    case('table_type%02d_lq' % t, {TYPE: t, MODE: 2}, table=TBL)
HARM = [127] + [0] * 31; HARM[2] = -100; HARM[4] = 64; HARM[30] = 127
case('table_harm_sparse', {TYPE: 16}, table=HARM)
case('type_change', {}, changes=[(i * 4096, TYPE, (i * 5) % 17) for i in range(1, 10) if (i * 5) % 17 not in range(10, 16)])
case('mode_change', {FT: 2, FF: 4000}, changes=[(10240, MODE, 0), (20480, MODE, 2), (30720, MODE, 3)])
case('poly2_steal', {POLY: 2, REL: 120})
case('poly1', {POLY: 1, ATK: 30})
dense = []
for i in range(40): dense += [(i * 700, 'on', 40 + (i * 7) % 50, 30 + (i * 13) % 97), (i * 700 + 9000, 'off', 40 + (i * 7) % 50, 0)]
case('dense_poly32_stereo', {POLY: 32, MODE: 0, FT: 1, FF: 8000}, notes=sorted(dense))
case('dense_poly6_steal', {POLY: 6, TYPE: 1}, notes=sorted(dense))
high = [(0, 'on', 100, 127), (4000, 'on', 108, 127), (8000, 'on', 112, 127), (12000, 'on', 115, 127), (16000, 'on', 120, 127),
        (20000, 'on', 30, 127), (24000, 'on', 10, 100)]
case('high_low_notes', {POLY: 8, TYPE: 1}, notes=high)
case('high_low_notes_lq', {POLY: 8, TYPE: 4, MODE: 2}, notes=high)
case('relnote_finetune', {TYPE: 1}, relnote=-12, finetune=37, official=False, note='official harness sends plain note numbers (no module relnote / finetune)')
case('host48k', {FT: 1, FF: 4000}, sr=48000)
case('host96k', {TYPE: 5, MODE: 0}, sr=96000)
case('host48k_harm', {TYPE: 16}, sr=48000)
case('host22k', {}, sr=22050, official=False, note='official sunvox.so renders below 44.1 kHz at 44.1 kHz')
if ONLY: cases = [c for c in cases if ONLY in c['name']]

def write_specs(c):
    base = os.path.join(W, c['name'])
    sv = ['module generator2', 'srate %d' % c['sr'], 'frames %d' % FR, 'block %d' % BLOCK, 'output %s_REF.f32' % base, 'speed 125 6']
    js = ['srate %d' % c['sr'], 'frames %d' % FR, 'block %d' % BLOCK, 'tempo 125', 'output %s_JS.f32' % base]
    for i, v in sorted(c['ctl'].items()):
        sv.append('ctl -1 %d %d' % (i, v)); js.append('slider -1 %s %d' % (NAMES[i], v + OFF.get(i, 0)))
    if c['relnote']: js.append('slider -1 sv_relnote %d' % c['relnote'])
    if c['finetune']: js.append('slider -1 sv_finetune %d' % c['finetune'])
    if c['table']:
        cf = base + '_curve.f32'
        np.array([(v + (0.25 if v >= 0 else -0.25)) / 127 for v in c['table']] + [0] * 224, dtype=np.float32).tofile(cf)
        sv.append('curve -1 %s' % cf)
        js.append('eval 0 ' + ''.join('DRAWN[%d]=%d;' % (i, v) for i, v in enumerate(c['table'])))
    for (tt, i, v) in c['changes']:
        assert tt % BLOCK == 0
        sv.append('ctl %d %d %d' % (tt, i, v)); js.append('slider %d %s %d' % (tt, NAMES[i], v + OFF.get(i, 0)))
    for (tt, kind, note, vel) in c['notes']:
        if kind == 'on':
            sv.append('on %d %d %d %d' % (tt, note, 30720 - (note + c['relnote']) * 256 - c['finetune'], (vel * 128 // 127) * 2)); js.append('midi %d 144 %d %d' % (tt, note, vel))
        else:
            sv.append('off %d %d' % (tt, note)); js.append('midi %d 128 %d 0' % (tt, note))
    open(base + '.sv', 'w').write('\n'.join(sv) + '\n')
    open(base + '.js', 'w').write('\n'.join(js) + '\nslider -1 sv_prec 0\n')
    open(base + '_fast.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JSF.f32') + '\nslider -1 sv_prec 1\n')
    open(base + '_ffm.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JSM.f32') + '\nslider -1 sv_prec 2\n')
    return base
def rd(p): return np.fromfile(p, dtype=np.float32).reshape(-1, 2).astype(np.float64)
def jsrun(spec):
    r = subprocess.run([os.path.join(T, 'eel/jsfx_run'), PREP, spec], check=True, capture_output=True, text=True)
    m = re.search(r'\(([\d.]+)x realtime', r.stderr)
    return float(m.group(1)) if m else 0.0
def cmp(a, b):
    d = np.abs(a - b)
    return d.max(), math.sqrt((d ** 2).mean()), int((a != b).any(axis=1).sum())
rows = []
for c in cases:
    base = write_specs(c)
    sh(os.path.join(R, 'ref/svref_gen2_strict'), base + '.sv', capture_output=True); os.replace(base + '_REF.f32', base + '_REFS.f32')
    sh(os.path.join(R, 'ref/svref_gen2_fast'), base + '.sv', capture_output=True); os.replace(base + '_REF.f32', base + '_REFF.f32')
    rt_e = jsrun(base + '.js'); rt_f = jsrun(base + '_fast.js'); rt_m = jsrun(base + '_ffm.js')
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
                     rt_exact=rt_e, rt_fast=rt_f, rt_official=rt_m, note=c['note']))
    print('%-26s peak %.3f | strict: %.3g/%d | official mode vs fast build: %.3g/%d | fast %.2g | S-F build %d | .so: %s (so-vs-fastbuild %s) | %.1fx/%.1fx/%.1fx' %
          (c['name'], rows[-1]['peak'], m1[0], m1[2], m2[0], m2[2], m3[0], m4[2], '-' if mo is None else '%.3g/%d' % (mo[0], mo[2]),
           '-' if mof is None else mof[2], rt_e, rt_f, rt_m), flush=True)
    if '--keep' not in sys.argv:
        for s in ('_REFS.f32', '_REFF.f32', '_JS.f32', '_JSF.f32', '_JSM.f32', '_OFF.f32'):
            if os.path.exists(base + s): os.remove(base + s)
if ONLY: sys.exit(0)
with open(os.path.join(T, 'results_AnalogGenerator.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def fmt(x): return '0' if x == 0 else '%.2e' % x
mo = [r for r in rows if r['jsfx_vs_official_ndiff'] != '']
rte = sorted(r['rt_exact'] for r in rows); rtf = sorted(r['rt_fast'] for r in rows); rtm = sorted(r['rt_official'] for r in rows)
L = ['# SunVox Analog Generator port: numerical comparison', '',
     'All renders: 1 s (%d frames), host block %d, stereo float32. References: psynths_generator2.cpp compiled by ref/build_gen2.sh (strict IEEE and -O3 -ffast-math), and the official prebuilt sunvox.so (ref/official/svofficial_gen2). JSFX modes: strict = sv_prec 0, fast = sv_prec 1 (double), official = sv_prec 2 (default). "ndiff" = frames where L or R differ at all.' % (FR, BLOCK), '',
     '## Summary', '',
     '- cases: %d' % len(rows),
     '- JSFX strict (sv_prec 0) bit-identical to the strict build: %d / %d' % (sum(r['exact_vs_strict_ndiff'] == 0 for r in rows), len(rows)),
     '- JSFX official mode (sv_prec 2) bit-identical to the -ffast-math build: %d / %d' % (sum(r['ffm_vs_fastbuild_ndiff'] == 0 for r in rows), len(rows)),
     '- JSFX official mode bit-identical to the official sunvox.so: %d / %d compared (%d not comparable: %s)' % (
         sum(r['jsfx_vs_official_ndiff'] == 0 for r in mo), len(mo), len(rows) - len(mo), '; '.join(sorted({r['note'] for r in rows if r['jsfx_vs_official_ndiff'] == ''}))),
     '- official sunvox.so bit-identical to the -ffast-math build: %d / %d compared' % (sum(r['official_vs_fastbuild_ndiff'] == 0 for r in mo), len(mo)),
     '- max abs error, fast mode (sv_prec 1) vs strict: %s' % fmt(max(r['fastjs_vs_strict_max'] for r in rows)),
     '- offline runner speed (EEL2 bytecode interpreter, not REAPER\'s JIT): strict median %.1fx, official median %.1fx (min %.1fx), fast median %.1fx realtime' % (
         rte[len(rte) // 2], rtm[len(rtm) // 2], rtm[0], rtf[len(rtf) // 2]),
     '', '| case | sr | peak | strict vs strict build (max / ndiff) | official mode vs fast build | fast JSFX vs strict (max / rms) | strict vs fast build ndiff | .so vs strict / fast build ndiff | JSFX official vs .so (max / ndiff) | RT strict / fast / official | note |',
     '|---|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    L.append('| %s | %d | %.3f | %s / %d | %s / %d | %s / %s | %d | %s | %s | %.1fx / %.1fx / %.1fx | %s |' % (
        r['case'], r['sr'], r['peak'], fmt(r['exact_vs_strict_max']), r['exact_vs_strict_ndiff'], fmt(r['ffm_vs_fastbuild_max']), r['ffm_vs_fastbuild_ndiff'],
        fmt(r['fastjs_vs_strict_max']), fmt(r['fastjs_vs_strict_rms']), r['strict_vs_fastbuild_ndiff'],
        'n/a' if r['official_vs_strict_ndiff'] == '' else '%d / %d' % (r['official_vs_strict_ndiff'], r['official_vs_fastbuild_ndiff']),
        'n/a' if r['jsfx_vs_official_ndiff'] == '' else '%s / %d' % (fmt(r['jsfx_vs_official_max']), r['jsfx_vs_official_ndiff']),
        r['rt_exact'], r['rt_fast'], r['rt_official'], r['note']))
open(os.path.join(T, 'results_AnalogGenerator.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[4:13]))
