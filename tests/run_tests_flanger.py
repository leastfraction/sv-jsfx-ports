#!/usr/bin/env python3
"""SunVox Flanger port: bit-exact comparison of SunVox/SunVox_Flanger.jsfx (offline WDL EEL2 runner) with the OFFICIAL prebuilt
sunvox.so (ref/official/svofficial_flanger) and, when built, the IEEE-strict build of the unmodified psynths_flanger.cpp
(ref/svref_flanger_strict, build with ref/build_flanger.sh).
All controller changes are events at block-aligned times t >= 0 (as controller events in SunVox: the official module also
applies its start values that way), so every renderer starts from the same state.
usage: python3 tests/run_tests_flanger.py [--quick]    -> tests/results_Flanger.md / .csv"""
import os, sys, re, subprocess, tempfile
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
JR = os.path.join(T, 'eel/jsfx_run'); OFF = os.path.join(R, 'ref/official/svofficial_flanger'); STRICT = os.path.join(R, 'ref/svref_flanger_strict')
W = tempfile.mkdtemp(prefix='flt_')
PREP = os.path.join(W, 'prep')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_Flanger.jsfx'), PREP], stdout=subprocess.DEVNULL)
VAR = ['sv_dry', 'sv_wet', 'sv_fb', 'sv_delay', 'sv_resp', 'sv_lfof', 'sv_lfoa', 'sv_lfow', 'sv_lfop', 'sv_lfou']   # SunVox controller index -> slider var
rng = np.random.default_rng(11)
def noise(n, a=0.5): return rng.uniform(-a, a, (n, 2)).astype(np.float32)
def tone(n, sr):
    q = np.arange(n) / sr; y = (0.4 * np.sin(2 * np.pi * 220 * q) + 0.2 * np.sin(2 * np.pi * 1330 * q)).astype(np.float32)
    return np.stack([y, 0.8 * y[::-1] if False else np.roll(y, 7)], 1)
def burst(n, sr):
    x = np.zeros((n, 2), np.float32); x[:int(0.25 * sr)] = noise(int(0.25 * sr)); return x
def render(kind, x, sr, ctls, notes=(), bpm=None, tpl=None, block=64, host_tempo=None):
    """ctls: [(t, index, value)] ; notes: [(t_on, t_off)] ; bpm/tpl: SunVox song speed (manual Tempo slider in the JSFX)"""
    n = len(x); ip = os.path.join(W, 'in.f32'); op = os.path.join(W, kind + '.f32'); sp = os.path.join(W, kind + '.spec')
    x.astype(np.float32).tofile(ip)
    if kind == 'js':
        L = ['srate %d' % sr, 'frames %d' % n, 'block %d' % block, 'input ' + ip, 'output ' + op]
        if host_tempo: L.append('tempo %s' % host_tempo)
        L += ['slider %d %s %d' % (t, VAR[i], v) for t, i, v in ctls]
        if bpm and bpm > 0: L += ['slider 0 sv_bpm %d' % bpm, 'slider 0 sv_tpl %d' % tpl]
        if bpm and bpm < 0: L += ['tempo %d' % -bpm, 'slider 0 sv_tpl %d' % tpl]      # host tempo (REAPER), sv_bpm stays 0
        for k, (a, b) in enumerate(notes): L += ['midi %d 144 %d 100' % (a, 60 + k), 'midi %d 128 %d 0' % (b, 60 + k)]
        open(sp, 'w').write('\n'.join(L) + '\n')
        r = subprocess.run([JR, PREP, sp], capture_output=True, text=True); assert r.returncode == 0, r.stderr
        rt = float(re.search(r'\(([\d.]+)x realtime', r.stderr).group(1))
    else:
        L = ['module flanger', 'srate %d' % sr, 'frames %d' % n, 'block %d' % block, 'input ' + ip, 'output ' + op]
        L += ['ctl %d %d %d' % c for c in ctls]
        if bpm: L.append('speed %d %d' % (abs(bpm), tpl))
        for k, (a, b) in enumerate(notes): L += ['on %d %d 7680 128' % (a, k), 'off %d %d' % (b, k)]
        open(sp, 'w').write('\n'.join(L) + '\n')
        exe, cwd = (OFF, os.path.join(R, 'ref/official')) if kind == 'off' else (STRICT, W)
        r = subprocess.run([exe, sp], capture_output=True, text=True, cwd=cwd); assert r.returncode == 0, r.stderr
        rt = 0
    return np.fromfile(op, np.float32).reshape(-1, 2), rt
