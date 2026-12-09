#!/usr/bin/env python3
"""SunVox Vocal filter port: C reference (unmodified psynths_vocal_filter.cpp) vs. JSFX port.
Renders every case through ref/svref_vocal_strict, ref/svref_vocal_fast, ref/official/svofficial_vocal (prebuilt sunvox.so)
and the JSFX (SunVox/SunVox_VocalFilter.jsfx) in its three precision modes; writes tests/results_VocalFilter.md + .csv.
usage: python3 tests/run_tests_vocal.py [--keep] [--only=substring]"""
import os, sys, re, subprocess, csv, math
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_vocal'); os.makedirs(W, exist_ok=True)
BLOCK = 256
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
if not os.path.exists(os.path.join(R, 'ref/svref_vocal_fast')): sh(os.path.join(R, 'ref/build_vocal.sh'))
PREP = os.path.join(W, 'prep')
sh('python3', os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_VocalFilter.jsfx'), PREP)
OFFICIAL = os.path.join(R, 'ref/official/svofficial_vocal')
ONLY = None
for a in sys.argv:
    if a.startswith('--only='): ONLY = a[7:]

# slider var per SunVox ctl index (slider n = ctl n-1)
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+)', open(os.path.join(R, 'SunVox/SunVox_VocalFilter.jsfx')).read(), re.M)
NAMES = {int(n) - 1: v for n, v, d, mn, mx in SL}
VOL, WID, INT, NF, VOW, VOI, MONO, RND, SEED, V1, V2, V3, V4, V5 = range(14)

rng = np.random.default_rng(4242)
INPUTS = {}
def mkin(name, a, fr):
    a = np.asarray(a, dtype=np.float32).reshape(-1, 2)[:fr]
    p = os.path.join(W, 'in_%s.f32' % name); a.tofile(p); INPUTS[name] = (p, fr)
def mono(x): return np.stack([x, x], 1)
FR = 44100
t = np.arange(FR * 7)
mkin('noise', rng.uniform(-0.5, 0.5, (FR, 2)), FR)                                # uncorrelated L / R
mkin('saw', mono(((t[:FR] * 110.0 / 44100) % 1.0) - 0.5), FR)
mkin('saw2', np.stack([((t[:FR] * 110.0 / 44100) % 1.0) - 0.5, ((t[:FR] * 164.0 / 44100) % 1.0) - 0.5], 1), FR)
sw = 0.9 * np.sin(2 * np.pi * np.cumsum(20.0 * (1000.0 ** (t[:FR] / FR))) / 44100)    # 20 Hz .. 20 kHz sweep
mkin('sweep', mono(sw), FR)
mkin('sweep2', mono(2.0 * sw), FR)                                                # clips the sums a bit: big levels
imp = np.zeros(FR); imp[::2000] = 1.0; imp[500] = -1
mkin('impulse', mono(imp), FR)
b = np.zeros((FR, 2)); b[:11025] = rng.uniform(-1, 1, (11025, 2)) * 0.5
mkin('burst', b, FR)                                                              # noise burst, then silence
mkin('tiny', rng.uniform(-1, 1, (FR, 2)) * 1e-30, FR)                             # float32 subnormal-ish range
mkin('zero', np.zeros((FR, 2)), FR)
lb = np.zeros((FR * 7, 2)); lb[:11025] = rng.uniform(-1, 1, (11025, 2)) * 0.5; lb[FR * 6:FR * 6 + 11025] = rng.uniform(-1, 1, (11025, 2)) * 0.5
mkin('longburst', lb, FR * 7)                                                     # 7 s: burst, > 4 s of silence, burst

cases = []
def case(name, ctl=None, changes=(), inp='noise', sr=44100, official=True, note='', frames=None):
    cases.append(dict(name='vf_' + name, ctl=ctl or {}, changes=list(changes), inp=inp, sr=sr, official=official, note=note, frames=frames))

case('default', {})
case('default_saw', {}, inp='saw')
for v in (0, 1, 31, 32, 63, 64, 100, 127, 128, 160, 191, 192, 224, 255, 256):
    case('vowel%03d' % v, {VOW: v}, inp='saw')
for vt in range(4):
    for v in (0, 64, 128, 200, 256):
        case('voice%d_vowel%03d' % (vt, v), {VOI: vt, VOW: v}, inp='saw2')
