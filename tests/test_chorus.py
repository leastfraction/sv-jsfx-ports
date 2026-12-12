#!/usr/bin/env python3
"""Offline tests of SunVox Chorus (original module) with the REAL JSFX code in the WDL EEL2 runner (tests/eel/jsfx_run).
A probe copy of the plugin (built in a temp dir) replaces the outputs with the live tap delays of voices 1 and 2 (ms), so the
LFO / depth / pitch-cap / tempo-sync behaviour is checked on the exact values the audio code uses.
Checks: finite output + no subnormals at extreme settings, decay to silence, mono compatibility (L + R has no wet), depth 0 = dry,
depth taper (low = small, high = capped), pitch cap, sample-rate independence (44.1 / 48 / 96 kHz: tap trajectories and wet
frequency response), tempo sync (host and manual tempo, locked to the song position), Set LFO phase / note-on, MIDI pass-through,
bypass, block-size independence, smooth parameter changes, CPU (interpreter).
usage: python3 tests/test_chorus.py [path/to/SunVox_Chorus.jsfx]   -> tests/results_Chorus.md"""
import os, re, sys, subprocess, tempfile, shutil
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'SunVox/SunVox_Chorus.jsfx')
JR = os.path.join(T, 'eel/jsfx_run'); W = tempfile.mkdtemp(prefix='chorus_')
def prep(text, name):
    p = os.path.join(W, name + '.jsfx'); open(p, 'w').write(text); d = os.path.join(W, name)
    subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), p, d], stdout=subprocess.DEVNULL); return d
