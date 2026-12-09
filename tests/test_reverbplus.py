#!/usr/bin/env python3
"""Reverb+ sanity tests (offline WDL EEL2 runner): bit-identity to SunVox_Reverb.jsfx with every extension neutral,
stability (no NaN / inf, bounded) at max shimmer + max feedback + hold for 20 s of noise, CPU estimate, shimmer behaviour, shimmer fade-in (bit-identity to v2 at fade 0, swell / retrigger / no retrigger on continuous input).
usage: python3 tests/test_reverbplus.py [identity|stab|cpu|shim|fade|all]"""
import os, sys, subprocess, tempfile, re
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
JR = os.path.join(T, 'eel/jsfx_run'); REL = os.path.join(R, 'SunVox')
W = tempfile.mkdtemp(prefix='rptest_')
PREP = {}
for nm, f in (('rv', 'SunVox_Reverb.jsfx'), ('rp', 'SunVox_ReverbPlus.jsfx')):
    PREP[nm] = os.path.join(W, 'prep_' + nm)
    subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(REL, f), PREP[nm]], stdout=subprocess.DEVNULL)
PREP['v2'] = os.path.join(W, 'prep_v2')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'),
                       os.path.join(T, 'baseline_reverbplus_v2/SunVox_ReverbPlus.jsfx'), PREP['v2']], stdout=subprocess.DEVNULL)
