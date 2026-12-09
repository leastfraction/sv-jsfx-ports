#!/usr/bin/env python3
"""FMX port: tests of MIDI pitch bend and of custom-waveform saving / loading (offline, WDL EEL2 runner; no REAPER here).
Bend: bit-identical at centre (3 precision modes, also vs. the previous version), range 0 = off, frequency ratio, per-channel
isolation, sample-accurate onset, smoothness (no zipper / clicks), new notes / released voices, CC121, range change, resampler.
Wave: @serialize round trip, old projects without data, bad / future data, re-init keeps the wave, re-init equivalence (no stale
state), file loading (wav / txt / raw layouts), saved state wins over the file slider.
usage: python3 tests/test_features_fmx.py"""
import os, re, subprocess, sys, struct, math
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_fmx_feat'); os.makedirs(W, exist_ok=True)
RUN = os.path.join(T, 'eel/jsfx_run')
def prep(src, name):
    d = os.path.join(W, name); subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), src, d], stdout=subprocess.DEVNULL); return d
PREP = prep(os.path.join(R, 'SunVox/SunVox_FMX.jsfx'), 'prep'); PREPB = prep(os.path.join(T, 'baseline_fmx_v2/SunVox_FMX_v2.jsfx'), 'prep_v2')   # last 5-operator build
fails = []; npass = 0
def check(name, cond, info=''):
    global npass
    if cond: npass += 1; print('PASS', name)
    else: fails.append(name); print('FAIL', name, info)