D = dict(dry=256, wet=128, fb=128, delay=200, resp=2, lfof=8, lfoa=32, lfow=0, lfop=0, lfou=0)
def cfg(**k):
    d = dict(D); d.update(k); names = ['dry', 'wet', 'fb', 'delay', 'resp', 'lfof', 'lfoa', 'lfow', 'lfop', 'lfou']
    # the unit is sent BEFORE the phase: SunVox converts the phase with the unit that is current when the event arrives
    return [(0, names.index(n), d[n]) for n in ['dry', 'wet', 'fb', 'delay', 'resp', 'lfof', 'lfoa', 'lfow', 'lfou', 'lfop']]
# [name, sr, frames, input kind, ctls, notes, bpm, tpl, block]
CASES = []
def add(name, ctls, sr=44100, sec=2.0, inp='noise', notes=(), bpm=None, tpl=None, block=64): CASES.append((name, sr, int(sec * sr), inp, ctls, notes, bpm, tpl, block))
add('defaults', cfg())
add('defaults, tone, block 256', cfg(), inp='tone', block=256)
for u, f in ((0, 1), (0, 64), (0, 512), (1, 1), (1, 97), (1, 500), (2, 1), (2, 5), (2, 200), (2, 512), (1, 0), (3, 1), (3, 3), (3, 64)):
    add('unit %d freq %d' % (u, f), cfg(lfou=u, lfof=f, lfoa=100), sec=2.5 if u != 1 or f > 5 else 2.5)
for u in (4, 5, 6):
    for f in (1, 2, 5, 32):
        add('unit %d freq %d (bpm 125, tpl 6)' % (u, f), cfg(lfou=u, lfof=f, lfoa=120), sec=3.0)
for bpm, tpl in ((60, 3), (140, 6), (200, 12), (90, 31), (300, 1)):
    for u, f in ((3, 2), (4, 1), (5, 3), (6, 2)):
        add('tempo %d/%d unit %d freq %d' % (bpm, tpl, u, f), cfg(lfou=u, lfof=f, lfoa=90), bpm=bpm, tpl=tpl, sec=2.5)
for bpm, tpl, u, f in ((-100, 6, 3, 2), (-175, 4, 4, 1), (-83, 9, 5, 2), (-240, 6, 6, 3)):
    add('host tempo %d, tpl %d, unit %d freq %d' % (-bpm, tpl, u, f), cfg(lfou=u, lfof=f, lfoa=90), bpm=bpm, tpl=tpl, sec=2.5)