for n in range(1, 6):
    case('formants%d' % n, {NF: n, VOW: 70}, inp='noise')
    case('formants%d_mono' % n, {NF: n, VOW: 70, MONO: 1}, inp='saw2')
    case('formants%d_stereo_saw2' % n, {NF: n, VOW: 150, VOI: 2}, inp='saw2')
for w in (0, 1, 5, 32, 64, 128, 200, 256):
    case('width%03d' % w, {WID: w, VOW: 90}, inp='noise')
for i in (0, 1, 20, 64, 128, 200, 256):
    case('intensity%03d' % i, {INT: i, VOW: 40}, inp='saw')
for v in (0, 1, 100, 256, 300, 512):
    case('volume%03d' % v, {VOL: v}, inp='noise')
case('volume_big_sweep', {VOL: 512, INT: 256, WID: 256}, inp='sweep2')
case('mono_default', {MONO: 1}, inp='saw2')
case('mono_noise', {MONO: 1, VOW: 100}, inp='noise')
for r, sd in ((1, 0), (100, 0), (512, 0), (1024, 0), (300, 1), (300, 777), (1024, 32768), (700, 12345)):
    for vt in (0, 3):
        case('random%d_seed%d_voice%d' % (r, sd, vt), {RND: r, SEED: sd, VOI: vt, VOW: 130}, inp='saw')
case('random_vowelsweep', {RND: 800, SEED: 5}, changes=[(i * 2560, VOW, (i * 29) % 257) for i in range(1, 17)], inp='saw')
for name, vm in (('rev', (4, 3, 2, 1, 0)), ('same', (2, 2, 2, 2, 2)), ('swap', (1, 0, 3, 2, 4)), ('zeros', (0, 0, 0, 0, 0))):
    for v in (30, 90, 180, 256):
        case('vmap_%s_vowel%03d' % (name, v), {V1: vm[0], V2: vm[1], V3: vm[2], V4: vm[3], V5: vm[4], VOW: v}, inp='saw2')
case('zero_amp_formants', {INT: 0, VOW: 0, NF: 5}, inp='noise', note='level 0 formants are skipped (state frozen)')
case('zero_amp_changes', {INT: 0}, changes=[(10240, INT, 128), (20480, INT, 0), (30720, INT, 60)], inp='noise')
case('all_zero_amp', {VOL: 0}, inp='noise')
case('vowel_automation', {}, changes=[(i * 1024, VOW, (i * 37) % 257) for i in range(1, 43)], inp='saw')
case('param_changes', {VOW: 20}, changes=[(2560, WID, 30), (5120, INT, 200), (7680, NF, 3), (10240, VOI, 2), (12800, VOL, 400),
                                          (15360, MONO, 1), (17920, RND, 600), (20480, SEED, 9), (23040, V3, 4), (25600, NF, 5),
                                          (28160, MONO, 0), (30720, VOW, 250), (33280, VOI, 3), (35840, RND, 0), (38400, WID, 256)], inp='noise')
case('formants_down_up', {}, changes=[(8192, NF, 2), (16384, NF, 5), (24576, NF, 1), (32768, NF, 4)], inp='noise')
case('mono_toggle', {}, changes=[(8192, MONO, 1), (16384, MONO, 0), (24576, MONO, 1)], inp='saw2')
case('impulse_default', {WID: 20, VOW: 60}, inp='impulse')
case('burst_ring', {WID: 0, VOW: 60}, inp='burst', note='narrow formants ring after the burst')
case('burst_default', {}, inp='burst')
case('silence', {}, inp='zero')
case('tiny_input', {VOW: 100}, inp='tiny')
case('sweep', {VOW: 0}, inp='sweep')
case('sweep_wide', {VOW: 128, WID: 256, NF: 3}, inp='sweep')
case('long_silence_cut', {WID: 0, VOW: 40}, inp='longburst', frames=FR * 7, note='7 s: burst, silence, burst. The module goes silent after 4 s of silent input: sample-exact in the JSFX, at a buffer boundary in sunvox (the JSFX output differs only in a sub -128 dB decay tail of up to one buffer)')
for sr in (48000, 96000, 88200):
    case('srate%d' % sr, {VOW: 100}, sr=sr, inp='saw')
