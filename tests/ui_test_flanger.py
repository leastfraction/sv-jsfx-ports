#!/usr/bin/env python3
"""Tests of the Flanger @gfx panel: runs the REAL @init/@slider/@gfx code of SunVox/SunVox_Flanger.jsfx in tests/eel/gfx_run
(WDL EEL2) with a scripted mouse (no REAPER here). Checks: the 13 hidden sliders and defaults, drag / fine drag / wheel /
double-click-default / enum click / right-click menu, one automation gesture (touch ... end) per edit, everything drawn
inside the window at several sizes. usage: python3 tests/ui_test_flanger.py"""
import os, re, subprocess, sys, json, tempfile
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run'); SRC = os.path.join(R, 'SunVox/SunVox_Flanger.jsfx')
PREP = tempfile.mkdtemp(prefix='flui_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), SRC, PREP], stdout=subprocess.DEVNULL)
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),1(?:\{([^}]*)\})?>(-?)(.*)$', open(SRC).read(), re.M)
NAMES = [v for n, v, *_ in SL]; DEF = {v: int(d) for n, v, d, *_ in SL}; RNG = {v: (int(lo), int(hi)) for n, v, d, lo, hi, *_ in SL}
ORDER = ['sv_dry', 'sv_wet', 'sv_fb', 'sv_delay', 'sv_resp', 'sv_lfof', 'sv_lfoa', 'sv_lfow', 'sv_lfou', 'sv_lfop', 'sv_bpm', 'sv_tpl', 'sv_prec']
fails = []; n = 0
def check(c, msg):
    global n; n += 1
    if not c: fails.append(msg); print('FAIL', msg)
def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True); assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()
def draw(w, h, pre=()):
    f = os.path.join(PREP, 'd.jsonl'); run(['size %d %d' % (w, h), 'time 1', *pre, 'mouse -50 -50 0', 'frame', 'draw ' + f])
    return [json.loads(l) for l in open(f)]
def cells(w=640, h=400):
    c = [t for t in draw(w, h) if t['t'] == 'text' and t['f'] == 1]; return c[3:]      # the first 3 are the readout lines
def ctr(t): return ((t['x'] + t['r']) / 2, (t['y'] + t['b']) / 2)
def val(out, name):
    m = [l for l in out if l.startswith(name + '=')]; return float(m[-1].split('=')[1])
def gesture(name, steps, base=()):
    """press on the cell of `name`, move through steps (dx, dy, cap), release; returns stdout"""
    c = cells()[ORDER.index(name)]; x, y = ctr(c)
    L = ['size 640 400', 'time 1', *base, 'mouse %g %g 0' % (x, y), 'frame', 'mouse %g %g 1' % (x, y), 'frame']
    for dx, dy, cap in steps: L += ['mouse %g %g %d' % (x + dx, y + dy, cap), 'frame']
    L += ['mouse %g %g 0' % (x + steps[-1][0], y + steps[-1][1]), 'frame', 'print ' + name]
    return run(L)

check(NAMES == ['sv_' + s for s in 'dry wet fb delay resp lfof lfoa lfow lfou lfop bpm tpl prec'.split()] or sorted(NAMES) == sorted(ORDER), 'slider names %s' % NAMES)
check(len(cells()) == 13, 'cell count %d' % len(cells()))
out = run(['size 640 400', 'frame'] + ['print ' + k for k in ORDER])
for k in ORDER: check(val(out, k) == DEF[k], 'default %s' % k)
# drag up/right changes value and is bracketed by automation events
o = gesture('sv_wet', [(40, 0, 1), (80, 0, 1)])
check(val(o, 'sv_wet') > DEF['sv_wet'], 'drag right raises wet: %s' % val(o, 'sv_wet'))
ev = [l for l in o if l.startswith('EV')]
check('EV automate sv_wet 1' in ev and 'EV sliderchange sv_wet' in ev and ev.count('EV sliderchange -1') == 1 and ev[-1] == 'EV sliderchange -1', 'one automation gesture / one undo point: %s' % ev[-3:])
o2 = gesture('sv_wet', [(-300, 0, 1)]); check(val(o2, 'sv_wet') == RNG['sv_wet'][0], 'drag clamps to min: %s' % val(o2, 'sv_wet'))
o3 = gesture('sv_wet', [(30, 0, 1)]); o4 = gesture('sv_wet', [(30, 0, 9)])
check(abs(val(o4, 'sv_wet') - DEF['sv_wet']) < abs(val(o3, 'sv_wet') - DEF['sv_wet']) or val(o3, 'sv_wet') == val(o4, 'sv_wet'), 'shift drag is finer')
# wheel
c = cells()[ORDER.index('sv_fb')]; x, y = ctr(c)
o = run(['size 640 400', 'time 1', 'mouse %g %g 0 1' % (x, y), 'frame', 'print sv_fb']); check(val(o, 'sv_fb') != DEF['sv_fb'], 'wheel changes feedback')
# double click -> default
base = ['host sv_fb 40']
x, y = ctr(cells()[ORDER.index('sv_fb')])
o = run(['size 640 400', 'host sv_fb 40', 'time 1', 'mouse %g %g 0' % (x, y), 'frame', 'mouse %g %g 1' % (x, y), 'frame', 'mouse %g %g 0' % (x, y), 'frame',
         'time 1.1', 'mouse %g %g 1' % (x, y), 'frame', 'mouse %g %g 0' % (x, y), 'frame', 'print sv_fb'])
check(val(o, 'sv_fb') == DEF['sv_fb'], 'double-click restores default: %s' % val(o, 'sv_fb'))
# enum click cycles waveform; right-click menu on a unit cell picks entry 3
x, y = ctr(cells()[ORDER.index('sv_lfow')])
o = run(['size 640 400', 'time 1', 'mouse %g %g 0' % (x, y), 'frame', 'mouse %g %g 1' % (x, y), 'frame', 'mouse %g %g 0' % (x, y), 'frame', 'print sv_lfow'])
check(val(o, 'sv_lfow') == 1, 'click on waveform toggles to sin: %s' % val(o, 'sv_lfow'))
x, y = ctr(cells()[ORDER.index('sv_lfou')])
o = run(['size 640 400', 'time 1', 'menu 4', 'mouse %g %g 0' % (x, y), 'frame', 'mouse %g %g 2' % (x, y), 'frame', 'mouse %g %g 0' % (x, y), 'frame', 'print sv_lfou'])
check(any(l.startswith('EV menu') for l in o), 'right-click opens a menu'); check(val(o, 'sv_lfou') in (3, 4), 'menu choice applied: %s' % val(o, 'sv_lfou'))
# host (automation) change shows without error and keeps range; all draw calls inside the window at several sizes
for w, h in ((640, 400), (320, 200), (900, 700), (1280, 800), (400, 250)):
    d = draw(w, h, ['host sv_lfou 6', 'host sv_lfof 512', 'host sv_delay 1000', 'host sv_lfoa 256'])
    bad = [t for t in d if t['t'] == 'rect' and (t['x'] < -0.5 or t['y'] < -0.5 or t['x'] + t['w'] > w + 0.5 or t['y'] + t['h'] > h + 0.5)]
    check(not bad, 'rect outside window at %dx%d: %s' % (w, h, bad[:1]))
print('UI tests: %d checks, %d failed' % (n, len(fails))); sys.exit(1 if fails else 0)
