#!/usr/bin/env python3
"""Generator port: tests of MIDI pitch bend, of the drawn waveform (@serialize, file loading, re-init) and of "nothing else changed"
(offline, WDL EEL2 runner; no REAPER here).
Unchanged: every existing Generator case (all waveforms, both precision modes) is bit-identical to the previous version
(tests/baseline_generator_v1/), also with bend-at-centre events mixed in.
Bend: bit-identical at centre, range 0 = off, frequency ratio, per-channel isolation, sample-accurate onset, smoothness, new notes /
released voices, CC121, range change, 48 / 96 kHz, many voices, CPU.
Wave: @serialize round trip, old projects without data (default wave, bit-identical to the previous version), bad / future data, re-init
keeps the wave, re-init equivalence, file loading (wav / txt / raw layouts), saved state wins over the file slider.
usage: python3 tests/test_features_generator.py"""
import os, re, subprocess, sys, math, glob
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_gen_feat'); os.makedirs(W, exist_ok=True)
RUN = os.path.join(T, 'eel/jsfx_run')
def prep(src, name):
    d = os.path.join(W, name); subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), src, d], stdout=subprocess.DEVNULL); return d
PREP = prep(os.path.join(R, 'SunVox/SunVox_Generator.jsfx'), 'prep'); PREPB = prep(os.path.join(T, 'baseline_generator_v1/SunVox_Generator_v1.jsfx'), 'prep_v1')
fails = []; npass = 0
def check(name, cond, info=''):
    global npass
    if cond: npass += 1; print('PASS', name)
    else: fails.append(name); print('FAIL', name, info)
