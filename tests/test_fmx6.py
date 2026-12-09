#!/usr/bin/env python3
"""FMX 6-operator sanity tests (no SunVox reference exists for 6 operators): all 32 DX-style algorithms render finite, sensible
levels; operator 1 takes part in every algorithm; routing is honoured (additive alg 32 = 6 partials); feedback on the
algorithm's feedback op is audible; CPU of a 6-op patch vs the default 2-op patch and vs the last 5-op build.
usage: python3 tests/test_fmx6.py [--cpu]"""
import os, re, subprocess, sys
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_fmx6'); os.makedirs(W, exist_ok=True)
RUN = os.path.join(T, 'eel/jsfx_run'); JS = os.path.join(R, 'SunVox/SunVox_FMX.jsfx')
def prep(src, name):
    d = os.path.join(W, name); subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), src, d], stdout=subprocess.DEVNULL); return d
PREP = prep(JS, 'prep')
SRC = open(JS).read()
ALGM = {int(i): int(v) for i, v in re.findall(r'ALGM\[(\d+)\]=(\d+);', SRC)}; ALGF = {int(i): int(v) for i, v in re.findall(r'ALGF\[(\d+)\]=(\d+);', SRC)}
fails = []; npass = 0
def check(name, cond, info=''):
    global npass
    if cond: npass += 1; print('PASS', name)
    else: fails.append(name); print('FAIL', name, info)
cnt = [0]
def run(lines, frames=44100, prepdir=None, rt=False):
    cnt[0] += 1; sp = os.path.join(W, 't%d.spec' % cnt[0]); out = os.path.join(W, 't%d.f32' % cnt[0])
    open(sp, 'w').write('\n'.join(['srate 44100', 'frames %d' % frames, 'block 256', 'output ' + out] + lines) + '\n')
    r = subprocess.run([RUN, prepdir or PREP, sp], check=True, capture_output=True, text=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64); os.remove(out)
    if rt: return x, float(re.search(r'\(([\d.]+)x realtime', r.stderr).group(1))
    return x
def alg(a, fb=0):
    l = ['slider -1 o%d_out %d' % (i + 1, ALGM[(a - 1) * 8 + i]) for i in range(5)]
    if fb: l.append('slider -1 o%d_fb %d' % (ALGF[a - 1], fb))
    return l
MEL = ['midi 0 144 57 110', 'midi 6000 144 64 90', 'midi 12000 144 69 100', 'midi 30000 128 57 0', 'midi 30000 128 64 0', 'midi 30000 128 69 0']
PATCH = ['slider -1 sv_poly 8'] + ['slider -1 o%d_vol 14000' % o for o in range(1, 7)] + \
        ['slider -1 o%d_fmul %d' % (o, m) for o, m in zip(range(1, 7), (3000, 2000, 1000, 1000, 2000, 1000))] + \
        ['slider -1 o%d_sus 1' % o for o in range(1, 7)]
for prec in (2, 1):
    peaks = []; bad = []; same = []
    for a in range(1, 33):
        x = run(PATCH + alg(a, 4000) + ['slider -1 sv_prec %d' % prec] + MEL)
        y = run(PATCH + alg(a, 4000) + ['slider -1 o1_vol 0', 'slider -1 sv_prec %d' % prec] + MEL)
        pk = np.abs(x).max(); peaks.append(pk)
        ncar = 1 + sum(ALGM[(a - 1) * 8 + i] & 1 for i in range(5))
        if not np.isfinite(x).all() or not (0.05 < pk < 0.5 * 3 * ncar): bad.append((a, round(pk, 3), ncar))
        if np.array_equal(x, y): same.append(a)
    check('precision %d: all 32 algorithms finite, peak within (0.05, 1.5 x carriers): peaks %.2f .. %.2f' % (prec, min(peaks), max(peaks)), not bad, str(bad))
    check('precision %d: operator 1 (DX op 6) changes the sound in every algorithm (it is used by all of them)' % prec, not same, str(same))