case('srate32000', {VOW: 100}, sr=32000, official=False, inp='saw', note='official sunvox.so renders below 44.1 kHz at 44.1 kHz')
case('srate22050', {VOW: 100}, sr=22050, official=False, inp='saw', note='official sunvox.so renders below 44.1 kHz at 44.1 kHz')
case('srate8000', {VOW: 100, NF: 3}, sr=8000, official=False, inp='saw', note='official sunvox.so renders below 44.1 kHz at 44.1 kHz')
ROBUST = dict(name='vf_srate8000_random_unstable', ctl={VOW: 100, RND: 1024, SEED: 3}, changes=[], inp='saw', sr=8000, official=False, note='', frames=None)
case('srate192000', {VOW: 100, WID: 256}, sr=192000, inp='saw')
if ONLY: cases = [c for c in cases if ONLY in c['name']]

def write_specs(c):
    base = os.path.join(W, c['name']); p, fr = INPUTS[c['inp']]
    fr = c['frames'] or FR
    sv = ['module vocal_filter', 'srate %d' % c['sr'], 'frames %d' % fr, 'block %d' % BLOCK, 'output %s_REF.f32' % base, 'speed 125 6', 'input ' + p]
    js = ['srate %d' % c['sr'], 'frames %d' % fr, 'block %d' % BLOCK, 'tempo 125', 'output %s_JS.f32' % base, 'input ' + p]
    for i, v in sorted(c['ctl'].items()):
        sv.append('ctl -1 %d %d' % (i, v)); js.append('slider -1 %s %d' % (NAMES[i], v))
    for (tt, i, v) in c['changes']:
        assert tt % BLOCK == 0
        sv.append('ctl %d %d %d' % (tt, i, v)); js.append('slider %d %s %d' % (tt, NAMES[i], v))
    open(base + '.sv', 'w').write('\n'.join(sv) + '\n')
    open(base + '_s.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JS.f32') + '\nslider -1 sv_prec 0\n')
    open(base + '_f.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JSF.f32') + '\nslider -1 sv_prec 1\n')
    # official engine quirk (not part of the module): after a mono -> stereo switch the engine delivers silence on
    # input channel 1 for the first buffer, so the official-mode comparison applies the same to the JSFX input
    jo = list(js); mono = c['ctl'].get(MONO, 0); zb = []
    for (tt, i, v) in c['changes']:
        if i == MONO:
            if mono and not v: zb.append(tt)
            mono = v
    if zb:
        x = np.fromfile(p, dtype=np.float32).reshape(-1, 2).copy()
        for tt in zb: x[tt:tt + BLOCK, 1] = 0
        zp = os.path.join(W, 'in_%s_z.f32' % c['name']); x.tofile(zp)
        jo = [l.replace('input ' + p, 'input ' + zp) for l in jo]
    open(base + '_o.js', 'w').write('\n'.join(jo).replace('_JS.f32', '_JSM.f32') + '\nslider -1 sv_prec 2\n')
    return base, fr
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
    base, fr = write_specs(c)
    sh(os.path.join(R, 'ref/svref_vocal_strict'), base + '.sv', capture_output=True); os.replace(base + '_REF.f32', base + '_REFS.f32')
    sh(os.path.join(R, 'ref/svref_vocal_fast'), base + '.sv', capture_output=True); os.replace(base + '_REF.f32', base + '_REFF.f32')
    rt_s = jsrun(base + '_s.js'); rt_f = jsrun(base + '_f.js'); rt_m = jsrun(base + '_o.js')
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
                     rt_exact=rt_s, rt_fast=rt_f, rt_official=rt_m, note=c['note']))
    print('%-30s peak %.3f | strict: %.3g/%d | official mode vs .so: %s | vs fast build %.3g/%d | fast JSFX %.2g | strict-vs-fastbuild %d | off vs strict %s | %.1fx/%.1fx/%.1fx' %
          (c['name'], rows[-1]['peak'], m1[0], m1[2], '-' if mo is None else '%.3g/%d' % (mo[0], mo[2]), m2[0], m2[2], m3[0], m4[2],
           '-' if mos is None else mos[2], rt_s, rt_m, rt_f), flush=True)
    if '--keep' not in sys.argv:
        for s in ('_REFS.f32', '_REFF.f32', '_JS.f32', '_JSF.f32', '_JSM.f32', '_OFF.f32'):
            if os.path.exists(base + s): os.remove(base + s)