add('waveform sin', cfg(lfow=1, lfof=20, lfoa=60), sec=2.5)
add('waveform sin, big amp', cfg(lfow=1, lfof=30, lfoa=256, delay=500), sec=2.5)
add('hsin, amp 256, delay 8', cfg(lfoa=256, delay=8, lfof=40), sec=2.5)
add('hsin, amp 256, delay 1000', cfg(lfoa=256, delay=1000, lfof=40), sec=2.5)
for ph in (0, 64, 128, 200, 256): add('phase %d (unit 0)' % ph, cfg(lfop=ph, lfof=1, lfoa=150))
add('phase 77 unit ms', cfg(lfou=1, lfop=77, lfof=1000 // 4, lfoa=120), sec=2.0)
add('dry 0 wet 256 fb 256', cfg(dry=0, wet=256, fb=256, lfoa=80), sec=2.0)
add('dry 256 wet 256 fb 200', cfg(dry=256, wet=256, fb=200, delay=900), sec=2.0)
add('dry 100 wet 0 fb 0', cfg(dry=100, wet=0, fb=0))
add('fb 256, silent tail', cfg(fb=256, wet=200, lfoa=40), inp='burst', sec=3.0)
add('fb 150, silent tail (decays)', cfg(fb=150, wet=256, dry=0), inp='burst', sec=4.0)
for r in (0, 1, 7, 64, 256): add('response %d, delay target moves' % r, cfg(resp=r, lfoa=200, lfof=60) + [(22016, 3, 700), (44032, 3, 60)], sec=2.5)
add('response 1, delay 1000 -> 8', cfg(resp=1, lfoa=0) + [(8192, 3, 1000), (50048, 3, 8)], sec=2.5)
add('mid-run changes of everything', cfg() + [(11008, 5, 40), (11008, 6, 150), (22016, 9, 3), (22016, 8, 90), (33024, 7, 1), (44032, 9, 1), (44032, 5, 7), (55040, 9, 5), (55040, 5, 3), (66048, 9, 0),
                                              (66048, 1, 255), (66048, 2, 60), (66048, 4, 140), (77056, 9, 2), (77056, 5, 20), (77056, 8, 256)], sec=2.5)
add('unit changes mid-run (tick units)', cfg(lfof=3, lfoa=100) + [(14080, 9, 3), (28160, 9, 4), (42240, 9, 5), (56320, 9, 6), (70400, 9, 1), (84480, 9, 0)], sec=2.5, bpm=110, tpl=5)
add('phase set while running (unit 2)', cfg(lfou=2, lfof=3, lfoa=100) + [(30080, 8, 50), (60032, 8, 200)], sec=2.0)
for sr in (22050, 32000, 48000, 88200, 96000, 192000):
    add('sample rate %d, defaults' % sr, cfg(lfof=20), sr=sr, sec=1.5)
    add('sample rate %d, unit line, resp 30' % sr, cfg(lfou=4, lfof=1, resp=30, lfoa=180, fb=200), sr=sr, sec=2.0, bpm=150, tpl=6)
add('note-on restarts the LFO (phase 0)', cfg(lfof=4, lfoa=150), notes=[(20032, 20032 + 8000), (48064, 48064 + 4000)], sec=2.0)
add('note-on restarts the LFO (phase 100, unit ms)', cfg(lfou=1, lfof=700, lfop=100, lfoa=150), notes=[(14080, 30000), (56128, 70000)], sec=2.0)
add('note-on with tick unit (phase set after the speed change)', cfg(lfou=5, lfof=2, lfoa=150) + [(4096, 8, 40)], notes=[(30080, 60000)], sec=2.0, bpm=133, tpl=7)
add('random mix 1', cfg(dry=180, wet=200, fb=230, delay=333, resp=9, lfof=77, lfoa=111, lfow=1, lfop=19, lfou=2), inp='tone')
add('random mix 2', cfg(dry=20, wet=250, fb=20, delay=777, resp=200, lfof=300, lfoa=222, lfow=0, lfop=250, lfou=0), inp='tone')
def main():
    global CASES
    if '--quick' in sys.argv: CASES = CASES[:8] + CASES[-6:]
    rows = []; nok = 0; ntot = 0; nlow = 0; nlow_ok = 0; nstr = 0; nstr_ok = 0; rts = []
    for name, sr, n, inp, ctls, notes, bpm, tpl, block in CASES:
        x = noise(n) if inp == 'noise' else tone(n, sr) if inp == 'tone' else burst(n, sr)
        low = sr < 44100      # the official library renders rates below 44.1 kHz at 44.1 kHz (see NOTES.md): compare with the strict build of the source only
        j, rt = render('js', x, sr, ctls, notes, bpm, tpl, block); rts.append(rt)
        r = render('ref', x, sr, ctls, notes, bpm, tpl, block)[0] if os.path.exists(STRICT) else None
        if low:
            same = r is not None and np.array_equal(r, j); o = r; nlow += 1; nlow_ok += same
        else:
            o, _ = render('off', x, sr, ctls, notes, bpm, tpl, block); same = np.array_equal(o, j); ntot += 1; nok += same
            if r is not None: nstr += 1; nstr_ok += np.array_equal(r, j)
        md = float(np.abs(o.astype(np.float64) - j).max()); nd = int((o != j).sum())
        tag = 'strict build only (official lib runs <44.1k as 44.1k)' if low else ''
        print('%-60s %s  %s' % (name, 'BIT-IDENTICAL' if same else 'DIFFERENT (max %.3g, %d samples)' % (md, nd), tag))
        rows.append((name + (' [strict build]' if low else ''), sr, n, same, md, nd, float(np.abs(o).max())))
    # JSFX-only checks: block-size independence, MIDI pass-through
    xx = noise(60000); cc = cfg(lfou=4, lfof=1, lfoa=150, fb=180, resp=20)
    ref_out = render('js', xx, 44100, cc, bpm=130, tpl=6, block=64)[0]
    bs_ok = all(np.array_equal(ref_out, render('js', xx, 44100, cc, bpm=130, tpl=6, block=b)[0]) for b in (1, 17, 509, 1024))
    print('block-size independence (1 / 17 / 64 / 509 / 1024): %s' % ('identical' if bs_ok else 'DIFFERENT'))
    spm = os.path.join(W, 'midi.spec'); open(spm, 'w').write('\n'.join(['srate 44100', 'frames 20000', 'block 64', 'input ' + os.path.join(W, 'in.f32'), 'output ' + os.path.join(W, 'midi.f32'),
                    'midi 100 144 60 100', 'midi 5000 128 60 0', 'midi 7000 176 1 64', 'midi 9000 224 0 64']) + '\n')
    mr = subprocess.run([JR, PREP, spm], capture_output=True, text=True); mp = re.search(r'midisend=(\d+)', mr.stderr)
    mp_ok = bool(mp) and int(mp.group(1)) == 4
    print('MIDI pass-through: %s of 4 events re-sent' % (mp.group(1) if mp else '?'))
    # fast mode vs exact (precision slider): expect ~1e-6
    x = noise(88200); o, _ = render('off', x, 44100, cfg(lfoa=100, fb=200))
    sp = os.path.join(W, 'fast.spec'); ip = os.path.join(W, 'in.f32'); x.tofile(ip)
    open(sp, 'w').write('\n'.join(['srate 44100', 'frames 88200', 'block 64', 'input ' + ip, 'output ' + os.path.join(W, 'fast.f32'), 'slider 0 sv_prec 1'] + ['slider %d %s %d' % (t, VAR[i], v) for t, i, v in cfg(lfoa=100, fb=200)]) + '\n')
    subprocess.run([JR, PREP, sp], capture_output=True, text=True, check=True)
    f = np.fromfile(os.path.join(W, 'fast.f32'), np.float32).reshape(-1, 2); fd = float(np.abs(o.astype(np.float64) - f).max())
    print('fast (double) mode vs official: max abs diff %.3g (expected ~1e-6)' % fd)
    print('\nRESULT: %d / %d cases bit-identical to the official sunvox.so (+ %d / %d at rates < 44.1 kHz vs the strict build of the source; the strict build agrees with the JSFX in %d / %d of the official cases too); fast mode max diff %.2g; block-size independence %s; MIDI pass-through %s; interpreter speed %.1fx - %.1fx realtime' % (
        nok, ntot, nlow_ok, nlow, nstr_ok, nstr, fd, 'OK' if bs_ok else 'FAILED', 'OK' if mp_ok else 'FAILED', min(rts), max(rts)))
    tot = ntot + nlow; nok += nlow_ok
    extra_ok = bs_ok and mp_ok
    with open(os.path.join(T, 'results_Flanger.csv'), 'w') as fo:
        fo.write('case,srate,frames,identical,max_abs_diff,n_diff,peak\n')
        for r in rows: fo.write('"%s",%d,%d,%d,%.3g,%d,%.4f\n' % (r[0], r[1], r[2], int(r[3]), r[4], r[5], r[6]))
    with open(os.path.join(T, 'results_Flanger.md'), 'w') as fo:
        fo.write('# SunVox Flanger port vs official sunvox.so\n\n%d / %d cases bit-identical (float32 outputs compared with np.array_equal): %d / %d against the official sunvox.so, %d / %d (rows marked [strict build]) against the strict IEEE build of the unmodified source, because the official library renders rates below 44.1 kHz at 44.1 kHz.\n\n| case | srate | frames | result | max abs diff | differing samples | peak |\n|---|---|---|---|---|---|---|\n' % (nok, tot, nok - nlow_ok, ntot, nlow_ok, nlow))
        for r in rows: fo.write('| %s | %d | %d | %s | %.3g | %d | %.3f |\n' % (r[0], r[1], r[2], 'identical' if r[3] else 'DIFFERENT', r[4], r[5], r[6]))
        fo.write('\nfast (double) mode vs official: max abs diff %.3g\n' % fd)
    sys.exit(0 if nok == tot and extra_ok else 1)
if __name__ == '__main__': main()
