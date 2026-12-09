#!/usr/bin/env python3
"""FMX click / pop detector: Jason's DX-epiano patch (algorithm 5), realistic MIDI (chords, repeated notes, >16 overlapping
voices, fast same-note retriggers), REAPER-like block sizes, 44.1 / 48 kHz. Flags samples whose 2nd difference is far above the
local level and logs time + the nearest MIDI event + voice-count estimate.
usage: python3 tests/click_test_fmx.py [jsfx] [--extra 'slider -1 x v' ...]"""
import os, sys, subprocess, numpy as np, re
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work_click'); os.makedirs(W, exist_ok=True)
JS = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.join(R, 'SunVox/SunVox_FMX.jsfx')
EXTRA = [a for a in sys.argv[2:] if a.startswith('slider')]
PREP = os.path.join(W, 'prep_' + os.path.basename(JS).replace('.', '_'))
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), JS, PREP], stdout=subprocess.DEVNULL)
G = dict(sv_vol=2288, sv_pan_ui=0, sv_srate=5, sv_poly=16, sv_stereo=0, sv_in2op=0, sv_capture=0, sv_smooth=2, sv_nfilter=32768, sv_envgain=2000, sv_prec=2, sv_bendrange=2)
ENV = {1: (1776, 1, 330, 2000, 400, 0, 2, 1, 1, 0, 12, 0, 89), 2: (16384, 1, 9310, 0, 193, 0, 2, 1, 1, 0, 37, 0, 56),
       3: (22000, 1, 10000, 0, 959, 0, 2, 2, 1, 0, 15, 12, 88), 4: (16384, 1, 7953, 0, 689, 0, 1, 2, 1, 0, 19, 0, 56),
       5: (16384, 1, 7953, 0, 689, 0, 1, 2, 1, 0, 19, 0, 0), 6: (858, 1, 10000, 0, 959, 0, 2, 2, 0, 0, 20, 0, 88)}
EN = ['vol', 'a', 'd', 's', 'r', 'ac', 'dc', 'rc', 'sus', 'ped', 'escl', 'vscl', 'vel']
FMUL = {1: 14000, 2: 1002, 3: 1002, 4: 1000, 5: 1005, 6: 995}; OUT = {1: 32, 2: 1, 3: 8, 4: 1, 5: 2}
def patch():
    l = ['slider -1 %s %d' % kv for kv in G.items()]
    for o in range(1, 7):
        l += ['slider -1 o%d_%s %d' % (o, n, v) for n, v in zip(EN, ENV[o])]
        l += ['slider -1 o%d_wave 6' % o, 'slider -1 o%d_fmul %d' % (o, FMUL[o]), 'slider -1 o%d_fb %d' % (o, 649 if o == 6 else 0)]
        if o < 6: l.append('slider -1 o%d_out %d' % (o, OUT[o]))
    return l + EXTRA
def midi(sr, secs=60, seed=1):
    rng = np.random.default_rng(seed); ev = []; t = 0.0
    while t < secs - 2:
        kind = rng.choice(['chord', 'chord', 'run', 'repeat', 'cluster'])
        if kind == 'chord':
            root = int(rng.integers(45, 66)); notes = [root + x for x in (0, 4, 7, 11, 14)[:int(rng.integers(3, 6))]]
            dur = rng.uniform(0.3, 3.0)
            for n in notes:
                v = int(rng.integers(50, 120)); ev += [(t + rng.uniform(0, 0.02), 0x90, n, v), (t + dur + rng.uniform(0, 0.05), 0x80, n, 0)]
            t += rng.uniform(0.25, 1.2)
        elif kind == 'run':
            for i in range(int(rng.integers(6, 16))):
                n = int(rng.integers(55, 85)); ev += [(t, 0x90, n, int(rng.integers(40, 127))), (t + rng.uniform(0.1, 1.5), 0x80, n, 0)]; t += rng.uniform(0.06, 0.18)
        elif kind == 'repeat':
            n = int(rng.integers(50, 80))
            for i in range(int(rng.integers(4, 12))):
                ev += [(t, 0x90, n, int(rng.integers(60, 127)))]; t += rng.uniform(0.04, 0.15); ev += [(t - 0.01, 0x80, n, 0)]
        else:
            for i in range(24):
                n = 36 + int(rng.integers(0, 60)); ev += [(t, 0x90, n, int(rng.integers(40, 127))), (t + rng.uniform(1, 4), 0x80, n, 0)]; t += 0.03
    ev = sorted((int(a * sr), b, c, d) for a, b, c, d in ev if a < secs - 0.5)
    return ev
def render(sr, block, ev, frames, tag):
    sp = os.path.join(W, tag + '.spec'); out = os.path.join(W, tag + '.f32')
    l = ['srate %d' % sr, 'frames %d' % frames, 'block %d' % block, 'output ' + out] + patch()
    l += ['midi %d %d %d %d' % e for e in ev]
    open(sp, 'w').write('\n'.join(l) + '\n')
    subprocess.run([os.path.join(T, 'eel/jsfx_run'), PREP, sp], check=True, capture_output=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2)[:, 0].astype(np.float64); os.remove(out); return x
def clicks(x, sr):
    d = np.abs(np.diff(x, 2))
    k = 128; pad = np.pad(d, k, mode='edge')
    from numpy.lib.stride_tricks import sliding_window_view
    loc = np.percentile(sliding_window_view(pad, 2 * k + 1)[:len(d)], 90, axis=1) if len(d) < 0 else None
    # robust local level: 95th percentile of |d2| in 256-sample blocks around n (fast: block-wise)
    B = 256; nb = len(d) // B; lv = np.array([np.percentile(d[i * B:(i + 1) * B], 95) for i in range(nb)])
    lvs = np.maximum(np.maximum(lv, np.roll(lv, 1)), np.roll(lv, -1))
    hits = []
    for i in range(1, nb - 1):
        j = i * B + int(np.argmax(d[i * B:(i + 1) * B]))
        if d[j] > 6 * lvs[i] and d[j] > 2e-3: hits.append((j + 1, d[j], lvs[i]))
    return hits
if __name__ == '__main__':
    tot = 0
    for sr, block in ((44100, 128), (44100, 512), (48000, 256), (48000, 1024)):
        ev = midi(sr); frames = 60 * sr
        x = render(sr, block, ev, frames, 'r%d_%d' % (sr, block))
        h = clicks(x, sr); tot += len(h)
        ons = np.array([e[0] for e in ev])
        print('%d Hz block %d: peak %.3f, %d clicks' % (sr, block, np.abs(x).max(), len(h)))
        for (n, dv, lv) in h[:12]:
            k = np.searchsorted(ons, n); near = min([e for e in ev], key=lambda e: abs(e[0] - n))
            act = sum(1 for e in ev if e[0] <= n and e[1] == 0x90) - sum(1 for e in ev if e[0] <= n and e[1] == 0x80)
            print('   t=%.4f s  jump %.4f (local %.4f)  held keys %d  nearest event %+d smp: %s' % (n / sr, dv, lv, act, near[0] - n, near[1:]))
    print('TOTAL clicks', tot)