def robust():
    base, fr = write_specs(ROBUST)
    sh(os.path.join(R, 'ref/svref_vocal_strict'), base + '.sv', capture_output=True)
    ref = rd(base + '_REF.f32'); out = []
    for sfx, name in (('_s.js', 'exact'), ('_f.js', 'fast'), ('_o.js', 'official')):
        jsrun(base + sfx)
        j = rd(base + {'_s.js': '_JS.f32', '_f.js': '_JSF.f32', '_o.js': '_JSM.f32'}[sfx])
        out.append('%s %s (peak %.3g)' % (name, 'finite' if np.isfinite(j).all() else 'NOT FINITE', np.nanmax(np.abs(j))))
    msg = 'robustness, 8 kHz with random formants up to 8 kHz (SunVox reference: %s): JSFX %s' % ('blows up to NaN' if not np.isfinite(ref).all() else 'finite', ', '.join(out))
    print(msg, flush=True); return msg
ROB = robust()
if ONLY: sys.exit(0)
with open(os.path.join(T, 'results_VocalFilter.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def fmt(x): return '0' if x == 0 else '%.2e' % x
mo = [r for r in rows if r['jsfx_vs_official_ndiff'] != '']
rte = sorted(r['rt_exact'] for r in rows); rtm = sorted(r['rt_official'] for r in rows); rtf = sorted(r['rt_fast'] for r in rows)
L = ['# SunVox Vocal filter port: numerical comparison', '',
     'All renders: 1 s (44100 frames; the long-silence case 7 s), host block %d, stereo float32. References: psynths_vocal_filter.cpp compiled by ref/build_vocal.sh (strict IEEE and -O3 -ffast-math), and the official prebuilt sunvox.so (ref/official/svofficial_vocal). JSFX modes: exact = sv_prec 0 (strict order), fast = sv_prec 1 (double), official = sv_prec 2 (default). "ndiff" = frames where L or R differ at all.' % BLOCK, '',
     '## Summary', '',
     '- cases: %d' % len(rows),
     '- JSFX exact (sv_prec 0) bit-identical to the strict build: %d / %d' % (sum(r['exact_vs_strict_ndiff'] == 0 for r in rows), len(rows)),
     '- JSFX official mode (sv_prec 2) bit-identical to the official sunvox.so: %d / %d compared (%d not comparable: %s)' % (
         sum(r['jsfx_vs_official_ndiff'] == 0 for r in mo), len(mo), len(rows) - len(mo), '; '.join(sorted({r['note'] for r in rows if r['jsfx_vs_official_ndiff'] == ''}))),
     '- JSFX official mode bit-identical to the LOCAL -ffast-math build (svref_vocal_fast): %d / %d (that build is not the official one: gcc vectorizes the coefficient code with libmvec here, the official binary uses scalar sincosf)' % (
         sum(r['ffm_vs_fastbuild_ndiff'] == 0 for r in rows), len(rows)),
     '- max abs error of the official mode vs the official .so: %s' % fmt(max(r['jsfx_vs_official_max'] for r in mo)),
     '- max abs error, fast mode (sv_prec 1) vs strict: %s' % fmt(max(r['fastjs_vs_strict_max'] for r in rows)),
     '- ' + ROB,
     '- offline runner speed (EEL2 bytecode interpreter, not REAPER\'s JIT): exact min %.1fx / median %.1fx realtime; official median %.1fx; fast median %.1fx' % (rte[0], rte[len(rte) // 2], rtm[len(rtm) // 2], rtf[len(rtf) // 2]),
     '', '| case | sr | peak | exact vs strict (max / ndiff) | official mode vs fast build | fast JSFX vs strict (max / rms) | strict vs fast build ndiff | official .so vs strict / fast build ndiff | JSFX official mode vs .so (max / ndiff) | RT exact / official / fast | note |',
     '|---|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    L.append('| %s | %d | %.3f | %s / %d | %s / %d | %s / %s | %d | %s | %s | %.1fx / %.1fx / %.1fx | %s |' % (
        r['case'], r['sr'], r['peak'], fmt(r['exact_vs_strict_max']), r['exact_vs_strict_ndiff'], fmt(r['ffm_vs_fastbuild_max']), r['ffm_vs_fastbuild_ndiff'],
        fmt(r['fastjs_vs_strict_max']), fmt(r['fastjs_vs_strict_rms']), r['strict_vs_fastbuild_ndiff'],
        'n/a' if r['official_vs_strict_ndiff'] == '' else '%d / %d' % (r['official_vs_strict_ndiff'], r['official_vs_fastbuild_ndiff']),
        'n/a' if r['jsfx_vs_official_ndiff'] == '' else '%s / %d' % (fmt(r['jsfx_vs_official_max']), r['jsfx_vs_official_ndiff']),
        r['rt_exact'], r['rt_official'], r['rt_fast'], r['note']))
open(os.path.join(T, 'results_VocalFilter.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[4:14]))
