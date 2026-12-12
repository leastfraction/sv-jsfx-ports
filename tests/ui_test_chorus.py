#!/usr/bin/env python3
"""Tests of the SunVox Chorus @gfx panel: runs the REAL @init/@slider/@block/@gfx code in tests/eel/gfx_run (WDL EEL2) with a
scripted mouse (no REAPER here). Checks: the 22 hidden sliders and defaults, mode buttons, drag / fine drag / wheel /
double-click default / enum click / right-click menus, one automation gesture + one undo point per edit, Manual-only controls
greyed in the fixed modes, the live display follows the audio code, everything inside the window at several sizes.
usage: python3 tests/ui_test_chorus.py [path/to/SunVox_Chorus.jsfx]"""
import os, re, subprocess, sys, json, tempfile
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run')
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'SunVox/SunVox_Chorus.jsfx')
PREP = tempfile.mkdtemp(prefix='chui_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), SRC, PREP], stdout=subprocess.DEVNULL)
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),1(?:\{([^}]*)\})?>(-?)(.*)$', open(SRC).read(), re.M)
NAMES = [v for n, v, *_ in SL]; DEF = {v: int(d) for n, v, d, *_ in SL}; RNG = {v: (int(lo), int(hi)) for n, v, d, lo, hi, *_ in SL}
HID = all(h == '-' for *_, h, _n in SL)
fails = []; n = 0
def check(c, msg):
    global n; n += 1
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True); assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()
def draw(w=640, h=400, pre=()):
    f = os.path.join(PREP, 'd.jsonl'); run(['size %d %d' % (w, h), 'time 1', *pre, 'mouse -50 -50 0', 'frame', 'draw ' + f])
    return [json.loads(l) for l in open(f)]
def texts(d): return [t for t in d if t['t'] == 'text']
def cells(w=640, h=400, pre=()):
    c = [t for t in texts(draw(w, h, pre)) if t['f'] == 1 and t['y'] > 150 * min(w / 640, h / 400)]
    return c[:5], c[5:]          # mode buttons, then the cells of sliders 2..22
def ctr(t): return ((t['x'] + t['r']) / 2, (t['y'] + t['b']) / 2)
def val(out, name): return float([l for l in out if l.startswith(name + '=')][-1].split('=')[1])
def cell_of(name): return cells()[1][NAMES.index(name) - 1]
def gesture(name, steps, base=()):
    x, y = ctr(cell_of(name))
    L = ['size 640 400', 'time 1', *base, 'mouse %g %g 0' % (x, y), 'frame', 'mouse %g %g 1' % (x, y), 'frame']
    for dx, dy, cap in steps: L += ['mouse %g %g %d' % (x + dx, y + dy, cap), 'frame']
    return run(L + ['mouse %g %g 0' % (x + steps[-1][0], y + steps[-1][1]), 'frame', 'print ' + name])
def click(x, y, cap=1, pre=(), extra=()):
    return run(['size 640 400', 'time 1', *pre, 'mouse %g %g 0' % (x, y), 'frame', 'mouse %g %g %d' % (x, y, cap), 'frame', 'mouse %g %g 0' % (x, y), 'frame', *extra])

check(len(NAMES) == 23 and HID and NAMES[22] == 'sv_restart', '23 sliders, all hidden, slider 23 = sv_restart (%d)' % len(NAMES))
mb, cl = cells(); check(len(mb) == 5 and [t['s'] for t in mb] == ['Manual', 'I', 'II', 'I+II', 'Ens.'] and len(cl) == 22, 'mode buttons + 22 cells')
out = run(['size 640 400', 'frame'] + ['print ' + k for k in NAMES])
check(all(val(out, k) == DEF[k] for k in NAMES), 'defaults (Mode I, Depth 50, Mix 50, ...)')
for k, b in enumerate(mb):
    o = click(*ctr(b), pre=['host sv_mode %d' % ((k + 1) % 5)], extra=['print sv_mode'])
    check(val(o, 'sv_mode') == k and 'EV sliderchange -1' in o, 'mode button %s sets Mode %d with one undo point' % (b['s'], k))