# alg 32 (6 carriers) with fmul 1..6: 6 harmonics of 220 Hz, each about equally strong
x = run(['slider -1 o%d_vol 8000' % o for o in range(1, 7)] + ['slider -1 o%d_fmul %d' % (o, 1000 * o) for o in range(1, 7)] +
        ['slider -1 o%d_sus 1' % o for o in range(1, 7)] + alg(32) + ['midi 0 144 57 100'])[:, 0]
seg = x[8000:40000] * np.hanning(32000); sp = np.abs(np.fft.rfft(seg)); f = np.fft.rfftfreq(32000, 1 / 44100)
k = np.argmax(sp[(f > 100) & (f < 1000)]) ; f0 = f[(f > 100) & (f < 1000)][k]
amps = [sp[np.argmin(abs(f - f0 * h))] for h in range(1, 7)]
check('DX algorithm 32 (all carriers), freq mul x1..x6: 6 harmonics of %.1f Hz within 1.5 dB (wavetable interpolation droops slightly at the top) (levels %s dB)' % (f0, ' '.join('%.1f' % (20 * np.log10(a / amps[0])) for a in amps)),
      max(abs(20 * np.log10(a / amps[0])) for a in amps) < 1.5)
# routing honoured: alg 1 with only op 1 sounding into op 2 (mod chain 1->2->3->4->out): muting op 2 silences op 1's contribution
x1 = run(PATCH + alg(1) + MEL); x2 = run(PATCH + alg(1) + ['slider -1 o4_vol 0'] + MEL)
y2 = run(PATCH + alg(1) + ['slider -1 o4_vol 0', 'slider -1 o1_vol 0', 'slider -1 o2_vol 0', 'slider -1 o3_vol 0'] + MEL)
check('DX algorithm 1: with carrier op 4 muted, ops 1..3 (its modulator stack) no longer reach the output', np.array_equal(x2, y2) and not np.array_equal(x1, x2))
# feedback goes to the algorithm's feedback operator: alg 1 fb on op 1 changes the sound; on the not-routed... fb=0 means bit-equal to no fb
a0 = run(PATCH + alg(1) + MEL); a1 = run(PATCH + alg(1, 12000) + MEL)
check('feedback on the algorithm 1 feedback op (op 1) changes the sound', not np.array_equal(a0, a1) and np.isfinite(a1).all())
# op 6 only (everything else off) = a plain sine at full volume, like SunVox's op 5 alone
s6 = run(['slider -1 o5_out 0', 'slider -1 o6_sus 1', 'midi 0 144 57 127'])[:, 0]
check('op 6 alone: clean sine, peak %.3f' % np.abs(s6).max(), 0.3 < np.abs(s6).max() <= 1.0)
if '--cpu' in sys.argv:
    PB = prep(os.path.join(T, 'baseline_fmx_v2/SunVox_FMX_v2.jsfx'), 'prep_v2')
    dense = []
    for i in range(40): dense += ['midi %d 144 %d %d' % (i * 700, 40 + (i * 7) % 50, 30 + (i * 13) % 97), 'midi %d 128 %d 0' % (i * 700 + 9000, 40 + (i * 7) % 50)]
    base = ['slider -1 sv_poly 16', 'slider -1 sv_stereo 1']
    def best(l, pd=None): return max(run(l, prepdir=pd, rt=True)[1] for _ in range(3))
    for prec in (2, 1):
        P = base + ['slider -1 sv_prec %d' % prec]
        r_def = best(P + dense); r_v2 = best(P + dense, PB)
        r6 = best(P + PATCH[1:] + alg(1, 4000) + dense)
        r5 = best(P + PATCH[1:] + alg(1, 4000) + ['slider -1 o1_out 0'] + dense)   # op 1 off = 5 ops sounding
        print('CPU prec %d (offline interpreter, x realtime, best of 3, dense 16-voice stereo): default 2-op %.2f (5-op build %.2f); 5 ops sounding %.2f; 6 ops sounding %.2f -> 6/5 cost ratio %.2f'
              % (prec, r_def, r_v2, r5, r6, r5 / r6))
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