TXT = open(SRC).read()
P_AUDIO = prep(TXT, 'audio')
assert TXT.count('\n@gfx 640 400') == 1
PROBE = TXT.replace('\n@gfx 640 400', '\nspl0 = ch_l1 / ch_msr; spl1 = ch_l2 / ch_msr;\n@gfx 640 400')   # taps of the running LFO set (after a restart: the restarted one)
P_PROBE = prep(PROBE, 'probe')
rng = np.random.default_rng(5)
def run(p, x, sr=44100, sl=(), midi=(), block=256, tempo=120, play=None, f64=False):
    n = len(x); ip = os.path.join(W, 'in.f32'); op = os.path.join(W, 'out.bin'); sp = os.path.join(W, 's.spec')
    x.astype(np.float32).tofile(ip)
    L = ['srate %d' % sr, 'frames %d' % n, 'block %d' % block, 'tempo %g' % tempo, 'input ' + ip, 'output ' + op]
    if f64: L.append('outf64')
    if play is not None: L.append('play %d %g' % play)
    L += ['slider %d %s %g' % (t, v, val) for t, v, val in sl] + ['midi %d %d %d %d' % m for m in midi]
    open(sp, 'w').write('\n'.join(L) + '\n')
    r = subprocess.run([JR, p, sp], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    y = np.fromfile(op, np.float64 if f64 else np.float32).reshape(-1, 2)
    m = re.search(r'\(([\d.]+)x realtime', r.stderr); ms = re.search(r'midisend=(\d+)', r.stderr)
    return y, float(m.group(1)) if m else 0, int(ms.group(1)) if ms else -1
def noise(n, a=0.5): return rng.uniform(-a, a, (n, 2)).astype(np.float32)
def sine(n, sr, f=1000, a=0.5): q = a * np.sin(2 * np.pi * f * np.arange(n) / sr); return np.stack([q, q], 1).astype(np.float32)
def S(**k): return [(-1, 'sv_' + a, v) for a, v in k.items()]
RES = []; FAIL = []
def check(name, ok, info=''):
    RES.append((name, ok, info)); print('%-70s %s  %s' % (name, 'OK' if ok else 'FAIL', info))
    if not ok: FAIL.append(name)
FLT_MIN = 1.1754944e-38
def subn(y): return int(((y != 0) & (np.abs(y) < FLT_MIN)).sum())

# ---- 1. stability: extreme settings, every mode, loud noise / impulses / silence
worst = 0; bad = 0
for mode in range(5):
    for extra in (dict(), dict(depth=100, mix=100, out=120, sat=100, hiss=100, comp=1, resp=256, lp=160, hp=20),
                  dict(depth=100, voices=1, vibd=100, vibr=120, lfof=512, lfou=2, sweep=1000, delay=2000, wave=2, resp=0, lp=40, hp=200, comp=1)):
        x = noise(44100, 1.0); x[22050:] = 0; x[30000] = [1, -1]
        y, _, _ = run(P_AUDIO, x, sl=S(mode=mode, **extra))
        fin = np.isfinite(y).all(); worst = max(worst, float(np.abs(y).max())); bad += (not fin) + subn(y)
check('stability: 15 extreme combinations finite, no float32 subnormals', bad == 0, 'peak %.2f' % worst)
x = noise(44100 * 12, 0.5); x[44100:] = 0
y, _, _ = run(P_AUDIO, x, sl=S(mode=4, comp=1, sat=60))
tail = np.abs(y[-44100:]).max()
check('decay: 11 s of silence after noise -> exact silence, no subnormals', tail == 0 and subn(y) == 0, 'last-second peak %g' % tail)
y, _, _ = run(P_AUDIO, x, sl=S(mode=4, hiss=40))
check('hiss 40 %: tail is only the faint hiss (below -60 dBFS)', 20 * np.log10(np.abs(y[-44100:]).max() + 1e-30) < -60, '%.1f dBFS' % (20 * np.log10(np.abs(y[-44100:]).max() + 1e-30)))

# ---- 2. mono compatibility: L + R = dry L + dry R (x dry gain x output), in every mode
mono = 0
for mode in range(5):
    for mix in (25, 50, 100):
        x = noise(44100); y, _, _ = run(P_AUDIO, x, sl=S(mode=mode, mix=mix, depth=80, hiss=30, comp=1), f64=True)
        gd = min(1, 2 * (1 - mix / 100)); mono = max(mono, float(np.abs((y[:, 0] + y[:, 1]) - gd * (x[:, 0].astype(np.float64) + x[:, 1])).max()))
check('mono compatibility: L + R == dry gain x (dry L + dry R), 15 cases', mono < 1e-12, 'max diff %.2g' % mono)
x = noise(44100); y, _, _ = run(P_AUDIO, x, sl=S(depth=0), f64=True)
check('depth 0: output == dry input (wet fully faded out)', np.abs(y - x.astype(np.float64)).max() < 1e-12, 'max diff %.2g' % np.abs(y - x).max())

# ---- 3. depth taper, pitch cap (probe: tap delays in ms)
def taps(sl, sr=44100, sec=4.0, **k):
    y, _, _ = run(P_PROBE, np.zeros((int(sr * sec), 2), np.float32), sr=sr, sl=sl, f64=True, **k); return y
def pdev(d, sr): return float(np.abs(np.diff(d[:, 0])).max() * sr / 1000)   # peak |d delay / dt| = peak frequency deviation
def cents(p): return 1200 * np.log2(1 + p)
rows = []
for dep in (10, 25, 50, 75, 100):
    d = taps(S(mode=2, depth=dep)); rows.append((dep, d[:, 0].max() - d[:, 0].min(), cents(pdev(d, 44100))))
info = '; '.join('%d%%: sweep %.2f ms, %.1f c' % r for r in rows)
check('depth taper (mode II): monotonic, 10 % tiny, 50 % ~ nominal 3.7 ms, top capped', all(rows[i][1] < rows[i + 1][1] for i in range(4)) and rows[0][1] < 0.2 and abs(rows[2][1] - 3.7) < 0.11, info + ' (50 %: the pitch cap trims II by ~2 %)')
capmax = 0
for mode, extra in ((0, dict(lfou=2, lfof=20, sweep=1000, vibd=100, vibr=120)), (0, dict(lfou=2, lfof=512, sweep=1000)), (2, {}), (3, {}), (4, {}), (0, dict(vibd=100, vibr=120, sweep=0))):
    d = taps(S(mode=mode, depth=100, wave=1, **extra), sec=2.0); capmax = max(capmax, cents(pdev(d, 44100)))
check('pitch cap: depth 100 at the fastest / deepest settings stays <= ~21 cents', capmax <= 21.5, 'worst %.1f cents' % capmax)
d = taps(S(mode=4, depth=50)); l = np.abs(d[:, 0] - d[:, 1]).max()
check('ensemble: voices 1 and 2 differ (120 deg apart)', l > 0.5, 'max |d1 - d2| %.2f ms' % l)
d = taps(S(mode=1, depth=50), sec=4.0)
f = np.fft.rfft(d[:, 0] - d[:, 0].mean()); fr = np.argmax(np.abs(f[1:])) + 1; hz = fr * 44100 / len(d)
check('mode I slow LFO at ~0.51 Hz, delay 1.66 - 5.36 ms', abs(hz - 0.5) < 0.13 and abs(d[:, 0].min() - 1.66) < 0.02 and abs(d[:, 0].max() - 5.36) < 0.03, '%.2f Hz, %.2f - %.2f ms' % (hz, d[:, 0].min(), d[:, 0].max()))
d = taps(S(mode=3, depth=50), sec=2.0); hp = d[:, 0] - np.convolve(d[:, 0], np.ones(2205) / 2205, 'same')
check('I+II: slow sweep plus a fast shimmer (vibrato component present)', np.abs(hp[3000:-3000]).max() > 0.03 and d[:, 0].max() - d[:, 0].min() > 2.0, 'sweep %.2f ms, shimmer +/-%.3f ms' % (d[:, 0].max() - d[:, 0].min(), np.abs(hp[3000:-3000]).max()))

# ---- 4. sample-rate independence: tap trajectories (ms vs time) and the wet response
traj = {}
for sr in (44100, 48000, 96000):
    d = taps(S(mode=3, depth=70), sr=sr, sec=2.0); t = np.arange(len(d)) / sr; traj[sr] = np.interp(np.arange(0, 1.9, 0.001), t, d[:, 0])
dv = max(np.abs(traj[48000] - traj[44100]).max(), np.abs(traj[96000] - traj[44100]).max())
check('sample rate: tap delay (ms) vs time identical at 44.1 / 48 / 96 kHz', dv < 0.002, 'max diff %.4f ms' % dv)
H = {}
for sr in (44100, 48000, 96000):
    x = noise(sr * 2); y, _, _ = run(P_AUDIO, x, sr=sr, sl=S(mode=0, lfof=0, sweep=0, vibd=0, depth=50, mix=100, sat=0), f64=True)
    wet = (y[:, 0] - y[:, 1]) / 2; xm = (x[:, 0] + x[:, 1]) / 2
    fq = np.array([100, 300, 1000, 3000, 6000, 9000, 12000])
    Xf = np.fft.rfft(xm[sr // 2:]); Yf = np.fft.rfft(wet[sr // 2:]); fa = np.fft.rfftfreq(len(xm) - sr // 2, 1 / sr)
    def band(f0): m = (fa > f0 * 0.9) & (fa < f0 * 1.1); return 10 * np.log10((np.abs(Yf[m]) ** 2).sum() / (np.abs(Xf[m]) ** 2).sum())
    H[sr] = np.array([band(f0) for f0 in fq])
dh = max(np.abs(H[48000] - H[44100])[:5].max(), np.abs(H[96000] - H[44100])[:5].max())
check('sample rate: wet response within 0.5 dB up to 6 kHz at 44.1 / 48 / 96 kHz', dh < 0.5, '44.1k: ' + ' '.join('%.1f' % v for v in H[44100]) + ' dB at 0.1/0.3/1/3/6/9/12 kHz; max dev %.2f dB' % dh)
check('BBD low-pass: 9 kHz default, >= 20 dB down at 12 kHz vs 1 kHz', H[44100][2] - H[44100][6] > 20 and H[44100][2] - H[44100][4] < 2, '1k %.1f, 6k %.1f, 12k %.1f dB' % (H[44100][2], H[44100][4], H[44100][6]))
check('wet high-pass: 100 Hz at least 3 dB below 1 kHz (80 Hz default)', H[44100][2] - H[44100][0] > 1.5 and H[44100][2] - H[44100][1] < 1.0, '100 Hz %.1f, 300 Hz %.1f dB' % (H[44100][0], H[44100][1]))

# ---- 5. tempo sync: Manual, unit line (1 line = 6 ticks = 1/4 beat at tpl 6): period 4 lines = 1 beat
for tempo, bpmsl in ((120, 0), (100, 0), (90, 140)):
    bpm = bpmsl or tempo
    d = taps(S(mode=0, lfou=4, lfof=4, tpl=6, bpm=bpmsl, depth=50, vibd=0), sec=3.0, tempo=tempo, play=(1, 0.0), block=64)
    per = 60 / bpm; n0 = int(0.5 * 44100); idx = n0 + np.argmin(d[n0:n0 + int(per * 44100) + 1, 0])
    tmin = idx / 44100; ph = (tmin / per) % 1
    f = np.fft.rfft(d[:, 0] - d[:, 0].mean()); fr = (np.argmax(np.abs(f[1:])) + 1) * 44100 / len(d)
    check('tempo sync: %s %d BPM, 4 lines = 1 beat, minimum on the beat' % ('host' if not bpmsl else 'Tempo slider', bpm), abs(fr - bpm / 60) < 0.34 and min(ph, 1 - ph) < 0.01, 'LFO %.2f Hz (expect %.2f), min at beat phase %.3f' % (fr, bpm / 60, ph))
d1 = taps(S(mode=0, lfou=3, lfof=96, depth=50), sec=2.0, tempo=120, play=(1, 0.0), block=64)
d2 = taps(S(mode=0, lfou=3, lfof=96, depth=50), sec=2.0, tempo=120, play=(1, 0.5), block=64)
sh = int(0.25 * 44100)
check('tempo sync: starting the song half a beat later shifts the LFO by half a beat', np.abs(d1[sh + 64:sh + 20000, 0] - d2[64:20000, 0]).max() < 0.01, 'max diff %.4f ms' % np.abs(d1[sh + 64:sh + 20000, 0] - d2[64:20000, 0]).max())
# ---- 6. Set LFO phase, note-on, MIDI pass-through
a = taps(S(mode=1, depth=50, lfop=128), sec=1.0); b = taps(S(mode=1, depth=50, lfop=0), sec=1.0)
check('Set LFO phase 128 starts the sweep half a cycle on (max instead of min)', abs(a[0, 0] - 5.36) < 0.02 and abs(b[0, 0] - 1.66) < 0.02, 'start %.2f vs %.2f ms' % (a[0, 0], b[0, 0]))
y, _, ms = run(P_PROBE, np.zeros((44100, 2), np.float32), sl=S(mode=1, depth=50, restart=1), midi=[(20000, 144, 60, 100), (30000, 128, 60, 0), (31000, 176, 1, 5)], f64=True)   # (restart toggle on)
check('note-on restarts the slow LFO (Restart on note = on); MIDI passed through', abs(y[20000, 0] - 1.66) < 0.02 and y[19990, 0] > 3 and ms == 3, 'delay at note %.2f ms (before %.2f), midisend=%d' % (y[20000, 0], y[19990, 0], ms))
# ---- 7. bypass, block size, smooth changes
x = noise(44100); y, _, _ = run(P_AUDIO, x, sl=S(byp=1, mode=4), f64=True)
check('bypass on: output == input', np.abs(y - x.astype(np.float64)).max() < 1e-12, 'max diff %.2g' % np.abs(y - x).max())
y, _, _ = run(P_AUDIO, x, sl=S(mode=4, byp=0) + [(22050, 'sv_byp', 1)], f64=True); dj = np.abs(np.diff(y[:, 0]))[22000:23500].max()
check('bypass switch is a crossfade (no step)', dj < 1.2, 'max sample step %.3f (input steps up to ~1)' % dj)
ys = [run(P_AUDIO, x, sl=S(mode=4, comp=1, hiss=20, sat=50), block=b, f64=True)[0] for b in (1, 64, 1000)]
check('block size 1 / 64 / 1000: identical output', all(np.array_equal(ys[0], q) for q in ys[1:]))
xs = sine(88200, 44100, 220, 0.5); y, _, _ = run(P_AUDIO, xs, sl=S(mode=1) + [(44100, 'sv_mode', 4), (44100, 'sv_depth', 100)], f64=True)
d2 = np.abs(np.diff(y[:, 0], 2))[44000:50000].max(); d2r = np.abs(np.diff(y[:, 0], 2))[30000:44000].max()
check('mode + depth jump glides (Response): no click', d2 < 3 * d2r, 'max 2nd difference %.4f vs %.4f before' % (d2, d2r))
# ---- 8. CPU (portable interpreter, one core)
cpu = {}
for name, sl in (('default (I)', S()), ('Ensemble + compander + hiss + saturation', S(mode=4, comp=1, hiss=30, sat=60))):
    cpu[name] = max(run(P_AUDIO, noise(441000), sl=sl, block=512)[1] for _ in range(2))
check('CPU (interpreter, stereo 44.1 kHz)', min(cpu.values()) > 5, '; '.join('%s %.1fx realtime' % kv for kv in cpu.items()))
with open(os.path.join(T, 'results_Chorus.md'), 'w') as fo:
    fo.write('# SunVox Chorus (original) offline tests\n\n%d / %d checks passed (`python3 tests/test_chorus.py`).\n\n| check | result | detail |\n|---|---|---|\n' % (len(RES) - len(FAIL), len(RES)))
    for n, ok, info in RES: fo.write('| %s | %s | %s |\n' % (n, 'OK' if ok else 'FAIL', info.replace('|', '/')))
print('\n%d / %d checks passed' % (len(RES) - len(FAIL), len(RES)))
shutil.rmtree(W, ignore_errors=True)
sys.exit(1 if FAIL else 0)