o = gesture('sv_depth', [(40, 0, 1), (80, 0, 1)]); ev = [l for l in o if l.startswith('EV')]
check(val(o, 'sv_depth') > DEF['sv_depth'], 'drag right raises Depth (%g)' % val(o, 'sv_depth'))
check('EV automate sv_depth 1' in ev and 'EV sliderchange sv_depth' in ev and ev.count('EV sliderchange -1') == 1 and ev[-1] == 'EV sliderchange -1', 'one automation gesture / one undo point')
o = gesture('sv_out', [(-400, 0, 1)]); check(val(o, 'sv_out') == RNG['sv_out'][0], 'drag clamps Output at -24 dB')
o3 = gesture('sv_mix', [(30, 0, 1)]); o4 = gesture('sv_mix', [(30, 0, 9)])
check(abs(val(o4, 'sv_mix') - 50) < abs(val(o3, 'sv_mix') - 50), 'Shift drag is finer')
x, y = ctr(cell_of('sv_sweep'))
o = run(['size 640 400', 'time 1', 'mouse %g %g 0 1' % (x, y), 'frame', 'print sv_sweep']); check(val(o, 'sv_sweep') == DEF['sv_sweep'] + 10, 'wheel steps Sweep by 0.1 ms')
x, y = ctr(cell_of('sv_hp'))
o = run(['size 640 400', 'host sv_hp 150', 'time 1', 'mouse %g %g 0' % (x, y), 'frame', 'mouse %g %g 1' % (x, y), 'frame', 'mouse %g %g 0' % (x, y), 'frame',
         'time 1.1', 'mouse %g %g 1' % (x, y), 'frame', 'mouse %g %g 0' % (x, y), 'frame', 'print sv_hp'])
check(val(o, 'sv_hp') == DEF['sv_hp'], 'double-click restores the default')
o = click(*ctr(cell_of('sv_wave')), extra=['print sv_wave']); check(val(o, 'sv_wave') == 1, 'click steps the waveform enum')
o = click(*ctr(cell_of('sv_lfou')), cap=2, pre=['menu 5'], extra=['print sv_lfou'])
check(any(l.startswith('EV menu') for l in o) and val(o, 'sv_lfou') == 4, 'right-click menu picks a unit (line)')
o = click(*ctr(mb[0]), cap=2, pre=['menu 5'], extra=['print sv_mode']); check(val(o, 'sv_mode') == 4, 'right-click on the mode buttons opens the mode menu')
def dimmed(pre, name):
    c = cells(pre=pre)[1][NAMES.index(name) - 1]; return c['c'][0] < 0.6
check(dimmed([], 'sv_delay') and dimmed([], 'sv_lfof') and not dimmed([], 'sv_wave') and not dimmed([], 'sv_depth'), 'fixed mode: Manual-only controls greyed, Waveform / Depth active')
check(not dimmed(['host sv_mode 0'], 'sv_delay') and dimmed(['host sv_mode 0'], 'sv_bpm') and not dimmed(['host sv_mode 0', 'host sv_lfou 4'], 'sv_bpm'), 'Manual: knobs active; Tempo only with tick / line units')
# live display: after audio blocks the readout shows the voice delays written by @block
d = draw(pre=['host sv_mode 4', 'block', 'eval UX[0] = 4.5; UX[1] = 5.25; UX[2] = 6.75;'])
tx = [t['s'] for t in texts(d) if t['s'].startswith('Voice ')]
check([float(s.split()[2]) for s in tx] == [4.5, 5.25, 6.75], 'Ensemble: readout shows the 3 live voice delays from UX[] (%s)' % ', '.join(tx))
tx = [t['s'] for t in texts(draw(pre=['block'] * 10)) if t['s'].startswith('Voice ')]
check(len(tx) == 2, 'mode I: 2 voices in the readout')
st = [t['s'] for t in texts(draw(pre=['host sv_byp 1'])) if 'BYPASSED' in t['s']]
check(len(st) == 1, 'title shows BYPASSED')
for w, h in ((640, 400), (400, 250), (900, 700), (1280, 800), (1600, 600)):
    d = draw(w, h, ['host sv_mode 0', 'host sv_lfou 6', 'host sv_lfof 512', 'host sv_delay 2000', 'host sv_sweep 1000', 'host sv_vibd 100', 'host sv_depth 100'] + ['block'] * 5)
    bad = [t for t in d if t['t'] == 'rect' and (t['x'] < -0.5 or t['y'] < -0.5 or t['x'] + t['w'] > w + 0.5 or t['y'] + t['h'] > h + 0.5)]
    check(not bad, 'all rects inside the window at %dx%d' % (w, h))
# new control
o = click(*ctr(cell_of('sv_restart')), extra=['print sv_restart']); check(val(o, 'sv_restart') == 1 and 'EV sliderchange -1' in o, 'click toggles Restart on note on, one undo point')
check(DEF['sv_restart'] == 0, 'Restart on note default off')
print('UI tests: %d checks, %d failed' % (n, len(fails))); sys.exit(1 if fails else 0)
