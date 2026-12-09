#!/usr/bin/env python3
"""SunVox FFT port: C reference (unmodified psynths_fft.cpp + lib_dsp fft()) vs. JSFX port.
Renders every case through ref/svref_fft_strict, ref/svref_fft_fast, ref/official/svofficial_fft (prebuilt sunvox.so) and
the JSFX (SunVox/SunVox_FFT.jsfx) in its three precision modes; writes tests/results_FFT.md + .csv (renders in work_fft/).
The JSFX works in internal blocks of 128 host frames and hears its input one block late, so the references run with
block = 128 and the JSFX output is compared 128 frames later. The first 128 input frames are silent in every render
(the official engine drops/zeroes the first input block while it connects the module's channels).
usage: python3 tests/run_tests_fft.py [--keep] [--only=substring] [--jobs=N]"""
import os, sys, re, subprocess, csv, math, time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_fft'); os.makedirs(W, exist_ok=True)
CH = 128
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
for b, s in (('ref/svref_fft_fast', 'ref/build_fft.sh'), ('tests/eel/jsfx_run_fft', 'tests/eel/build_fft.sh')):
    if not os.path.exists(os.path.join(R, b)): sh(os.path.join(R, s))
PREP = os.path.join(W, 'prep')
sh('python3', os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_FFT.jsfx'), PREP)
OFFICIAL = os.path.join(R, 'ref/official/svofficial_fft')
ONLY = None; KEEP = False; JOBS = 8
for a in sys.argv:
    if a.startswith('--only='): ONLY = a[7:].split(',')
    if a == '--keep': KEEP = True
    if a.startswith('--jobs='): JOBS = int(a[7:])
VARS = ['sv_srate', 'sv_stereo', 'sv_bufsz', 'sv_overlap', 'sv_fb', 'sv_nr', 'sv_pg', 'sv_ap', 'sv_rf', 'sv_rp', 'sv_rpl', 'sv_shift',
        'sv_d1', 'sv_d2', 'sv_hp', 'sv_lp', 'sv_vol']
SEED = 16838            # the reference's noise_seed: stime_ns() = 0 + first pseudo_random() of the global LCG (state 1)
N = 44100 * 2
rng = np.random.default_rng(4242)
t = np.arange(N + 4096)
def silent_first(a): a = a.copy(); a[:CH] = 0; return a
INP = {}
def mk(name, l, r=None):
    r = l if r is None else r
    a = silent_first(np.stack([l, r], 1)).astype(np.float32); p = os.path.join(W, 'in_%s.f32' % name); a.tofile(p); INP[name] = p
mk('noise', rng.uniform(-0.5, 0.5, len(t)), rng.uniform(-0.5, 0.5, len(t)))
sw = 0.6 * np.sin(2 * np.pi * np.cumsum(np.geomspace(60, 18000, len(t))) / 44100)
mk('sweep', sw, 0.6 * np.sin(2 * np.pi * np.cumsum(np.geomspace(18000, 60, len(t))) / 44100))
mk('chord', 0.2 * (np.sin(2 * np.pi * 220 * t / 44100) + np.sin(2 * np.pi * 277.18 * t / 44100) + np.sin(2 * np.pi * 329.63 * t / 44100) + np.sin(2 * np.pi * 3520.7 * t / 44100)))
imp = np.zeros(len(t)); imp[::3001] = 0.9; mk('imp', imp, np.roll(imp, 700))
burst = np.zeros(len(t)); burst[2000:12000] = rng.uniform(-0.7, 0.7, 10000); mk('burst', burst, np.roll(burst, 100))
sub = (rng.uniform(-1, 1, len(t)) * 3e-39).astype(np.float32); mk('denorm', sub)
loud = np.clip(rng.normal(0, 1.0, len(t)), -2.5, 2.5); mk('loud', loud)

cases = []
def case(name, ctl=None, inp='noise', sr=44100, frames=44100, changes=(), official=True, note='', block=256, seed=True, skip=()):
    ctl = dict(ctl or {}); ctl.setdefault(1, 1)       # stereo unless stated
    cases.append(dict(name='fft_' + name, ctl=ctl, inp=inp, sr=sr, frames=frames, changes=list(changes), official=official, note=note, jsblock=block, seed=seed, skip=list(skip)))
NZ = 'official seeds its noise from the clock: not reproducible'
case('default')
case('default_chord', inp='chord')
case('default_sweep', inp='sweep')
case('default_mono', {1: 0}, inp='noise')
for bs in range(8):
    for ov in range(3):
        if bs in (0, 2, 4, 5, 7) or ov == 1:
            case('buf%d_ov%d' % (64 << bs, ov), {2: bs, 3: ov}, inp='chord' if ov == 2 else 'noise', frames=30000 if bs == 7 else 44100)
case('fb_8000', {4: 8000}, inp='chord'); case('fb_28000_ov0', {4: 28000, 3: 0}, inp='chord'); case('fb_16384_ov2', {4: 16384, 3: 2}, inp='burst', frames=44100)
case('fb_burst_mono', {4: 20000, 1: 0}, inp='burst')
for v in (200, 3000, 16000, 32768): case('noisered_%d' % v, {5: v}, inp='noise' if v < 3000 else 'chord')
case('noisered_ov2', {5: 5000, 3: 2}, inp='chord')
for v in (0, 4000, 12000, 20000, 32768): case('phasegain_%d' % v, {6: v}, inp='chord')
case('phasegain_0_noise', {6: 0}, inp='noise'); case('phasegain_24000_ov0', {6: 24000, 3: 0}, inp='noise')
for v in (4000, 16384, 32768): case('allpass_%d' % v, {7: v}, inp='chord')
case('allpass_ov2_mono', {7: 9000, 3: 2, 1: 0}, inp='noise')
for v in (200, 2000, 12000, 32768): case('randfreq_%d' % v, {8: v}, inp='noise' if v < 2000 else 'chord', official=False, note=NZ)
for v in (500, 8000, 32768): case('randphase_%d' % v, {9: v}, inp='chord', official=False, note=NZ)
for v in (300, 9000, 32768): case('randphaselite_%d' % v, {10: v}, inp='chord', official=False, note=NZ)
for v in (4096 - 1000, 4096 - 17, 4096 + 1, 4096 + 5, 4096 + 700, 4096 + 4096, 0):
    case('shift_%+d' % (v - 4096), {11: v}, inp='chord')
case('shift_ov0', {11: 4096 + 300, 3: 0}, inp='noise'); case('shift_ov2_mono', {11: 4096 - 123, 3: 2, 1: 0}, inp='noise')
case('shift_buf8192_ov2', {11: 4096 + 77, 3: 2, 2: 7}, inp='chord', frames=30000)
case('shift_buf64_ov2', {11: 4096 + 9, 3: 2, 2: 0}, inp='chord')
for v in (500, 8000, 20000, 32768): case('deform1_%d' % v, {12: v}, inp='chord')
for v in (3000, 16000, 32768): case('deform2_%d' % v, {13: v}, inp='noise')
case('deform2_chord_loud', {13: 20000}, inp='loud')
for lo, hi in ((0, 32768), (2000, 32768), (0, 12000), (5000, 20000), (20000, 5000), (30000, 32768), (0, 0), (32768, 32768), (400, 400)):
    case('cut_%d_%d' % (lo, hi), {14: lo, 15: hi}, inp='noise')
case('cut_ov2', {14: 3000, 15: 18000, 3: 2}, inp='noise')
for v in (0, 1, 9000, 20000, 31000): case('volume_%d' % v, {16: v}, inp='chord')
case('combo_a', {4: 6000, 5: 800, 6: 22000, 7: 3000, 11: 4096 + 200, 12: 3000, 13: 8000, 14: 1000, 15: 25000, 16: 25000, 3: 2}, inp='chord', official=False, note='')
case('combo_b', {2: 3, 3: 0, 11: 4096 - 40, 7: 12000, 12: 12000, 16: 20000}, inp='noise')
case('combo_c', {2: 6, 3: 2, 5: 300, 11: 4096 + 33, 4: 3000, 13: 5000}, inp='burst', frames=44100)
case('combo_random', {2: 3, 3: 2, 8: 1500, 9: 2500, 10: 1200, 11: 4096 + 40, 4: 5000}, inp='chord', official=False, note=NZ)
case('denorm_in', {}, inp='denorm'); case('loud_in', {13: 9000, 12: 100}, inp='loud')
case('impulse_ov2', {3: 2, 11: 4096 + 11}, inp='imp'); case('impulse_ov0_phase', {3: 0, 6: 9000}, inp='imp')
# sample rate control (resampler pair) at the 44.1 kHz host
for i, rate in enumerate([8000, 11025, 16000, 22050, 32000, 44100, 48000, 88200, 96000, 192000]):
    if i != 5: case('srate_%d' % rate, {0: i}, inp='chord', official=(rate >= 11025), note='' if rate >= 11025 else '')
case('srate_48000_ov2_shift', {0: 6, 3: 2, 11: 4096 + 50}, inp='noise')
case('srate_16000_buf256_mono', {0: 2, 2: 2, 1: 0}, inp='noise')
case('srate_32000_nr', {0: 4, 5: 700, 2: 3}, inp='chord')
case('srate_8000_ov0', {0: 0, 3: 0}, inp='sweep')
# other host rates (module default 44.1 kHz resampled to the host; module rate = host rate = no resampler)
for hs in (48000, 96000, 88200, 192000):
    case('host%d_default' % hs, {}, inp='chord', sr=hs, frames=int(hs * 0.7))
    case('host%d_srate44100_ov2' % hs, {3: 2}, inp='noise', sr=hs, frames=int(hs * 0.7))
case('host48000_srate48000', {0: 6}, inp='chord', sr=48000, frames=33000)
case('host48000_srate96000_shift', {0: 8, 11: 4096 + 60}, inp='noise', sr=48000, frames=33000)
case('host96000_srate48000_ov2', {0: 6, 3: 2}, inp='chord', sr=96000, frames=60000)
case('host22050_default', {}, inp='chord', sr=22050, official=False, note='the library renders sample rates below 44.1 kHz as 44.1 kHz', frames=22000)
# parameter changes during playback (applied at 256-frame block starts)
case('chg_bufsize', {2: 3}, inp='chord', changes=[(10240, 2, 5), (20480, 2, 1), (30720, 2, 7)])
case('chg_overlap', {2: 4}, inp='noise', changes=[(8192, 3, 2), (16384, 3, 0), (24576, 3, 1), (32768, 3, 2)])
case('chg_shift_phase', {}, inp='chord', changes=[(8192, 11, 4096 + 100), (16384, 6, 5000), (24576, 11, 4096 - 100), (32768, 6, 16384)])
case('chg_stereo', {1: 0}, inp='noise', changes=[(12288, 1, 1), (24576, 1, 0)], skip=[(13312, 13440)], note='official: the first block after mono->stereo has a silent right input (engine start-up artifact, 128 frames masked)')
case('chg_srate', {}, inp='chord', changes=[(10240, 0, 6), (20480, 0, 2), (30720, 0, 5)])
case('chg_cut_vol', {}, inp='noise', changes=[(8192, 14, 3000), (16384, 15, 9000), (24576, 16, 12000), (32768, 14, 0)])
case('chg_feedback', {3: 1}, inp='burst', changes=[(10240, 4, 18000), (30720, 4, 0)])
# the JSFX is chunked internally: other host block sizes must give identical results
case('blk64', {3: 2}, inp='chord', block=64); case('blk512', {3: 2}, inp='chord', block=512); case('blk100', {3: 2, 11: 4096 + 5}, inp='chord', block=100)
case('blk97_srate48000', {0: 6, 3: 2}, inp='noise', block=97)
if ONLY: cases = [c for c in cases if any(o in c['name'] for o in ONLY)]

def run(cmd, **k):
    r = subprocess.run(cmd, capture_output=True, text=True, **k)
    return r
def spec_lines(c):
    L = ['srate %d' % c['sr'], 'frames %d' % c['frames'], 'block %d' % CH, 'input %s' % INP[c['inp']]]
    return L
def render_js(c, out, prec):
    L = ['srate %d' % c['sr'], 'frames %d' % c['frames'], 'block %d' % c['jsblock'], 'input %s' % INP[c['inp']], 'output %s' % out, 'slider -1 sv_prec %d' % prec]
    if c['seed']: L.append('slider -1 sv_seed %d' % SEED)
    for i, v in c['ctl'].items(): L.append('slider -1 %s %d' % (VARS[i], v))
    for tt, i, v in c['changes']: L.append('slider %d %s %d' % (tt, VARS[i], v))
    sp = out + '.spec'; open(sp, 'w').write('\n'.join(L) + '\n')
    t0 = time.time(); r = run([os.path.join(T, 'eel/jsfx_run_fft'), PREP, sp])
    if r.returncode: raise RuntimeError(r.stderr)
    m = re.search(r'\(([\d.]+)x realtime', r.stderr)
    return float(m.group(1)) if m else 0
def ld(f, n):
    a = np.fromfile(f, dtype='<f4').reshape(-1, 2)
    return a[:n]
def do_case(c):
    n = c['name']; base = os.path.join(W, n)
    rs = spec_lines(c) + ['ctl -1 %d %d' % (i, v) for i, v in c['ctl'].items()] + ['ctl %d %d %d' % (tt, i, v) for tt, i, v in c['changes']]
    res = dict(name=n, note=c['note'])
    outs = {}
    for kind, exe in (('strict', 'ref/svref_fft_strict'), ('fastbuild', 'ref/svref_fft_fast')):
        open(base + '_%s.spec' % kind, 'w').write('module fft\n' + '\n'.join(rs) + '\noutput %s_%s.f32\n' % (base, kind) + '\n')
        r = run([os.path.join(R, exe), base + '_%s.spec' % kind])
        if r.returncode: raise RuntimeError(r.stderr)
        outs[kind] = ld(base + '_%s.f32' % kind, c['frames'])
    if c['official']:
        open(base + '_off.spec', 'w').write('module fft\n' + '\n'.join(rs) + '\noutput %s_off.f32\n' % base)
        r = run([OFFICIAL, base + '_off.spec'], cwd=os.path.join(R, 'ref/official'))
        if r.returncode: raise RuntimeError(r.stderr)
        outs['official'] = ld(base + '_off.f32', c['frames'])
    res['rt'] = {}
    for prec in (0, 1, 2):
        res['rt'][prec] = render_js(c, base + '_js%d.f32' % prec, prec)
        j = ld(base + '_js%d.f32' % prec, c['frames'])
        j = j[CH:]; m = len(j)
        for kind in outs:
            d = (j.astype(np.float64) - outs[kind][:m].astype(np.float64))
            for a, b in c['skip']: d[a:b] = 0
            res[(prec, kind)] = (float(np.abs(d).max()), float(np.sqrt((d ** 2).mean())), int((d != 0).any(axis=1).sum()))
    res['sig'] = float(np.abs(outs['strict']).max())
    if not KEEP:
        for f in os.listdir(W):
            if re.fullmatch(re.escape(n) + r'_(strict|fastbuild|off|js[012])\.f32', f): os.remove(os.path.join(W, f))
    return res

t0 = time.time()
with ThreadPoolExecutor(JOBS) as ex: results = list(ex.map(do_case, cases))
print('ran %d cases in %.0f s' % (len(cases), time.time() - t0))
def ident(r, key): return key in r and r[key][2] == 0
rows = []
for r in results:
    rows.append(r)
nst = sum(ident(r, (0, 'strict')) for r in rows)
nof_c = [r for r in rows if (2, 'official') in r]
nof = sum(ident(r, (2, 'official')) for r in nof_c)
out = ['# FFT port: test results', '', 'Cases: %d (1 s each unless stated; references run with block 128).' % len(rows), '',
       '- Precision 0 (source order) vs strict reference: **%d/%d bit-identical**' % (nst, len(rows)),
       '- Precision 2 (official) vs official sunvox.so: **%d/%d bit-identical** (%d cases are not comparable: clock-seeded noise or host < 44.1 kHz)' % (nof, len(nof_c), len(rows) - len(nof_c)),
       '- Precision 1 (fast): max abs error vs strict ref %.2e (worst case), median of case maxima %.2e' % (max(r[(1, 'strict')][0] for r in rows), float(np.median([r[(1, 'strict')][0] for r in rows]))), '',
       '| case | peak | P0 vs strict (max, nframes differ) | P2 vs official (max, RMS, nframes differ) | P2 vs strict | P1 vs strict | x realtime P0 / P1 / P2 | note |', '|---|---|---|---|---|---|---|---|']
def fm(v): return '%.1e / %d' % (v[0], v[2]) if v else '-'
for r in rows:
    o = r.get((2, 'official'))
    out.append('| %s | %.2f | %s | %s | %s | %s | %.2f / %.1f / %.2f | %s |' % (r['name'], r['sig'], fm(r[(0, 'strict')]),
               ('%.1e / %.1e / %d' % o) if o else '-', fm(r[(2, 'strict')]), fm(r[(1, 'strict')]), r['rt'][0], r['rt'][1], r['rt'][2], r['note']))
suffix = '_' + '_'.join(ONLY) if ONLY else ''
open(os.path.join(T, 'results_FFT%s.md' % suffix), 'w').write('\n'.join(out) + '\n')
with open(os.path.join(T, 'results_FFT%s.csv' % suffix), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['case', 'peak', 'p0_strict_max', 'p0_strict_ndiff', 'p2_official_max', 'p2_official_rms', 'p2_official_ndiff', 'p2_strict_max', 'p1_strict_max', 'rt0', 'rt1', 'rt2', 'note'])
    for r in rows:
        o = r.get((2, 'official')) or ('', '', '')
        w.writerow([r['name'], r['sig'], r[(0, 'strict')][0], r[(0, 'strict')][2], o[0], o[1], o[2], r[(2, 'strict')][0], r[(1, 'strict')][0], r['rt'][0], r['rt'][1], r['rt'][2], r['note']])
print('\n'.join(out[:8]))
bad = [r['name'] for r in rows if not ident(r, (0, 'strict'))]
print('P0 not bit-identical to strict:', bad)
badof = [(r['name'], r[(2, 'official')][0]) for r in nof_c if not ident(r, (2, 'official'))]
print('P2 not bit-identical to official:', badof)