def run(plug, x, sl=None, sr=44100, block=64, changes=(), f64=False):
    """x: (frames, 2) float32. sl: {var: value} at t=0; changes: [(t, var, value)]. Returns (out (frames,2), realtime factor)."""
    n = len(x); ip = os.path.join(W, 'in.f32'); op = os.path.join(W, 'out.f32'); sp = os.path.join(W, 'spec.txt')
    x.astype(np.float32).tofile(ip)
    L = ['srate %d' % sr, 'frames %d' % n, 'block %d' % block, 'input ' + ip, 'output ' + op] + (['outf64'] if f64 else [])
    L += ['slider 0 %s %r' % kv for kv in (sl or {}).items()] + ['slider %d %s %r' % c for c in changes]
    open(sp, 'w').write('\n'.join(L) + '\n')
    r = subprocess.run([JR, PREP[plug], sp], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    m = re.search(r'\(([\d.]+)x realtime', r.stderr)
    return np.fromfile(op, dtype=np.float64 if f64 else np.float32).reshape(-1, 2), float(m.group(1)) if m else 0.0
SR = 44100; rng = np.random.default_rng(7)
def noise(sec, amp=0.5): return rng.uniform(-amp, amp, (int(sec * SR), 2)).astype(np.float32)
def burst(sec, bsec=0.25): x = np.zeros((int(sec * SR), 2), np.float32); x[:int(bsec * SR)] = noise(bsec); return x
def impulse(sec): x = np.zeros((int(sec * SR), 2), np.float32); x[100] = (0.9, 0.5); x[22150] = (-0.7, 0.7); return x

def identity():
    cases = [('impulse default', impulse(4), {}), ('noise burst default', burst(4), {}),
             ('burst prec=source, HQ mono, allpass improved', burst(3), {'sv_prec': 0, 'sv_mode': 1, 'sv_allpass': 2}),
             ('burst prec=fast, LQ, width 100, dry 100', burst(3), {'sv_prec': 1, 'sv_mode': 2, 'sv_width': 100, 'sv_dry': 100, 'sv_wet': 200}),
             ('noise room 40 seed 5 allpass off', noise(3), {'sv_room': 40, 'sv_seed': 5, 'sv_allpass': 0, 'sv_damp': 60}),
             ('burst freeze', burst(3), {'sv_freeze': 1, 'sv_mode': 3})]
    ok = True
    for nm, x, s in cases:
        a, _ = run('rv', x, s); b, _ = run('rp', x, s)
        same = np.array_equal(a, b); ok &= same
        print('  %-48s %s (max diff %g, %d samples)' % (nm, 'BIT-IDENTICAL' if same else 'DIFFERENT', np.abs(a.astype(float) - b).max(), a.size))
    # also: extension neutral again after use (turn everything on, then back to neutral) -> identical to original path state? only checks that the exact path resumes
    x = burst(6); ch = [(2 * SR, 'sv_sha', 50), (2 * SR, 'sv_pre', 80), (2 * SR, 'sv_mdep', 40), (3 * SR, 'sv_sha', 0), (3 * SR, 'sv_pre', 0), (3 * SR, 'sv_mdep', 0)]
    b, _ = run('rp', x, {}, changes=ch); a, _ = run('rv', x, {})
    print('  extensions on at 2 s and off at 3 s: first 2 s identical = %s; no NaN = %s' % (np.array_equal(a[:2 * SR - 64], b[:2 * SR - 64]), np.isfinite(b).all()))
    return ok
def stab():
    x = noise(20, 0.8)
    s = {'sv_sha': 100, 'sv_fb': 256, 'sv_wet': 256, 'sv_dry': 256, 'sv_mdep': 100, 'sv_pre': 500, 'sv_shi': 2, 'sv_sht': 100, 'sv_hid': 0, 'sv_room': 128, 'sv_duck': 0}
    res = []
    for nm, ss, ch in (('max shimmer + fb + wet, +12&+7', s, ()),
                       ('same + hold on at 10 s', s, [(10 * SR, 'sv_hold', 1)]),
                       ('same + freeze (SunVox) + hold', dict(s, sv_freeze=1, sv_hold=1), ()),
                       ('+24, room 128, window 30', dict(s, sv_shi=5, sv_shw=30, sv_sht=100), ()),
                       ('-12 & +12, mono mode, 96 kHz-free', dict(s, sv_shi=6, sv_mode=1), ()),
                       ('LQ, +24, max mod, hold toggled', dict(s, sv_mode=2, sv_shi=5), [(5 * SR, 'sv_hold', 1), (8 * SR, 'sv_hold', 0), (12 * SR, 'sv_hold', 1)])):
        y, _ = run('rp', x, ss, changes=ch, f64=True)
        fin = np.isfinite(y).all(); pk = np.abs(y).max(); tail = np.abs(y[-SR:]).max()
        print('  %-40s finite=%s peak=%.2f last-second peak=%.2f' % (nm, fin, pk, tail)); res.append(fin and pk < 20)
    return all(res)
def cpu():
    x = noise(10, 0.3)
    base = {'sv_prec': 2}
    for nm, s in (('original Reverb, official-exact (default)', None), ('original Reverb, fast', {'sv_prec': 1}),
                  ('Reverb+ neutral (exact path)', {}), ('Reverb+ pre-delay + tone only', {'sv_pre': 100, 'sv_lod': 30, 'sv_hid': 30}),
                  ('Reverb+ + mod 50%', {'sv_pre': 100, 'sv_mdep': 50, 'sv_lod': 30, 'sv_hid': 30}),
                  ('Reverb+ + shimmer +12', {'sv_sha': 60, 'sv_shi': 0, 'sv_mdep': 50}),
                  ('Reverb+ everything, +12 & +7, duck', {'sv_sha': 60, 'sv_shi': 2, 'sv_mdep': 50, 'sv_lod': 30, 'sv_hid': 30, 'sv_pre': 100, 'sv_duck': 50}),
                  ('same, LQ mode', {'sv_sha': 60, 'sv_shi': 2, 'sv_mdep': 50, 'sv_lod': 30, 'sv_hid': 30, 'sv_pre': 100, 'sv_duck': 50, 'sv_mode': 2})):
        _, rt = run('rv' if nm.startswith('original') else 'rp', x, s or {})
        print('  %-44s %.1fx realtime (portable interpreter) -> %.1f%% of one core there' % (nm, rt, 100 / rt))
def shim():
    """REAPER-like run (48 kHz, block 512, plucked notes 220 / 261.6 / 196 Hz, default Dry/Wet, wet-only measured with Dry 0):
    energy 1 and 2 octaves above the notes, shimmer 50 % (+12) vs 0, at three Feedback settings."""
    sr = 48000; n = 12 * sr; tt = np.arange(n) / sr; x = np.zeros((n, 2), np.float32)
    for st, f in ((0.2, 220), (3.2, 261.6), (6.2, 196)):
        s = int(st * sr); m = int(2.5 * sr); q = tt[:m]
        x[s:s + m, 0] = x[s:s + m, 1] = sum(a * np.sin(2 * np.pi * f * h * q) for h, a in ((1, .5), (2, .25), (3, .12))) * np.exp(-q * 2.5)
    def bands(y):
        seg = y[sr:, 0].astype(float) * np.hanning(len(y) - sr); sp = np.abs(np.fft.rfft(seg)) ** 2; fr = np.fft.rfftfreq(len(seg), 1 / sr)
        return [sum(sp[(fr > f * k * .94) & (fr < f * k * 1.06)].sum() for f in (220, 261.6, 196)) for k in (2, 4)] + [sp.sum()]
    ok = True
    for fb in (256, 200, 128):
        b0 = bands(run('rp', x, {'sv_dry': 0, 'sv_fb': fb}, sr=sr, block=512, f64=True)[0])
        b1 = bands(run('rp', x, {'sv_dry': 0, 'sv_fb': fb, 'sv_sha': 50}, sr=sr, block=512, f64=True)[0])
        d = [10 * np.log10(a / b) for a, b in zip(b1, b0)]
        print('  Feedback %3d: shimmer 50%% +12: +1 oct %+.1f dB, +2 oct %+.1f dB, wet total %+.1f dB' % (fb, *d)); ok &= d[0] > 5 and d[1] > 15
    return ok
def _tone(sec, f=220.0, amp=0.4, sr=SR):
    n = int(sec * sr); q = np.arange(n, dtype=np.float64) / sr
    y = (amp * np.sin(2 * np.pi * f * q)).astype(np.float32)
    return np.stack([y, y], 1)

def _band(y, f0, sr, lo=0.91, hi=1.09):
    """Energy in a narrow band around f0 from a mono-ish wet signal."""
    s = y[:, 0].astype(np.float64)
    if len(s) < 16: return 0.0
    w = np.hanning(len(s)); sp = np.abs(np.fft.rfft(s * w)) ** 2
    fr = np.fft.rfftfreq(len(s), 1 / sr)
    m = (fr > f0 * lo) & (fr < f0 * hi)
    return float(sp[m].sum()) if m.any() else 0.0

def fade():
    """Shimmer fade-in: fade 0 is bit-identical to v2; swell ramps after a silence gap and
    restarts on a new phrase; continuous input (and a short gap) does not retrigger; no NaN."""
    ok = True
    # ---- bit-identity to v2 when fade-in is 0 (default) ----
    cases = [
        ('impulse, all default (fade 0, shimmer 0)', impulse(4), {}),
        ('burst + shimmer 50, fade default', burst(4), {'sv_sha': 50, 'sv_fb': 200}),
        ('burst + shimmer 50, fade explicitly 0', burst(4), {'sv_sha': 50, 'sv_fb': 200, 'sv_shfade': 0}),
        ('two bursts, shimmer +12&+7, pre/mod/duck, fade 0', burst(5, 0.4),
         {'sv_sha': 60, 'sv_shi': 2, 'sv_mdep': 40, 'sv_pre': 80, 'sv_duck': 40, 'sv_lod': 20, 'sv_hid': 20, 'sv_shfade': 0}),
        ('noise + shimmer 100 + hold off, fade 0', noise(3, 0.4), {'sv_sha': 100, 'sv_fb': 256, 'sv_shfade': 0}),
    ]
    # two-phrase input, fade 0 must still match v2 (detector must not touch the audio path)
    x2 = np.zeros((int(4.2 * SR), 2), np.float32)
    x2[:int(1.5 * SR)] = _tone(1.5)
    x2[int(2.1 * SR):int(3.6 * SR)] = _tone(1.5)
    cases.append(('two phrases 600 ms gap, shimmer 50, fade 0', x2, {'sv_sha': 50, 'sv_dry': 0, 'sv_shfade': 0}))
    for nm, x, s in cases:
        a, _ = run('v2', x, {k: v for k, v in s.items() if k != 'sv_shfade'})
        b, _ = run('rp', x, s)
        same = np.array_equal(a, b)
        ok &= same
        print('  v2 identity: %-56s %s (max diff %g)' % (nm, 'BIT-IDENTICAL' if same else 'DIFFERENT',
              np.abs(a.astype(float) - b.astype(float)).max()))

    # ---- swell after a gap, restart on a new phrase ----
    sr = 44100; f0 = 220.0
    gap = 0.60  # > 350 ms
    t1, sil, t2 = 3.0, gap, 3.0
    n = int((t1 + sil + t2) * sr)
    x = np.zeros((n, 2), np.float32)
    x[:int(t1 * sr)] = _tone(t1, f0, 0.45, sr)
    x[int((t1 + sil) * sr):] = _tone(t2, f0, 0.45, sr)
    sl0 = {'sv_dry': 0, 'sv_wet': 80, 'sv_sha': 70, 'sv_shi': 0, 'sv_fb': 200, 'sv_shfade': 0}
    slF = dict(sl0, sv_shfade=2000)
    y0, _ = run('rp', x, sl0, sr=sr, block=64, f64=True)
    yF, _ = run('rp', x, slF, sr=sr, block=64, f64=True)
    fin = np.isfinite(yF).all() and np.isfinite(y0).all()
    ok &= fin
    print('  two-phrase render finite: %s  peaks fade0=%.3f fade2s=%.3f' % (fin, np.abs(y0).max(), np.abs(yF).max()))

    def win(y, t, dur=0.25):
        a = int(t * sr); b = min(len(y), a + int(dur * sr))
        return _band(y[a:b], 2 * f0, sr)

    # early first phrase (after ~shifter window, well before 2 s): fade should be much quieter at +12
    e0_early = win(y0, 0.15); eF_early = win(yF, 0.15)
    e0_late = win(y0, 1.85); eF_late = win(yF, 1.85)
    t2s = t1 + sil
    e0_re = win(y0, t2s + 0.15); eF_re = win(yF, t2s + 0.15)
    eF_re_late = win(yF, t2s + 1.85)
    def db(a, b):
        return 10 * np.log10(max(a, 1e-30) / max(b, 1e-30))
    early_db = db(eF_early, e0_early)
    late_db = db(eF_late, e0_late)
    re_db = db(eF_re, e0_re)
    # fade-in at 0.15 s of a 2 s S-curve is ~smoothstep(0.075) ~ 0.016, so ~ -36 dB at the shifter;
    # allow generous slack for reverb mixing. Late first phrase should have caught up. Restart should dip again.
    c1 = early_db < -8
    c2 = (eF_late > eF_early * 8)  # ramped up a lot during the first phrase
    c3 = re_db < -8               # second phrase starts quiet again
    c4 = eF_re_late > eF_re * 8   # and ramps up again
    ok &= c1 and c2 and c3 and c4
    print('  swell + retrigger: early %+0.1f dB vs fade0 (%s), first-phrase ramp x%.1f (%s),'
          % (early_db, 'ok' if c1 else 'FAIL', eF_late / max(eF_early, 1e-30), 'ok' if c2 else 'FAIL'))
    print('                      2nd onset %+0.1f dB vs fade0 (%s), 2nd-phrase ramp x%.1f (%s)'
          % (re_db, 'ok' if c3 else 'FAIL', eF_re_late / max(eF_re, 1e-30), 'ok' if c4 else 'FAIL'))

    # ---- continuous input does not retrigger ----
    xc = _tone(6.0, f0, 0.45, sr)
    yc, _ = run('rp', xc, slF, sr=sr, block=64, f64=True)
    eA = win(yc, 2.4); eB = win(yc, 3.8); eC = win(yc, 5.2)
    # no dip after the fade has finished: later windows within 6 dB of the 2.4 s window
    dAB = abs(db(eB, eA)); dAC = abs(db(eC, eA))
    c5 = np.isfinite(yc).all() and dAB < 6 and dAC < 6 and eA > 0
    ok &= c5
    print('  continuous no retrigger: +12 energy at 2.4/3.8/5.2 s  rel %+0.1f / %+0.1f dB (%s)'
          % (db(eB, eA), db(eC, eA), 'ok' if c5 else 'FAIL'))

    # ---- a short gap (100 ms << 350 ms) does not retrigger ----
    xs = np.zeros((int(4.0 * sr), 2), np.float32)
    xs[:int(1.8 * sr)] = _tone(1.8, f0, 0.45, sr)
    xs[int(1.9 * sr):int(3.7 * sr)] = _tone(1.8, f0, 0.45, sr)
    ys, _ = run('rp', xs, slF, sr=sr, block=64, f64=True)
    e_before = win(ys, 1.50)          # already well into the 2 s fade
    e_after = win(ys, 1.90 + 0.08)    # just after the short gap
    # a real retrigger would drop this by tens of dB; allow a small dip from the hole in the dry send
    dip = db(e_after, e_before)
    c6 = dip > -8
    ok &= c6
    print('  short 100 ms gap does not retrigger: %+0.1f dB just after gap vs before (%s)'
          % (dip, 'ok' if c6 else 'FAIL'))

    # ---- stability with fade-in active (max shimmer + fade + hold toggle) ----
    xn = noise(8, 0.8)
    ss = {'sv_sha': 100, 'sv_fb': 256, 'sv_wet': 256, 'sv_dry': 256, 'sv_mdep': 50, 'sv_shi': 2,
          'sv_shfade': 3000, 'sv_duck': 40, 'sv_room': 64}
    y, _ = run('rp', xn, ss, changes=[(4 * SR, 'sv_hold', 1), (6 * SR, 'sv_hold', 0)], f64=True)
    c7 = np.isfinite(y).all() and np.abs(y).max() < 20
    ok &= c7
    print('  stability fade 3 s + max shimmer + hold toggle: finite=%s peak=%.2f (%s)'
          % (np.isfinite(y).all(), np.abs(y).max(), 'ok' if c7 else 'FAIL'))
    return ok

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('identity', 'all'): print('bit-identity:'); print('  ALL OK' if identity() else '  FAILED')
    if w in ('stab', 'all'): print('stability:'); print('  ALL OK' if stab() else '  FAILED')
    if w in ('shim', 'all'): print('shimmer audibility:'); print('  ALL OK' if shim() else '  FAILED')
    if w in ('fade', 'all'): print('shimmer fade-in:'); print('  ALL OK' if fade() else '  FAILED')
    if w in ('cpu', 'all'): print('cpu:'); cpu()
