#!/usr/bin/env python3
"""Tests of the "Restart on note" toggle and the restart crossfade of SunVox Chorus (v2), with the REAL JSFX code in the offline
EEL2 runner. Compares against the previous build tests/baseline_chorus_v1/SunVox_Chorus_v1.jsfx (kept as the "before" reference).
usage: python3 tests/test_chorus_restart.py [path/to/SunVox_Chorus.jsfx]   -> tests/results_Chorus_restart.md"""
import os, sys, subprocess, tempfile, shutil
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'SunVox/SunVox_Chorus.jsfx')
V1 = os.path.join(T, 'baseline_chorus_v1/SunVox_Chorus_v1.jsfx')
JR = os.path.join(T, 'eel/jsfx_run'); W = tempfile.mkdtemp(prefix='chr_')
def prep(src, name):
    d = os.path.join(W, name); subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), src, d], stdout=subprocess.DEVNULL); return d
P2 = prep(SRC, 'v2'); P1 = prep(V1, 'v1')
TXT = open(SRC).read()
PROBE = TXT.replace('\n@gfx 640 400', '\nspl0 = ch_l1 / ch_msr; spl1 = ch_ph;\n@gfx 640 400')
PP = prep_txt = None
pp = os.path.join(W, 'probe.jsfx'); open(pp, 'w').write(PROBE); PP = prep(pp, 'probe')
def run(p, x, sr=44100, sl=None, midi=(), block=256):
    n = len(x); ip = os.path.join(W, 'in.f32'); op = os.path.join(W, 'out.bin'); sp = os.path.join(W, 's.spec')
    x.astype(np.float32).tofile(ip)
    L = ['srate %d' % sr, 'frames %d' % n, 'block %d' % block, 'tempo 120', 'input ' + ip, 'output ' + op, 'outf64']
    L += ['slider %d sv_%s %g' % (t, a, v) for t, a, v in (sl or [])] + ['midi %d %d %d %d' % m for m in midi]
    open(sp, 'w').write('\n'.join(L) + '\n')
    r = subprocess.run([JR, p, sp], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    import re; ms = re.search(r'midisend=(\d+)', r.stderr)
    return np.fromfile(op, np.float64).reshape(-1, 2), int(ms.group(1)) if ms else -1
def S(**k): return [(-1, a, v) for a, v in k.items()]
RES = []; FAIL = []
def check(name, ok, info=''):
    RES.append((name, ok, info)); print('%-72s %s  %s' % (name, 'OK' if ok else 'FAIL', info))
    if not ok: FAIL.append(name)
def sig(sr, sec, f=440):
    t = np.arange(int(sr * sec)) / sr; s = 0.4 * np.sin(2 * np.pi * f * t) + 0.15 * np.sin(2 * np.pi * 4 * f * t)
    return np.stack([s, 0.7 * s], 1)
def hp(d): return np.diff(d, 2, prepend=[0, 0])
NOTES = lambda ps: [(p, 0x90, 60, 100) for p in ps]

# 1. toggle off (default): MIDI does not change the output, and it equals v1
same = 0; n = 0; midi_ok = True
for sr in (44100, 96000):
    for mode in range(5):
        x = sig(sr, 3); ps = [int(sr * 0.61), int(sr * 1.33), int(sr * 1.34), int(sr * 2.2)]
        a, _ = run(P2, x, sr, S(mode=mode, depth=80)); b, ms = run(P2, x, sr, S(mode=mode, depth=80), NOTES(ps) + [(ps[0] + 100, 0x80, 60, 0), (ps[1] + 50, 0xB0, 1, 64)])
        c, _ = run(P2, x, sr, S(mode=mode, depth=80, restart=0), NOTES(ps)); v1, _ = run(P1, x, sr, S(mode=mode, depth=80))
        n += 1; same += np.array_equal(a, b) and np.array_equal(a, c) and np.array_equal(a, v1); midi_ok &= ms == 6
check('toggle off (default): output with MIDI == without MIDI == v1, every mode, 44.1 + 96 kHz', same == n, '%d / %d identical' % (same, n))
check('MIDI pass-through with the toggle off (6 events incl. note-off and CC)', midi_ok)

# 2. toggle on: restart happens (phase back to Set LFO phase) and MIDI still passes
x = np.zeros((44100 * 2, 2)); p = 30000
y, ms = run(PP, x, sl=S(mode=1, depth=50, restart=1), midi=NOTES([p]))
check('toggle on: note-on restarts the slow LFO (probe: phase 0 at the note), MIDI passed through', y[p, 1] < 0.01 and y[p - 1, 1] > 0.01 and ms == 1, 'phase before %.3f, at note %.3f, midisend %d' % (y[p - 1, 1], y[p, 1], ms))

# 3. click measurement around restarts: high-passed difference to the no-MIDI render, relative to the no-MIDI signal's own HF content
def clicks(p, sl, sr, notes, sec=4.0, mode=1):
    x = sig(sr, sec); y, _ = run(p, x, sr, sl, NOTES(notes)); yn, _ = run(p, x, sr, sl)
    dd = y[:, 0] - yn[:, 0]; base = np.percentile(np.abs(hp(yn[:, 0])), 99.9)
    h = np.abs(hp(dd)); step = np.abs(np.diff(dd, prepend=0))
    return [h[q - 2:q + int(0.012 * sr)].max() / base for q in notes], [step[q - 2:q + int(0.012 * sr)].max() for q in notes], y, yn
before = []; after = []; sb = []; sa = []
for sr in (44100, 48000, 96000):
    notes = [int(sr * 0.73), int(sr * 1.91), int(sr * 2.37)]
    for mode in range(5):
        for depth in (50, 100):
            r, s, _, _ = clicks(P1, S(mode=mode, depth=depth), sr, notes); before += r; sb += s
            r, s, _, _ = clicks(P2, S(mode=mode, depth=depth, restart=1), sr, notes); after += r; sa += s
check('restart click: worst high-frequency click energy ratio, before (v1) vs after (v2, 8 ms crossfade), 5 modes x 2 depths x 3 rates x 3 notes',
      max(after) < 1.0 and max(after) < 0.25 * max(before), 'before worst %.2f (median %.2f), after worst %.2f (median %.2f); worst step in the difference signal before %.4f, after %.4f' % (max(before), np.median(before), max(after), np.median(after), max(sb), max(sa)))

# 4. after the 8 ms crossfade the output is the plain restarted chorus: compare with v1 (which restarted without a fade)
x = sig(44100, 3); p = 44100
a, _ = run(P1, x, sl=S(mode=2, depth=80), midi=NOTES([p])); b, _ = run(P2, x, sl=S(mode=2, depth=80, restart=1), midi=NOTES([p]))
tail = np.abs(a - b)[p + int(0.060 * 44100):].max()
check('from 60 ms after the restart (crossfade + wet high-pass decay) v2 == v1 restarted output', tail < 1e-9, 'max diff %.2g' % tail)
seg = np.abs(a - b)[p:p + int(0.008 * 44100)].max()
check('during the crossfade the output is a blend (differs from the hard restart)', seg > 1e-3, 'max diff %.3f' % seg)

# 5. rapid repeated notes / retrigger during a crossfade, chords, note-offs
worst = 0; worst_step = 0; cnt = 0
for mode in range(5):
    for gap_ms in (1, 3, 5, 8, 20):
        x = sig(44100, 3); ps = [40000 + int(44100 * gap_ms / 1000) * k for k in range(6)] + [60000, 60000, 60001]
        sl = S(mode=mode, depth=90, restart=1)
        y, _ = run(P2, x, sl=sl, midi=NOTES(ps) + [(45000, 0x80, 60, 0)]); yn, _ = run(P2, x, sl=sl)
        dd = y[:, 0] - yn[:, 0]; base = np.percentile(np.abs(hp(yn[:, 0])), 99.9)
        worst = max(worst, np.abs(hp(dd)).max() / base); cnt += 1
        assert np.isfinite(y).all()
check('rapid retriggers (gaps 1-20 ms, 6 notes, chords on one sample, note-off), all modes: no click', worst < 1.0, '%d runs, worst HF ratio %.2f' % (cnt, worst))
# reference: the same rapid sequence on v1
worst1 = 0
for mode in range(5):
    x = sig(44100, 3); ps = [40000 + int(44100 * 0.003) * k for k in range(6)]
    sl = S(mode=mode, depth=90); y, _ = run(P1, x, sl=sl, midi=NOTES(ps)); yn, _ = run(P1, x, sl=sl)
    worst1 = max(worst1, np.abs(hp(y[:, 0] - yn[:, 0])).max() / np.percentile(np.abs(hp(yn[:, 0])), 99.9))
print('   (v1 rapid retriggers, 3 ms gaps: worst HF ratio %.2f)' % worst1)

# 6. mono compatibility and block-size independence with restarts
x = sig(44100, 2); ps = [20000, 20100, 40000]
y, _ = run(P2, x, sl=S(mode=4, depth=80, restart=1, mix=60), midi=NOTES(ps))
gd = min(1, 2 * (1 - 0.6)); xf = x.astype(np.float32).astype(np.float64); mono = np.abs(y.sum(1) - gd * (xf[:, 0] + xf[:, 1])).max()
check('mono compatibility kept through restarts', mono < 1e-12, 'max diff %.2g' % mono)
ys = [run(P2, x, sl=S(mode=3, depth=80, restart=1), midi=NOTES(ps), block=b)[0] for b in (1, 64, 1000)]
check('block size 1 / 64 / 1000 with restarts: identical output', all(np.array_equal(ys[0], q) for q in ys[1:]))
# 7. switching the toggle while playing, and Set LFO phase, stay click-free
y, _ = run(P2, x, sl=S(mode=1, depth=80) + [(20000, 'restart', 1), (50000, 'restart', 0)], midi=NOTES([30000]))
check('toggling the switch during playback: finite, bounded', np.isfinite(y).all() and np.abs(y).max() < 2, 'peak %.2f' % np.abs(y).max())

with open(os.path.join(T, 'results_Chorus_restart.md'), 'w') as fo:
    fo.write('# SunVox Chorus: Restart on note toggle + restart crossfade\n\n%d / %d checks passed (`python3 tests/test_chorus_restart.py`).\n\n| check | result | detail |\n|---|---|---|\n' % (len(RES) - len(FAIL), len(RES)))
    for nm, ok, info in RES: fo.write('| %s | %s | %s |\n' % (nm, 'OK' if ok else 'FAIL', info.replace('|', '/')))
print('\n%d / %d checks passed' % (len(RES) - len(FAIL), len(RES)))
shutil.rmtree(W, ignore_errors=True); sys.exit(1 if FAIL else 0)