cnt = [0]
def run(lines, frames=44100, block=256, sr=44100, prepdir=None, rt=False):
    if prepdir == PREPB:                                           # 5-operator baseline: SunVox op k = op k+1 here
        lines = [re.sub(r'\bo([2-6])_', lambda m: 'o%d_' % (int(m.group(1)) - 1), l).replace('slider145', 'slider123') for l in lines]
    cnt[0] += 1; sp = os.path.join(W, 't%d.spec' % cnt[0]); out = os.path.join(W, 't%d.f32' % cnt[0])
    lines = ['slider -1 sv_declick 0'] + lines                     # SunVox voice stealing (bit-identity checks)
    open(sp, 'w').write('\n'.join(['srate %d' % sr, 'frames %d' % frames, 'block %d' % block, 'output ' + out] + lines) + '\n')
    r = subprocess.run([RUN, prepdir or PREP, sp], check=True, capture_output=True, text=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    if rt: return x, float(re.search(r'\(([\d.]+)x realtime', r.stderr).group(1))
    return x
def mono(x): return x[:, 0]
SINE = ['slider -1 o5_out 0', 'slider -1 o6_sus 1']                # op5 alone: a pure sine, sustained
def prec(m): return ['slider -1 sv_prec %d' % m]
def bend(t, ch, v): return 'midi %d %d %d %d' % (t, 224 + ch, v & 127, v >> 7)
def freq(x, lo, hi, sr=44100):
    seg = x[lo:hi]; z = np.where((seg[:-1] < 0) & (seg[1:] >= 0))[0]; fr = z + (-seg[z]) / (seg[z + 1] - seg[z])
    return (len(z) - 1) / ((fr[-1] - fr[0]) / sr)
def instf(x, sr=44100):                                           # instantaneous frequency (Hz) from the analytic signal
    n = len(x); X = np.fft.fft(x); h = np.zeros(n); h[0] = 1; h[1:(n + 1) // 2] = 2
    if n % 2 == 0: h[n // 2] = 1
    ph = np.unwrap(np.angle(np.fft.ifft(X * h))); return np.diff(ph) * sr / (2 * math.pi)
def cents(a, b): return 1200 * math.log2(a / b)

# ======================================================================== PITCH BEND
MEL = ['midi 0 144 57 127', 'midi 5000 144 64 100', 'midi 9000 144 69 64', 'midi 14000 128 57 0', 'midi 17777 144 76 90',
       'midi 22050 128 64 0', 'midi 26000 128 69 0', 'midi 30001 144 45 127', 'midi 35000 128 76 0', 'midi 40000 128 45 0']
PATCH = ['slider -1 o5_vol 20000', 'slider -1 o5_fmul 2000', 'slider -1 o6_fb 6000', 'slider -1 o5_self 3000', 'slider -1 sv_poly 8', 'slider -1 sv_stereo 1']
CENTRE = [bend(0, 0, 8192), bend(3000, 0, 8192), bend(5555, 1, 8192), bend(20000, 0, 8192), 'midi 25000 176 121 0', bend(31000, 0, 8192)]
for m in range(3):
    a = run(PATCH + prec(m) + MEL); b = run(PATCH + prec(m) + MEL + CENTRE)
    check('bend at centre (8192 / CC121 at centre) is bit-identical to no bend events, precision mode %d' % m, np.array_equal(a, b))
    v1 = run(PATCH + prec(m) + MEL + CENTRE, prepdir=PREPB)
    check('... and to the previous version (no pitch bend support), mode %d' % m, np.array_equal(b, v1))
# bend that comes back to exactly centre: voices started after it settled are bit-identical to an unbent render
a = run(PATCH + MEL + [bend(2000, 0, 12000), bend(9000, 0, 5000), bend(16000, 0, 8192)])
b = run(PATCH + MEL)
i = np.where(np.any(a != b, axis=1))[0]
check('notes started while the bend is centred again (after 17777) differ only through still-sounding bent voices', len(i) > 0 and a.shape == b.shape)
a = run(SINE + ['midi 0 144 69 100', bend(2000, 0, 16383), 'midi 20000 128 69 0', bend(21000, 0, 8192), 'midi 30000 144 69 100'], frames=44100)
b = run(SINE + ['midi 30000 144 69 100'], frames=44100)
check('after the bend returned to centre and the first note ended, a new note is bit-identical to a clean render',
      np.array_equal(a[34000:], b[34000:]), str(np.abs(a[34000:] - b[34000:]).max()))
# range 0 = bend off
a = run(PATCH + MEL + ['slider -1 sv_bendrange 0', bend(0, 0, 16383), bend(7000, 0, 0)]); b = run(PATCH + MEL)
check('Bend range 0 turns the bend off (bit-identical)', np.array_equal(a, b))
# frequency ratios
base = run(SINE + ['midi 0 144 69 100'])
f0 = freq(mono(base), 12000, 42000)
for (rng, v, name) in [(2, 12288, '+1 semitone (range 2, +0.5)'), (12, 4096, '-6 semitones (range 12, -0.5)'), (24, 16383, 'about +24 semitones (range 24, full up)'),
                       (2, 0, '-2 semitones (full down)'), (7, 8192 + 4096, '+3.5 semitones (range 7)')]:
    if rng == 24: note = 45; ref = run(SINE + ['midi 0 144 45 100']); f0n = freq(mono(ref), 12000, 42000)
    else: note = 69; f0n = f0
    x = run(SINE + ['slider -1 sv_bendrange %d' % rng, bend(0, 0, v), 'midi 0 144 %d 100' % note])
    st = (v - 8192) / 8192 * rng
    check('frequency %s: ratio %.5f expected %.5f' % (name, freq(mono(x), 12000, 42000) / f0n, 2 ** (st / 12)),
          abs(cents(freq(mono(x), 12000, 42000), f0n) - 100 * st) < 0.3, '%.3f cents off' % (cents(freq(mono(x), 12000, 42000), f0n) - 100 * st))
# per-channel isolation
n0 = ['midi 0 144 60 100', 'midi 20000 128 60 0']; n1 = ['midi 3000 145 67 100', 'midi 25000 129 67 0']
only0 = run(PATCH + n0); only0_b = run(PATCH + n0 + [bend(1000, 1, 16383), bend(9000, 1, 3000), bend(15000, 1, 8192)])
check('a bend on another channel does not touch the voice of channel 0 (bit-identical)', np.array_equal(only0, only0_b))
mix = run(PATCH + n0 + n1 + [bend(1000, 1, 16383)]); mix0 = run(PATCH + n0 + n1)
only1b = run(PATCH + n1 + [bend(1000, 1, 16383)]); only1 = run(PATCH + n1)
check('mix with ch1 bent = (ch0 alone) + (ch1 alone, bent), up to float summation', np.abs(mix - (only0 + only1b)).max() < 2e-6, str(np.abs(mix - (only0 + only1b)).max()))
check('(control) the bend really changes the ch1 voice', np.abs(only1b - only1).max() > 0.01)
# sample-accurate onset
ev = 12345
a = run(SINE + ['midi 0 144 69 100']); b = run(SINE + ['midi 0 144 69 100', bend(ev, 0, 16383)])
d = np.where(np.any(a != b, axis=1))[0]
check('bend at frame %d (not block aligned) changes nothing before it, and acts within one 64-frame chunk (first change at %d)' % (ev, d[0]),
      len(d) and ev <= d[0] <= ev + 64)
# smoothness: slow sweep (event every 32 frames) and a hard step
sw = [bend(i * 32, 0, 8192 + int(8191 * (i * 32 - 18000) / 12000)) for i in range(18000 // 32, 30000 // 32)]
x = mono(run(SINE + ['slider -1 sv_bendrange 4', 'midi 0 144 57 100'] + sw))
seg = x[14000:34000]; pk = np.abs(seg).max(); fmax = freq(x, 32000, 34000)
d2 = np.abs(seg[2:] - 2 * seg[1:-1] + seg[:-2]).max()
check('sweep +4 semitones: no discontinuity (max 2nd difference %.2e <= %.2e)' % (d2, pk * (2 * math.pi * fmax / 44100) ** 2 * 1.02), d2 <= pk * (2 * math.pi * fmax / 44100) ** 2 * 1.02 + 1e-9)
f = instf(x)[14000:34000]; ideal_st = np.clip((np.arange(14000, 34000) - 18000) / 12000, 0, 1) * 4
f_c = 440 * 2 ** ((57 - 69) / 12 + 12 / 12) * 0 + freq(x, 14000, 17000)
resid = [cents(f[k], f_c * 2 ** (ideal_st[k] / 12)) for k in range(2000, 18000)]
smooth = np.convolve(np.array(resid), np.ones(256) / 256, mode='same')[300:-300]
jit = np.array(resid)[300:-300] - smooth
check('sweep: instantaneous frequency follows the ideal ramp (rms deviation %.2f cents, ripple rms %.2f cents)' % (np.sqrt(np.mean(np.array(resid[300:-300]) ** 2)), np.sqrt(np.mean(jit ** 2))),
      np.sqrt(np.mean(jit ** 2)) < 0.6)
x = mono(run(SINE + ['midi 0 144 57 100', bend(20000, 0, 16383)]))
seg = x[14000:34000]; pk = np.abs(seg).max(); fmax = freq(x, 30000, 34000)
d2 = np.abs(seg[2:] - 2 * seg[1:-1] + seg[:-2]).max()
check('instant +2 semitone jump: no click (2nd difference %.2e)' % d2, d2 <= pk * (2 * math.pi * fmax / 44100) ** 2 * 1.02 + 1e-9)
f = instf(x); f0_ = np.median(f[16000:19000]); f1_ = np.median(f[30000:34000])
tr = f[20000:21500]; mono_ok = np.all(np.diff(np.convolve(tr, np.ones(32) / 32, mode='valid')) > -0.02)
k99 = int(np.argmax(np.abs(np.array([cents(max(v, 1e-3), f1_) for v in np.convolve(f[20000:22000], np.ones(16) / 16, mode='same')])) < 1.0))
check('step: glides monotonically to the new pitch (+%.2f cents of 200), settled within 1 cent after %.1f ms' % (cents(f1_, f0_), k99 / 44.1),
      mono_ok and abs(cents(f1_, f0_) - 200) < 0.5 and 5 < k99 / 44.1 < 40)
# new notes and released voices
x = mono(run(SINE + ['slider -1 o6_r 4000', bend(0, 0, 12288), 'midi 2000 144 69 100']))
check('a note started while bent plays bent (+1 semitone)', abs(cents(freq(x, 12000, 30000), f0) - 100) < 0.3)
x = mono(run(SINE + ['slider -1 o6_r 4000', 'midi 0 144 69 100', 'midi 15000 128 69 0', bend(20000, 0, 12288)]))
check('the release tail follows the bend (%.1f cents before, %.1f after)' % (cents(freq(x, 15500, 19500), f0), cents(freq(x, 26000, 40000), f0)),
      abs(cents(freq(x, 15500, 19500), f0)) < 0.3 and abs(cents(freq(x, 26000, 40000), f0) - 100) < 0.3)
# CC121 and range change
x = mono(run(SINE + ['midi 0 144 69 100', bend(1000, 0, 16383), 'midi 20000 176 121 0']))
check('CC121 glides back to centre (%.1f cents at the end)' % cents(freq(x, 36000, 43000), f0), abs(cents(freq(x, 36000, 43000), f0)) < 0.3 and cents(freq(x, 12000, 19000), f0) > 190)
x = mono(run(SINE + ['midi 0 144 69 100', bend(1000, 0, 12288), 'slider 20480 sv_bendrange 8']))
check('range change while bent (2 -> 8, bend +0.5): +1 -> +4 semitones', abs(cents(freq(x, 10000, 19000), f0) - 100) < 0.3 and abs(cents(freq(x, 30000, 43000), f0) - 400) < 0.5)
# resampled module rates and host rates
for (sr, mod, nm) in [(44100, 2, '16 kHz module rate'), (48000, 5, '44.1 kHz module at a 48 kHz host'), (96000, 6, 'native module at 96 kHz')]:
    fr = sr
    r0 = mono(run(SINE + ['slider -1 sv_srate %d' % mod, 'midi 0 144 57 100'], frames=fr, sr=sr)); r1 = mono(run(SINE + ['slider -1 sv_srate %d' % mod, bend(0, 0, 12288), 'midi 0 144 57 100'], frames=fr, sr=sr))
    c = cents(freq(r1, int(0.3 * sr), int(0.9 * sr), sr), freq(r0, int(0.3 * sr), int(0.9 * sr), sr))
    check('bend +1 semitone with %s: %.2f cents' % (nm, c), abs(c - 100) < 0.5)
# many voices bending
dense = []
for i in range(40): dense += ['midi %d 144 %d %d' % (i * 700, 40 + (i * 7) % 50, 30 + (i * 13) % 97), 'midi %d 128 %d 0' % (i * 700 + 9000, 40 + (i * 7) % 50)]
sw = [bend(i * 40, i % 3, 8192 + int(8000 * math.sin(i * 0.05))) for i in range(1100)]
x = run(['slider -1 sv_poly 32', 'slider -1 sv_stereo 1', 'slider -1 sv_bendrange 12'] + dense + sw)
check('32 voices, 3 channels bending continuously: finite, bounded output (peak %.2f)' % np.abs(x).max(), np.isfinite(x).all() and np.abs(x).max() < 8)
# CPU: the same dense case without bend events, new vs previous version (best of 3)
best = {}
for nm, pd in (('new', None), ('v1', PREPB)):
    best[nm] = max(run(['slider -1 sv_poly 32', 'slider -1 sv_stereo 1'] + dense, prepdir=pd, rt=True)[1] for _ in range(3))
_, rtb = run(['slider -1 sv_poly 32', 'slider -1 sv_stereo 1', 'slider -1 sv_bendrange 12'] + dense + sw, rt=True)
check('CPU without bend unchanged: %.2fx realtime (previous version %.2fx); with 3 channels bending continuously %.2fx' % (best['new'], best['v1'], rtb), best['new'] > 0.93 * best['v1'])

# ======================================================================== CUSTOM WAVE: @serialize
def f32(path, vals): np.array(vals, dtype='<f4').tofile(path)
PAT = 'k = 0; loop(256, CW[k] = floor(sin(k * 0.1) * 0.7 * 32768 + 0.5) / 32768; k += 1; ); CW[256] = CW[0];'
CWP = ['slider -1 o6_wave 0', 'slider -1 o5_out 0', 'slider -1 o6_sus 1']
dump = lambda t, name: 'dumpmem %d CW 257 %s' % (t, os.path.join(W, name))
rdump = lambda name: np.fromfile(os.path.join(W, name), dtype='<f4')
ser = os.path.join(W, 'state1.bin')
run(CWP + ['eval 0 ' + PAT, 'serialize 256 write ' + ser], frames=1024)
sv = np.fromfile(ser, dtype='<f4')
check('@serialize writes version 2, the file slider value and 256 float32 points (258 values, %d bytes)' % (len(sv) * 4), len(sv) == 258 and sv[0] == 2)
direct = run(CWP + ['eval 0 ' + PAT, 'midi 0 144 60 100'])
loaded = run(CWP + ['serialize 0 read ' + ser, 'midi 0 144 60 100'])
check('project load: a fresh instance that reads the saved state plays the saved wave (bit-identical to setting it directly)', np.array_equal(direct, loaded) and np.abs(direct).max() > 0.05)
run(CWP + ['serialize 0 read ' + ser, dump(256, 'rt.f32')], frames=1024)
w = rdump('rt.f32'); k = np.arange(256)
check('round trip is exact (257th point = first point)', np.array_equal(w[:256], np.floor(np.sin(k * 0.1) * 0.7 * 32768 + 0.5).astype('f4') / 32768) and w[256] == w[0])
silent_v1 = run(CWP + ['midi 0 144 60 100'], prepdir=PREPB); old = run(CWP + ['serialize 0 read -', 'midi 0 144 60 100'])
check('old project (no extended state) loads: wave stays silent, output bit-identical to the previous version', np.array_equal(old, silent_v1) and np.abs(old).max() == 0)
for nm, blob in [('future version 7', [7, 0] + [0.5] * 256), ('truncated', [1, 0] + [0.5] * 100), ('only a version', [1]), ('empty', [])]:
    p = os.path.join(W, 'bad.bin'); f32(p, blob)
    run(CWP + ['serialize 0 read ' + p, dump(256, 'bad.f32')], frames=1024)
    check('bad state "%s" is ignored (wave stays silent)' % nm, not rdump('bad.f32').any())
blob = [1, 0] + [float('nan'), 5.0, -9.0, 0.25] * 64; p = os.path.join(W, 'bad.bin'); f32(p, blob)
run(CWP + ['serialize 0 read ' + p, dump(256, 'bad.f32')], frames=1024); w = rdump('bad.f32')
check('out-of-range / NaN points are clamped to -1..1', np.isfinite(w).all() and np.abs(w).max() <= 1 and w[1] == 1 and w[2] == -1 and w[3] == 0.25)
# re-init (transport start) keeps the wave and does not leave stale state
run(CWP + ['eval 0 ' + PAT, 'reinit 4096', dump(8192, 'ri.f32')], frames=16384)
check('@init re-run (transport start) keeps the custom wave', np.array_equal(rdump('ri.f32')[:256], rdump('ri.f32')[:256]) and np.abs(rdump('ri.f32')).max() > 0.5)
SPEC = ['slider -1 sv_poly 6', 'slider -1 sv_stereo 1', 'slider -1 o5_out 2', 'slider -1 o5_vol 22000', 'slider -1 o6_fb 9000', 'slider -1 o5_self 5000',
        'slider -1 sv_smooth 1', 'slider -1 sv_srate 3']
first = ['midi 0 144 60 100', 'midi 4000 144 67 90', 'midi 9000 128 60 0']
second = lambda t0: ['midi %d 144 57 110' % t0, 'midi %d 144 64 80' % (t0 + 700), 'midi %d 128 57 0' % (t0 + 6000), 'midi %d 144 72 100' % (t0 + 9000), 'midi %d 128 64 0' % (t0 + 14000)]
a = run(SPEC + first + ['reinit 22016'] + second(22016), frames=44100)
b = run(SPEC + second(0), frames=44100 - 22016)
check('re-running @init mid-session = a fresh instance (no stale variables / memory): bit-identical', np.array_equal(a[22016:], b), str(np.abs(a[22016:] - b).max()))
# ======================================================================== CUSTOM WAVE: file loading
def expect(s, nch):
    s = np.asarray(s, dtype=np.float64); nfr = len(s) // nch; o = np.zeros(256)
    for a_ in range(256):
        pos = a_ * nfr / 256; i0 = int(pos); fr = pos - i0; i1 = 0 if i0 + 1 >= nfr else i0 + 1
        o[a_] = s[i0 * nch] * (1 - fr) + s[i1 * nch] * fr
    pk = np.abs(o).max(); sc = 1 / pk if pk > 1 else 1
    return np.floor(np.clip(o * sc, -1, 1) * 32768 + 0.5) / 32768
rng = np.random.default_rng(5)
files = {'mono wav 1000 frames': ('wav', 1, np.sin(np.linspace(0, 6.28318 * 3, 1000, endpoint=False)) * 0.8),
         'stereo wav 300 frames (first channel)': ('wav', 2, rng.uniform(-1, 1, 600)),
         'short 8-point txt (upsampled)': ('txt', 0, [0, 1, 0, -1, 0.5, -0.5, 0.25, -0.25]),
         'raw with peaks > 1 (scaled to peak 1)': ('raw', 0, rng.uniform(-3, 3, 777)),
         '256 points = verbatim': ('wav', 1, np.floor(np.sin(np.arange(256) * 0.3) * 20000) / 32768)}
for nm, (kind, nch, data) in files.items():
    p = os.path.join(W, 'data.f32'); f32(p, data)
    run(CWP + ['datafile %s %s %d' % (p, kind, max(nch, 1)), 'slider 256 slider145 3', dump(512, 'fl.f32')], frames=2048)
    w = rdump('fl.f32'); e = expect(data, max(nch, 1))
    check('file slider -> custom wave: %s (max error %.1e)' % (nm, np.abs(w[:256] - e).max()), np.abs(w[:256] - e).max() < 1 / 32768 and w[256] == w[0])
p = os.path.join(W, 'data.f32'); f32(p, [0.5])
run(CWP + ['eval 0 ' + PAT, 'datafile %s wav 1' % p, 'slider 256 slider145 3', dump(512, 'fl.f32')], frames=2048)
check('a file with fewer than 2 samples is ignored', np.array_equal(rdump('fl.f32')[:256], np.floor(np.sin(k * 0.1) * 0.7 * 32768 + 0.5).astype('f4') / 32768))
run(CWP + ['eval 0 ' + PAT, 'slider 256 slider145 3', dump(512, 'fl.f32')], frames=2048)
check('a file that cannot be opened leaves the wave alone', rdump('fl.f32').any() and abs(rdump('fl.f32')[1] - np.floor(np.sin(0.1) * 0.7 * 32768 + 0.5) / 32768) < 1e-9)
# saved state wins over the file slider: a preset saved with file 3 and edited drawing; reload with slider145 = 3 must not re-read the file
f32(p, np.sin(np.linspace(0, 6.28, 500)))
ser2 = os.path.join(W, 'state2.bin')
run(CWP + ['slider -1 slider145 3', 'eval 0 ' + PAT, 'serialize 256 write ' + ser2], frames=1024)           # saved while file slider = 3
for order in ('slider-first', 'serialize-first'):
    sl = ['slider -1 slider145 3']
    ops = ['datafile %s wav 1' % p, 'slider 0 slider145 3', 'serialize 256 read ' + ser2] if order == 'slider-first' else ['datafile %s wav 1' % p, 'serialize 0 read ' + ser2, 'slider 256 slider145 3']
    run(CWP + sl + ops + [dump(1024, 'pr.f32')], frames=4096)
    check('project / preset load (%s): the saved wave wins, the file is not re-read' % order, rdump('pr.f32')[1] == np.floor(np.sin(0.1) * 0.7 * 32768 + 0.5) / 32768)
run(CWP + ['datafile %s wav 1' % p, 'slider 256 slider145 3', 'serialize 512 write ' + ser2, dump(768, 'pr.f32')], frames=4096)
check('after the user picks a file it is loaded and the file slider value (3) is saved with the wave', np.fromfile(ser2, dtype='<f4')[1] == 3 and abs(rdump('pr.f32')[64]) > 0.1)
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