cnt = [0]
def run(lines, frames=44100, block=256, sr=44100, prepdir=None, rt=False):
    cnt[0] += 1; sp = os.path.join(W, 't%d.spec' % cnt[0]); out = os.path.join(W, 't%d.f32' % cnt[0])
    open(sp, 'w').write('\n'.join(['srate %d' % sr, 'frames %d' % frames, 'block %d' % block, 'output ' + out] + lines) + '\n')
    r = subprocess.run([RUN, prepdir or PREP, sp], check=True, capture_output=True, text=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    if rt: return x, float(re.search(r'\(([\d.]+)x realtime', r.stderr).group(1))
    return x
def runspec(path, prepdir, out):
    L = [l for l in open(path).read().split('\n') if l and not l.startswith('output')]
    sp = os.path.join(W, 'spec_tmp.spec'); open(sp, 'w').write('\n'.join(L + ['output ' + out]) + '\n')
    subprocess.run([RUN, prepdir, sp], check=True, capture_output=True)
    return np.fromfile(out, dtype=np.float32)
def mono(x): return x[:, 0]
def bend(t, ch, v): return 'midi %d %d %d %d' % (t, 224 + ch, v & 127, v >> 7)
def freq(x, lo, hi, sr=44100):
    seg = x[lo:hi]; z = np.where((seg[:-1] < 0) & (seg[1:] >= 0))[0]; fr = z + (-seg[z]) / (seg[z + 1] - seg[z])
    return (len(z) - 1) / ((fr[-1] - fr[0]) / sr)
def instf(x, sr=44100):
    n = len(x); X = np.fft.fft(x); h = np.zeros(n); h[0] = 1; h[1:(n + 1) // 2] = 2
    if n % 2 == 0: h[n // 2] = 1
    ph = np.unwrap(np.angle(np.fft.ifft(X * h))); return np.diff(ph) * sr / (2 * math.pi)
def cents(a, b): return 1200 * math.log2(a / b)
SINE = ['slider -1 sv_type 5', 'slider -1 sv_prec 0']

# ======================================================================== NOTHING ELSE CHANGED
specs = sorted(p for p in glob.glob(os.path.join(T, 'work/gen_*.js')) if not p.endswith('_fast.js'))
ok = 0; tot = 0; bad = []
for p in specs:
    txt = open(p).read()
    if 'serialize' in txt: continue                       # drawn-wave cases cannot run on the previous version
    for suffix, extra in (('', ''), ('_fast', '')):
        q = p[:-3] + suffix + '.js'
        if not os.path.exists(q): continue
        a = runspec(q, PREP, os.path.join(W, 'a.f32')); b = runspec(q, PREPB, os.path.join(W, 'b.f32'))
        tot += 1
        if np.array_equal(a, b): ok += 1
        else: bad.append(os.path.basename(q))
check('every existing Generator case (all 9 waveforms, stereo/mono, envelopes, polyphony, FM, duty, 48/96 kHz, ...) in BOTH precision modes is bit-identical to the previous version: %d / %d' % (ok, tot), tot >= 60 and ok == tot, str(bad))
MEL = ['midi 0 144 57 127', 'midi 5000 144 64 100', 'midi 9000 144 69 64', 'midi 14000 128 57 0', 'midi 17777 144 76 90',
       'midi 22050 128 64 0', 'midi 26000 128 69 0', 'midi 30001 144 45 127', 'midi 35000 128 76 0', 'midi 40000 128 45 0']
PATCH = ['slider -1 sv_poly 8', 'slider -1 sv_mode 0', 'slider -1 sv_attack 20', 'slider -1 sv_release 60']
CENTRE = [bend(0, 0, 8192), bend(3000, 0, 8192), bend(5555, 1, 8192), bend(20000, 0, 8192), 'midi 25000 176 121 0', bend(31000, 0, 8192)]
for typ in (0, 3, 4, 5, 8):
    for pr in (0, 1):
        sp = PATCH + ['slider -1 sv_type %d' % typ, 'slider -1 sv_prec %d' % pr]
        a = run(sp + MEL); b = run(sp + MEL + CENTRE); v1 = run(sp + MEL + CENTRE, prepdir=PREPB)
        check('bend at centre (8192 / CC121) is bit-identical to no bend events and to the previous version: waveform %d, precision %d' % (typ, pr), np.array_equal(a, b) and np.array_equal(b, v1))
# a bend that returns to centre: a note started afterwards is clean
a = run(SINE + ['midi 0 144 69 100', bend(2000, 0, 16383), 'midi 20000 128 69 0', bend(21000, 0, 8192), 'midi 30000 144 69 100'], frames=44100)
b = run(SINE + ['midi 30000 144 69 100'], frames=44100)
check('after the bend returned to centre and the first note ended, a new note is bit-identical to a clean render', np.array_equal(a[34000:], b[34000:]), str(np.abs(a[34000:] - b[34000:]).max()))

# ======================================================================== PITCH BEND
a = run(SINE + MEL + ['slider -1 sv_bendrange 0', bend(0, 0, 16383), bend(7000, 0, 0)]); b = run(SINE + MEL)
check('Bend range 0 turns the bend off (bit-identical)', np.array_equal(a, b))
base = run(SINE + ['midi 0 144 69 100']); f0 = freq(mono(base), 12000, 42000)
for (rng, v, name, note) in [(2, 12288, '+1 semitone (range 2, +0.5)', 69), (12, 4096, '-6 semitones (range 12, -0.5)', 69), (24, 16383, 'about +24 semitones (range 24, full up)', 45),
                             (2, 0, '-2 semitones (full down)', 69), (7, 8192 + 4096, '+3.5 semitones (range 7)', 69), (2, 16383, 'full up on the default range', 69)]:
    if note != 69: f0n = freq(mono(run(SINE + ['midi 0 144 %d 100' % note])), 12000, 42000)
    else: f0n = f0
    x = run(SINE + ['slider -1 sv_bendrange %d' % rng, bend(0, 0, v), 'midi 0 144 %d 100' % note])
    st = (v - 8192) / 8192 * rng
    c = cents(freq(mono(x), 12000, 42000), f0n)
    check('frequency %s: ratio %.5f expected %.5f (%.2f cents off; SunVox itself rounds the delta, <= 0.4 cent here)' % (name, freq(mono(x), 12000, 42000) / f0n, 2 ** (st / 12), c - 100 * st), abs(c - 100 * st) < 0.8)
# the bent delta is exact: floor(freq * 2^(bend/12) * 65536 / sr)
run(SINE + ['slider -1 sv_bendrange 12', bend(0, 0, 12288), 'midi 0 144 60 100', 'eval 20000 dd = V_DELTA; ff = V_FREQ', 'dumpmem 20000 dd 1 %s' % os.path.join(W, 'dl.f32'), 'dumpmem 20000 ff 1 %s' % os.path.join(W, 'fq.f32')], frames=24000)
dl = np.fromfile(os.path.join(W, 'dl.f32'), dtype='<f4'); fq = np.fromfile(os.path.join(W, 'fq.f32'), dtype='<f4')
check('bent delta = floor(freq * 2^(6/12) * 65536 / 44100) (%d vs %d)' % (dl[0], math.floor(float(fq[0]) * 2 ** 0.5 * 65536 / 44100)), dl[0] == math.floor(float(fq[0]) * 2 ** 0.5 * 65536 / 44100) and fq[0] > 0)
# per-channel isolation
PATCH2 = ['slider -1 sv_type 5', 'slider -1 sv_prec 0', 'slider -1 sv_poly 8', 'slider -1 sv_mode 0']
n0 = ['midi 0 144 60 100', 'midi 20000 128 60 0']; n1 = ['midi 3000 145 67 100', 'midi 25000 129 67 0']
only0 = run(PATCH2 + n0); only0_b = run(PATCH2 + n0 + [bend(1000, 1, 16383), bend(9000, 1, 3000), bend(15000, 1, 8192)])
check('a bend on another channel does not touch the voice of channel 0 (bit-identical)', np.array_equal(only0, only0_b))
mix = run(PATCH2 + n0 + n1 + [bend(1000, 1, 16383)]); only1b = run(PATCH2 + n1 + [bend(1000, 1, 16383)]); only1 = run(PATCH2 + n1)
check('mix with ch1 bent = (ch0 alone) + (ch1 alone, bent), up to float summation', np.abs(mix - (only0 + only1b)).max() < 2e-6, str(np.abs(mix - (only0 + only1b)).max()))
check('(control) the bend really changes the ch1 voice', np.abs(only1b - only1).max() > 0.01)
# sample-accurate onset
ev = 12345
a = run(SINE + ['midi 0 144 69 100']); b = run(SINE + ['midi 0 144 69 100', bend(ev, 0, 16383)])
d = np.where(np.any(a != b, axis=1))[0]
check('bend at frame %d (not block aligned) changes nothing up to it, first change at %d' % (ev, d[0]), len(d) and d[0] == ev + 1, str(d[:3]))
# smoothness
sw = [bend(i * 32, 0, 8192 + int(8191 * (i * 32 - 18000) / 12000)) for i in range(18000 // 32, 30000 // 32)]
x = mono(run(SINE + ['slider -1 sv_bendrange 4', 'midi 0 144 57 100'] + sw))
seg = x[14000:34000]; pk = np.abs(seg).max(); fmax = freq(x, 32000, 34000)
d2 = np.abs(seg[2:] - 2 * seg[1:-1] + seg[:-2]).max()
check('sweep +4 semitones: no discontinuity (max 2nd difference %.2e <= %.2e)' % (d2, pk * (2 * math.pi * fmax / 44100) ** 2 * 1.02), d2 <= pk * (2 * math.pi * fmax / 44100) ** 2 * 1.02 + 1e-9)
f = instf(x)[14000:34000]; ideal_st = np.clip((np.arange(14000, 34000) - 18000) / 12000, 0, 1) * 4
f_c = freq(x, 14000, 17000)
resid = [cents(f[k], f_c * 2 ** (ideal_st[k] / 12)) for k in range(2000, 18000)]
smooth = np.convolve(np.array(resid), np.ones(256) / 256, mode='same')[300:-300]
jit = np.array(resid)[300:-300] - smooth
check('sweep: instantaneous frequency follows the ideal ramp (rms deviation %.2f cents, ripple rms %.2f cents)' % (np.sqrt(np.mean(np.array(resid[300:-300]) ** 2)), np.sqrt(np.mean(jit ** 2))), np.sqrt(np.mean(jit ** 2)) < 0.6)
x = mono(run(SINE + ['midi 0 144 57 100', bend(20000, 0, 16383)]))
seg = x[14000:34000]; pk = np.abs(seg).max(); fmax = freq(x, 30000, 34000)
d2 = np.abs(seg[2:] - 2 * seg[1:-1] + seg[:-2]).max()
check('instant +2 semitone jump: no click (2nd difference %.2e)' % d2, d2 <= pk * (2 * math.pi * fmax / 44100) ** 2 * 1.02 + 1e-9)
f = instf(x); f0_ = np.median(f[16000:19000]); f1_ = np.median(f[30000:34000])
tr = f[20000:21500]; mono_ok = np.all(np.diff(np.convolve(tr, np.ones(32) / 32, mode='valid')) > -0.02)
k99 = int(np.argmax(np.abs(np.array([cents(max(v, 1e-3), f1_) for v in np.convolve(f[20000:22000], np.ones(16) / 16, mode='same')])) < 1.0))
check('step: glides monotonically to the new pitch (+%.2f cents of 200), settled within 1 cent after %.1f ms' % (cents(f1_, f0_), k99 / 44.1), mono_ok and abs(cents(f1_, f0_) - 200) < 0.8 and 5 < k99 / 44.1 < 40)
# new notes and released voices
REL = ['slider -1 sv_release 512']
x = mono(run(SINE + REL + [bend(0, 0, 12288), 'midi 2000 144 69 100']))
check('a note started while bent plays bent (+1 semitone)', abs(cents(freq(x, 12000, 30000), f0) - 100) < 0.8)
x = mono(run(SINE + REL + ['midi 0 144 69 100', 'midi 15000 128 69 0', bend(20000, 0, 12288)]))
check('the release tail follows the bend (%.1f cents before, %.1f after)' % (cents(freq(x, 15500, 19500), f0), cents(freq(x, 26000, 40000), f0)),
      abs(cents(freq(x, 15500, 19500), f0)) < 0.8 and abs(cents(freq(x, 26000, 40000), f0) - 100) < 0.8)
x = mono(run(SINE + ['midi 0 144 69 100', bend(1000, 0, 16383), 'midi 20000 176 121 0']))
check('CC121 glides back to centre (%.1f cents at the end)' % cents(freq(x, 36000, 43000), f0), abs(cents(freq(x, 36000, 43000), f0)) < 0.8 and cents(freq(x, 12000, 19000), f0) > 190)
x = mono(run(SINE + ['midi 0 144 69 100', bend(1000, 0, 12288), 'slider 20480 sv_bendrange 8']))
check('range change while bent (2 -> 8, bend +0.5): +1 -> +4 semitones', abs(cents(freq(x, 10000, 19000), f0) - 100) < 0.8 and abs(cents(freq(x, 30000, 43000), f0) - 400) < 0.8)
for (sr, nm) in [(48000, '48 kHz'), (96000, '96 kHz')]:
    r0 = mono(run(SINE + ['midi 0 144 57 100'], frames=sr, sr=sr)); r1 = mono(run(SINE + [bend(0, 0, 12288), 'midi 0 144 57 100'], frames=sr, sr=sr))
    c = cents(freq(r1, int(0.3 * sr), int(0.9 * sr), sr), freq(r0, int(0.3 * sr), int(0.9 * sr), sr))
    check('bend +1 semitone at %s: %.2f cents' % (nm, c), abs(c - 100) < 0.8)
for typ in (0, 1, 2, 3, 4, 8):
    x = run(['slider -1 sv_type %d' % typ, 'slider -1 sv_poly 4', 'slider -1 sv_release 100', 'midi 0 144 60 100', bend(5000, 0, 16383), bend(15000, 0, 0), 'midi 20000 128 60 0'])
    check('waveform %d: bend keeps the output finite and bounded (peak %.2f)' % (typ, np.abs(x).max()), np.isfinite(x).all() and np.abs(x).max() < 3)
dense = []
for i in range(40): dense += ['midi %d 144 %d %d' % (i * 700, 40 + (i * 7) % 50, 30 + (i * 13) % 97), 'midi %d 128 %d 0' % (i * 700 + 9000, 40 + (i * 7) % 50)]
sw = [bend(i * 40, i % 3, 8192 + int(8000 * math.sin(i * 0.05))) for i in range(1100)]
DENSE = ['slider -1 sv_type 5', 'slider -1 sv_poly 16', 'slider -1 sv_mode 0', 'slider -1 sv_release 80']
x = run(DENSE + ['slider -1 sv_bendrange 12'] + dense + sw)
check('16 voices, 3 channels bending continuously: finite, bounded output (peak %.2f)' % np.abs(x).max(), np.isfinite(x).all() and np.abs(x).max() < 8)
best = {}
for nm, pd in (('new', None), ('v1', PREPB)):
    best[nm] = max(run(DENSE + dense, prepdir=pd, rt=True)[1] for _ in range(3))
_, rtb = run(DENSE + ['slider -1 sv_bendrange 12'] + dense + sw, rt=True)
check('CPU without bend unchanged: %.2fx realtime (previous version %.2fx); with 3 channels bending continuously %.2fx' % (best['new'], best['v1'], rtb), best['new'] > 0.93 * best['v1'])

# ======================================================================== DRAWN WAVE: @serialize
def f32(path, vals): np.array(vals, dtype='<f4').tofile(path)
PAT = 'k = 0; loop(32, DRAWN[k] = floor(sin(k * 0.7) * 100 + 0.5); k += 1; );'
PATV = [int(math.floor(math.sin(k * 0.7) * 100 + 0.5)) for k in range(32)]
DRW = ['slider -1 sv_type 4', 'slider -1 sv_prec 0']
dump = lambda t, name: 'dumpmem %d DRAWN 32 %s' % (t, os.path.join(W, name))
rdump = lambda name: np.fromfile(os.path.join(W, name), dtype='<f4')
ser = os.path.join(W, 'state1.bin')
run(DRW + ['eval 0 ' + PAT, 'serialize 256 write ' + ser], frames=1024)
sv = np.fromfile(ser, dtype='<f4')
check('@serialize writes version 1, the file slider value and 32 values (34 floats, %d bytes)' % (len(sv) * 4), len(sv) == 34 and sv[0] == 1 and list(sv[2:]) == PATV)
direct = run(DRW + ['eval 0 ' + PAT, 'midi 0 144 60 100'])
loaded = run(DRW + ['serialize 0 read ' + ser, 'midi 0 144 60 100'])
check('project load: a fresh instance that reads the saved state plays the saved wave (bit-identical to setting it directly)', np.array_equal(direct, loaded) and np.abs(direct).max() > 0.05)
run(DRW + ['serialize 0 read ' + ser, dump(256, 'rt.f32')], frames=1024)
check('round trip is exact', list(rdump('rt.f32')) == PATV)
old = run(DRW + ['serialize 0 read -', 'midi 0 144 60 100']); v1 = run(DRW + ['midi 0 144 60 100'], prepdir=PREPB); fresh = run(DRW + ['midi 0 144 60 100'])
check('old project (no extended state) loads: default drawn wave, output bit-identical to the previous version', np.array_equal(old, v1) and np.array_equal(fresh, v1) and np.abs(old).max() > 0.05)
run(DRW + ['dumpmem 0 DRAWN_DEF 32 %s' % os.path.join(W, 'def.f32'), dump(0, 'def2.f32')], frames=256)
check("a fresh instance holds SunVox's default drawn wave", list(rdump('def2.f32')) == list(rdump('def.f32')) and rdump('def.f32')[1] == -100 and rdump('def.f32')[10] == 111)
for nm, blob in [('future version 7', [7, 0] + [50.0] * 32), ('truncated', [1, 0] + [50.0] * 10), ('only a version', [1]), ('empty', [])]:
    p = os.path.join(W, 'bad.bin'); f32(p, blob)
    run(DRW + ['serialize 0 read ' + p, dump(256, 'bad.f32')], frames=1024)
    check('bad state "%s" is ignored (default wave stays)' % nm, list(rdump('bad.f32')) == list(rdump('def.f32')))
blob = [1, 0] + [float('nan'), 500.0, -900.0, 0.4, -0.6, 1e30, -1e30, 127.0] * 4; p = os.path.join(W, 'bad.bin'); f32(p, blob)
run(DRW + ['serialize 0 read ' + p, dump(256, 'bad.f32')], frames=1024); w = rdump('bad.f32')
check('out-of-range / NaN values are clamped to -128..127 and rounded: %s' % list(w[:8]), np.isfinite(w).all() and list(w[:8]) == [0, 127, -128, 0, -1, 127, -128, 127])
run(DRW + ['eval 0 ' + PAT, 'reinit 4096', dump(8192, 'ri.f32')], frames=16384)
check('@init re-run (transport start / sample-rate change) keeps the drawn wave', list(rdump('ri.f32')) == PATV)
SPEC = ['slider -1 sv_poly 6', 'slider -1 sv_mode 0', 'slider -1 sv_attack 10', 'slider -1 sv_release 40', 'slider -1 sv_fm 0']
first = ['midi 0 144 60 100', 'midi 4000 144 67 90', 'midi 9000 128 60 0']
second = lambda t0: ['midi %d 144 57 110' % t0, 'midi %d 144 64 80' % (t0 + 700), 'midi %d 128 57 0' % (t0 + 6000), 'midi %d 144 72 100' % (t0 + 9000), 'midi %d 128 64 0' % (t0 + 14000)]
a = run(SPEC + DRW + first + ['reinit 22016'] + second(22016), frames=44100)
b = run(SPEC + DRW + second(0), frames=44100 - 22016)
check('re-running @init mid-session = a fresh instance (no stale voices / variables): bit-identical', np.array_equal(a[22016:], b), str(np.abs(a[22016:] - b).max()))
# ======================================================================== DRAWN WAVE: file loading
def expect(s, nch):
    s = np.asarray(s, dtype=np.float64); nfr = len(s) // nch; o = np.zeros(256)
    for a_ in range(256):
        pos = a_ * nfr / 256; i0 = int(pos); fr = pos - i0; i1 = 0 if i0 + 1 >= nfr else i0 + 1
        o[a_] = s[i0 * nch] * (1 - fr) + s[i1 * nch] * fr
    pk = np.abs(o).max(); sc = 1 / pk if pk > 1 else 1
    m = o.reshape(32, 8).mean(axis=1)
    return np.clip(np.floor(np.clip(m * sc, -1, 1) * 127 + 0.5), -127, 127)
rng = np.random.default_rng(5)
files = {'mono wav 1000 frames (3 cycles)': ('wav', 1, np.sin(np.linspace(0, 6.28318 * 3, 1000, endpoint=False)) * 0.8),
         'stereo wav 300 frames (first channel)': ('wav', 2, rng.uniform(-1, 1, 600)),
         'short 8-point txt (upsampled)': ('txt', 0, [0, 1, 0, -1, 0.5, -0.5, 0.25, -0.25]),
         'raw with peaks > 1 (scaled to peak 1)': ('raw', 0, rng.uniform(-3, 3, 777)),
         '256 points = averaged 8 : 1': ('wav', 1, np.floor(np.sin(np.arange(256) * 0.3) * 20000) / 32768),
         'one sine cycle 512 frames': ('wav', 1, np.sin(np.linspace(0, 2 * math.pi, 512, endpoint=False)))}
for nm, (kind, nch, data) in files.items():
    p = os.path.join(W, 'data.f32'); f32(p, data)
    run(DRW + ['datafile %s %s %d' % (p, kind, max(nch, 1)), 'slider 256 slider16 3', dump(512, 'fl.f32')], frames=2048)
    w = rdump('fl.f32'); e = expect(data, max(nch, 1))
    check('file slider -> drawn wave: %s (max error %g)' % (nm, np.abs(w - e).max()), np.abs(w - e).max() == 0)
p = os.path.join(W, 'data.f32'); f32(p, [0.5])
run(DRW + ['eval 0 ' + PAT, 'datafile %s wav 1' % p, 'slider 256 slider16 3', dump(512, 'fl.f32')], frames=2048)
check('a file with fewer than 2 samples is ignored', list(rdump('fl.f32')) == PATV)
run(DRW + ['eval 0 ' + PAT, 'slider 256 slider16 3', dump(512, 'fl.f32')], frames=2048)
check('a file that cannot be opened leaves the wave alone', list(rdump('fl.f32')) == PATV)
f32(p, np.sin(np.linspace(0, 6.28, 500)))
ser2 = os.path.join(W, 'state2.bin')
run(DRW + ['slider -1 slider16 3', 'eval 0 ' + PAT, 'serialize 256 write ' + ser2], frames=1024)
for order in ('slider-first', 'serialize-first'):
    ops = ['datafile %s wav 1' % p, 'slider 0 slider16 3', 'serialize 256 read ' + ser2] if order == 'slider-first' else ['datafile %s wav 1' % p, 'serialize 0 read ' + ser2, 'slider 256 slider16 3']
    run(DRW + ['slider -1 slider16 3'] + ops + [dump(1024, 'pr.f32')], frames=4096)
    check('project / preset load (%s): the saved wave wins, the file is not re-read' % order, list(rdump('pr.f32')) == PATV)
run(DRW + ['datafile %s wav 1' % p, 'slider 256 slider16 3', 'serialize 512 write ' + ser2, dump(768, 'pr.f32')], frames=4096)
check('after the user picks a file it is loaded and the file slider value (3) is saved with the wave', np.fromfile(ser2, dtype='<f4')[1] == 3 and list(rdump('pr.f32')) == list(expect(np.sin(np.linspace(0, 6.28, 500)), 1)))
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
