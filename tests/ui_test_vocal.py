#!/usr/bin/env python3
"""Tests of the Vocal Filter @gfx panel. Runs the REAL @init/@slider/@block/@gfx code of SunVox/SunVox_VocalFilter.jsfx in
tests/eel/gfx_run (WDL EEL2) with a scripted mouse (no REAPER here). Checks: the 15 hidden sliders and their SunVox defaults,
drag / fine drag / wheel / double-click / enum click / right-click menus, the vowel bar, automation + undo notifications,
live apply (@block), that the panel's own model of the formants equals the DSP's (patched test copy, 40 states), that the
display is only recomputed when something changed, and that everything stays inside the window at any size / DPI.
usage: python3 tests/ui_test_vocal.py"""
import os, re, subprocess, sys, json, tempfile, random
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run')
SRC = os.path.join(R, 'SunVox/SunVox_VocalFilter.jsfx')
PREP = tempfile.mkdtemp(prefix='vfui_'); TD = tempfile.mkdtemp(prefix='vfui_src_')
os.symlink(os.path.join(R, 'SunVox/sunvox_lib'), os.path.join(TD, 'sunvox_lib'))
# test copy: counts how often the display model is recomputed, and compares the panel's formant model with the DSP's (PF[])
txt = open(SRC).read()
assert txt.count('ch ? ui_calc();') == 1 and len(re.findall(r'^@gfx', txt, re.M)) == 1
txt = txt.replace('ch ? ui_calc();', 'ch ? ( dbg_ncalc += 1; ui_calc(); );')
txt = txt.rstrip('\n') + '''
'''
txt = re.sub(r'(@gfx 640 400\nui_frame\(\);)', r'''\1
dbg_mis = 0; dbg_i = 0;
loop(5,
  (dbg_i < ctl_nform && (UCUR[dbg_i] !== PF[dbg_i] || UCUR[5 + dbg_i] !== PF[5 + dbg_i] || UCUR[10 + dbg_i] !== PF[10 + dbg_i])) ? dbg_mis += 1;
  dbg_i += 1;
);''', txt)
assert 'dbg_mis' in txt
TS = os.path.join(TD, 'SunVox_VocalFilter.jsfx'); open(TS, 'w').write(txt)
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), TS, PREP], stdout=subprocess.DEVNULL)
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),1(?:\{([^}]*)\})?>(-?)(.*)$', open(SRC).read(), re.M)
NAMES = [v for n, v, *_ in SL]

def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()
def layout(w=640, h=400):
    """boxes in framebuffer pixels from an idle frame: ('slot', k) vowel cells, ('c', k) control grid k 0..9
    (Volume, Width, Intensity, Formants, Voice, Random, Seed, Channels, Precision, Vowel-now readout), 'vbar' = vowel bar,
    plus c0 / c4 (the bar's end positions) and all rects of the frame"""
    f = os.path.join(PREP, 'layout.jsonl')
    run(['size %d %d' % (w, h), 'mouse -50 -50 0', 'time 1', 'frame', 'draw ' + f])
    d = [json.loads(l) for l in open(f)]
    tx = [t for t in d if t['t'] == 'text']
    cells = [t for t in tx if t['f'] == 1]
    assert len(cells) == 15, len(cells)
    box = lambda t: (t['x'], t['y'], t['r'], t['b'])
    L = {}
    for k in range(5): L[('slot', k)] = box(cells[k])
    for k in range(10): L[('c', k)] = box(cells[5 + k])
    vp = [t for t in tx if t['s'] == 'Vowel position'][0]
    sc = min(w / 640, h / 400)
    L['vbar'] = (10 * sc, vp['y'] + 14 * sc, w - 10 * sc, vp['y'] + 36 * sc)
    c0 = (L[('slot', 0)][0] + L[('slot', 0)][2]) / 2; c4 = (L[('slot', 4)][0] + L[('slot', 4)][2]) / 2
    L['c0'] = c0; L['c4'] = c4
    return L, [t for t in d if t['t'] == 'rect'], tx
def ctr(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)

class S:
    def __init__(s, w=640, h=400): s.l = ['size %d %d' % (w, h)]; s.t = 10.0; s.pos = (-50, -50)
    def tick(s, dt=0.05): s.t += dt; s.l.append('time %.3f' % s.t)
    def frame(s, x=None, y=None, cap=0, wheel=0, dt=0.05):
        if x is not None: s.pos = (x, y)
        s.tick(dt); s.l.append('mouse %g %g %d %d' % (s.pos[0], s.pos[1], cap, wheel)); s.l.append('frame')
    def press(s, b, cap=1): x, y = ctr(b); s.frame(x, y, 0); s.frame(x, y, cap)
    def pressxy(s, x, y, cap=1): s.frame(x, y, 0); s.frame(x, y, cap)
    def drag_to(s, dx, dy, cap=1, steps=5):
        x0, y0 = s.pos
        for i in range(1, steps + 1): s.frame(x0 + dx * i / steps, y0 + dy * i / steps, cap)
    def release(s, cap=0): s.frame(s.pos[0], s.pos[1], cap)
    def add(s, *a): s.l.extend(a)
    def go(s): return run(s.l + ['echo --final'] + ['print ' + n for n in NAMES + ['ui_commit', 'ui_drag', 'dbg_ncalc', 'dbg_mis']])
def val(out, name): return float([o for o in out if o.startswith(name + '=')][-1].split('=')[1])
def vals(out, name):
    if '--final' in out: out = out[:out.index('--final')]
    return [float(o.split('=')[1]) for o in out if o.startswith(name + '=')]
def ev(out): return [o for o in out if o.startswith('EV')]
fails = []; npass = 0
def check(name, cond, info=''):
    global npass
    if cond: npass += 1; print('PASS', name)
    else: fails.append(name); print('FAIL', name, info)

# ---------------------------------------------------------------- sliders
check('15 sliders (14 SunVox controllers + Precision), numbered 1..15', [int(n) for n, *_ in SL] == list(range(1, 16)))
check('all sliders hidden in the default panel (- prefix)', all(x[6] == '-' for x in SL))
D = {v: int(d) for n, v, d, *_ in SL}
check('SunVox defaults: volume 256, width 128, intensity 128, 5 formants, vowel 0, soprano, stereo, random 0, seed 0, vowel map a e i o u, official precision',
      [D[k] for k in ('sv_vol', 'sv_bw', 'sv_int', 'sv_nform', 'sv_vowel', 'sv_voice', 'sv_chan', 'sv_rnd', 'sv_seed', 'sv_v1', 'sv_v2', 'sv_v3', 'sv_v4', 'sv_v5', 'sv_prec')]
      == [256, 128, 128, 5, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 2])

L, rects, tx = layout()
o = run(['size 640 400', 'time 1', 'frame', 'print ui_commit', 'print dbg_mis'])
check('idle frame: no notifications, nothing to apply', not ev(o) and val(o, 'ui_commit') == 0)

# ---------------------------------------------------------------- drag
b = L[('c', 0)]                                    # Volume 0..512, default 256
s = S(); s.press(b); s.drag_to(50, 0); s.add('print sv_vol', 'print ui_commit', 'echo --released'); s.release(); s.add('block', 'print ui_commit')
o = s.go(); i = o.index('--released')
check('drag right 50 px on Volume: 256 + 50*512/250 = 358', vals(o, 'sv_vol')[0] == 358, str(vals(o, 'sv_vol')))
check('during drag: slider_automate only, change queued for @block (live)', all('automate sv_vol 0' in e for e in ev(o[:i])) and len(ev(o[:i])) >= 1
      and vals(o, 'ui_commit')[0] == 1, str(ev(o[:i])))
e = ev(o[i:])
check('on release: touch ended, sliderchange + one undo point', 'EV automate sv_vol 1' in e and 'EV sliderchange sv_vol' in e and e[-1] == 'EV sliderchange -1'
      and e.count('EV sliderchange -1') == 1, str(e))
check('@block applies the edit (ui_commit cleared)', vals(o, 'ui_commit')[-1] == 0)
s = S(); s.press(b, 1 + 8); s.drag_to(50, 0, 1 + 8); s.release(); o = s.go()
check('Shift-drag is fine (x0.1): +50 px -> +10', val(o, 'sv_vol') == 266, str(vals(o, 'sv_vol')))
s = S(); s.press(b, 1 + 4); s.drag_to(50, 0, 1 + 4); s.release(); o = s.go()
check('Ctrl-drag is fine too', val(o, 'sv_vol') == 266, str(vals(o, 'sv_vol')))
s = S(); s.press(b, 1 + 12); s.drag_to(100, 0, 1 + 12); s.release(); o = s.go()
check('Shift+Ctrl drag is finest (x0.01): +100 px -> +2', val(o, 'sv_vol') == 258, str(vals(o, 'sv_vol')))
s = S(); s.press(L[('c', 1)]); s.drag_to(0, -25); s.release(); o = s.go()
check('drag up on Formant width (0..256): +25 px -> 128 + 25.6', val(o, 'sv_bw') == 154, str(vals(o, 'sv_bw')))
s = S(); s.press(L[('c', 5)]); s.drag_to(900, 0); s.release(); o = s.go()
check('values clamp to the slider range (Random frequency -> 1024)', val(o, 'sv_rnd') == 1024)
s = S(); s.press(b); s.release(); o = s.go()
check('click without change: no automation, no undo point', not ev(o), str(ev(o)))

# ---------------------------------------------------------------- wheel
s = S(); x, y = ctr(L[('c', 0)]); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 120); s.add('print sv_vol', 'print ui_drag')
s.frame(x, y, 0, 0, dt=0.1); s.add('print ui_drag'); s.frame(x, y, 0, 0, dt=0.5); s.add('print ui_drag'); o = s.go()
check('wheel up x2 on Volume: +8 per tick', vals(o, 'sv_vol')[0] == 272, str(vals(o, 'sv_vol')))
check('wheel gesture ends 0.4 s after the last tick with one undo point', vals(o, 'ui_drag') == [1, 1, 0] and ev(o)[-1] == 'EV sliderchange -1'
      and ev(o).count('EV sliderchange -1') == 1, str(vals(o, 'ui_drag')))
s = S(); x, y = ctr(L[('c', 0)]); s.frame(x, y, 8); s.frame(x, y, 8, -120); s.frame(x, y, 8, 0, dt=0.6); o = s.go()
check('Shift+wheel = 1 unit', val(o, 'sv_vol') == 255)
s = S(); x, y = ctr(L[('c', 4)]); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('wheel on an enum (Voice type) steps by one: soprano -> alto', val(o, 'sv_voice') == 1)

# ---------------------------------------------------------------- double click, enums
s = S(); s.press(b); s.drag_to(60, 0, steps=1); s.release(); s.press(b); s.release(); o = s.go()
check('double-click resets to the default (Volume 256)', val(o, 'sv_vol') == 256, str(vals(o, 'sv_vol')))
s = S(); s.press(L[('c', 4)]); s.release(); o = s.go()
check('enum click: Voice type soprano -> alto, automation + undo', val(o, 'sv_voice') == 1 and 'EV sliderchange -1' in o)
s = S(); s.press(L[('c', 4)], 1 + 8); s.release(); o = s.go()
check('Shift+click on Voice type wraps soprano -> bass', val(o, 'sv_voice') == 3)
s = S(); s.press(L[('c', 7)]); s.release(); o = s.go()
check('Channels click: stereo -> mono', val(o, 'sv_chan') == 1)
s = S(); s.press(L[('c', 8)]); s.release(); o = s.go()
check('Precision click: official -> source (wraps)', val(o, 'sv_prec') == 0)
s = S(); s.press(L[('slot', 2)]); s.release(); o = s.go()
check('vowel slot 3 click: i -> o', val(o, 'sv_v3') == 3 and 'EV automate sv_v3 0' in o)
s = S(); s.press(L[('slot', 4)]); s.release(); o = s.go()
check('vowel slot 5 click wraps u -> a', val(o, 'sv_v5') == 0)

# ---------------------------------------------------------------- menus
s = S(); s.add('menu 3'); s.press(L[('c', 4)], 2); s.release(); o = s.go()
check('right-click menu on Voice type: item 3 = tenor (2)', val(o, 'sv_voice') == 2 and any('EV menu !soprano|alto|tenor|bass' in e for e in o), str([e for e in o if 'menu' in e]))
s = S(); s.add('menu 3'); s.press(L[('c', 0)], 2); s.release(); o = s.go()
check('numeric menu: Maximum (volume 512)', val(o, 'sv_vol') == 512)
s = S(); s.add('menu 2'); s.press(L[('c', 1)], 2); s.release(); o = s.go()
check('numeric menu: Minimum (width 0)', val(o, 'sv_bw') == 0)
s = S(); s.add('menu 0'); s.press(b, 2); s.release(); o = s.go()
check('cancelled menu changes nothing', val(o, 'sv_vol') == 256 and not [e for e in ev(o) if 'automate' in e])

# ---------------------------------------------------------------- vowel bar
vb = L['vbar']; c0, c4 = L['c0'], L['c4']; vy = (vb[1] + vb[3]) / 2
s = S(); s.pressxy(c0 + (c4 - c0) * 0.5, vy); s.add('print sv_vowel'); s.release(); o = s.go()
check('click on the middle of the vowel bar jumps to 128', val(o, 'sv_vowel') == 128, str(vals(o, 'sv_vowel')))
s = S(); s.pressxy(c0 + (c4 - c0) * 0.25, vy); s.drag_to((c4 - c0) * 0.5, 0); s.release(); o = s.go()
check('dragging along the bar follows the pointer: 64 -> 192', val(o, 'sv_vowel') == 192, str(vals(o, 'sv_vowel')))
check('one undo point per bar gesture', ev(o).count('EV sliderchange -1') == 1 and 'EV automate sv_vowel 1' in o)
s = S(); s.pressxy(c0 + (c4 - c0) * 0.25, vy); s.drag_to(-9999, 0); s.release(); o = s.go()
check('dragging past the left end clamps to 0', val(o, 'sv_vowel') == 0)
s = S(); s.pressxy(c0 + (c4 - c0) * 0.25, vy); s.drag_to(9999, 0); s.release(); o = s.go()
check('dragging past the right end clamps to 256', val(o, 'sv_vowel') == 256)
s = S(); s.add('host sv_vowel 100'); s.pressxy(c0 + (c4 - c0) * 0.4, vy, 1 + 8); s.drag_to((c4 - c0) * 0.1, 0, 1 + 8); s.release(); o = s.go()
check('Shift-drag on the bar is relative and fine: +10 % of the bar = +2.56 -> 103', val(o, 'sv_vowel') == 103, str(vals(o, 'sv_vowel')))
s = S(); s.add('host sv_vowel 100'); s.pressxy(c0 + (c4 - c0) * 0.4, vy); s.release(); s.pressxy(c0 + (c4 - c0) * 0.4, vy); s.release(); o = s.go()
check('double-click on the bar resets the vowel to 0', val(o, 'sv_vowel') == 0, str(vals(o, 'sv_vowel')))
s = S(); s.frame(c0 + 40, vy, 0); s.frame(c0 + 40, vy, 0, 120); s.frame(c0 + 40, vy, 0, 0, dt=0.6); o = s.go()
check('wheel on the bar: +4', val(o, 'sv_vowel') == 4)
s = S(); s.add('menu 3'); s.press(vb, 2); s.release(); o = s.go()
check('right-click on the bar: menu Maximum -> 256', val(o, 'sv_vowel') == 256)

# ---------------------------------------------------------------- display model == DSP model, recomputed only on change
rnd = random.Random(7); worst = 0; n = 0
for it in range(40):
    st = {'sv_vowel': rnd.randint(0, 256), 'sv_voice': rnd.randint(0, 3), 'sv_nform': rnd.randint(1, 5), 'sv_rnd': rnd.choice([0, 0, 1, 100, 512, 1024]),
          'sv_seed': rnd.randint(0, 32768), 'sv_bw': rnd.randint(0, 256), 'sv_int': rnd.randint(0, 256), 'sv_vol': rnd.randint(0, 512)}
    for i in range(1, 6): st['sv_v%d' % i] = rnd.randint(0, 4)
    o = run(['size 640 400', 'time 1'] + ['host %s %d' % kv for kv in st.items()] + ['block', 'mouse -5 -5 0', 'frame', 'print dbg_mis'])
    worst += val(o, 'dbg_mis'); n += 1
check('the panel computes the same formants (frequency, bandwidth, level) as the DSP in %d random states' % n, worst == 0, str(worst))
o = run(['size 640 400', 'mouse -5 -5 0'] + ['time %d' % i if i % 2 else 'frame' for i in range(2, 40)] + ['print dbg_ncalc'])
frames = sum(1 for _ in range(20))
o2 = run(['size 640 400', 'mouse -5 -5 0'] + ['time 1', 'frame'] * 30 + ['host sv_vowel 77', 'frame', 'frame', 'print dbg_ncalc'])
check('display model: computed once at start, once per change (30 idle frames + 1 change = 2 calculations)', val(o2, 'dbg_ncalc') == 2, str(val(o2, 'dbg_ncalc')))

# ---------------------------------------------------------------- hover help (status line)
def status_text(lines):
    f = os.path.join(PREP, 'st.jsonl'); run(lines + ['draw ' + f])
    return [json.loads(l)['s'] for l in open(f) if '"text"' in l]
st = status_text(['size 640 400', 'time 1', 'mouse %g %g 0' % ctr(L[('c', 5)]), 'frame'])
check('hovering Random frequency shows its help', any(t.startswith('Random frequency: moves every formant') for t in st), str(st[-3:]))
st = status_text(['size 640 400', 'time 1', 'mouse %g %g 0' % (c0 + 20, vy), 'frame'])
check('hovering the vowel bar shows its help', any(t.startswith('Vowel: position along') for t in st))
st = status_text(['size 640 400', 'time 1', 'mouse %g %g 0' % ctr(L[('slot', 3)]), 'frame'])
check('hovering a vowel slot shows its help', any(t.startswith('Vowel 4: the vowel of the table') for t in st))
st = status_text(['size 640 400', 'time 1', 'mouse 150 100 0', 'frame'])
check('hovering the response display shows the help and the frequency / level under the pointer', any(t.startswith('Frequency response') for t in st) and any(' Hz ' in t and ' dB' in t for t in st), str(st[-4:]))
st = status_text(['size 640 400', 'time 1', 'mouse 560 100 0', 'frame'])
check('hovering the vowel map shows its help', any(t.startswith('Vowel map:') for t in st))

# ---------------------------------------------------------------- sizes / DPI
for (w, h) in [(640, 400), (1280, 800), (1200, 500), (500, 400), (400, 700), (1920, 1080), (2560, 1600), (320, 200)]:
    Ls, rs, txs = layout(w, h); sc = min(w / 640, h / 400)
    bad = [r for r in rs if r['x'] < 0 or r['y'] < 0 or r['x'] + r['w'] > w + 0.5 or r['y'] + r['h'] > h + 0.5]
    check('window %dx%d: every drawn rectangle inside the window' % (w, h), not bad, str(bad[:3]))
    tb = [Ls[k] for k in Ls if isinstance(k, tuple)]
    check('window %dx%d: every control inside, above the status bar' % (w, h), all(0 <= q[0] and q[2] <= w and 0 <= q[1] and q[3] <= h - 22 * sc + 1 for q in tb))
    badt = [t for t in txs if t['x'] < -0.5 or t['y'] < -0.5 or t['r'] > w + 0.5 or t['b'] > h + 0.5]
    check('window %dx%d: every text box inside the window' % (w, h), not badt, str([t['s'] for t in badt[:3]]))
    s = S(w, h); s.press(Ls[('c', 0)]); s.drag_to(50 * sc, 0); s.release(); o = s.go()
    check('window %dx%d: drag scales with the window (+50 logical px)' % (w, h), abs(val(o, 'sv_vol') - 358) <= 3, str(vals(o, 'sv_vol')))
    s = S(w, h); s.pressxy(Ls['c0'] + (Ls['c4'] - Ls['c0']) * 0.5, (Ls['vbar'][1] + Ls['vbar'][3]) / 2); s.release(); o = s.go()
    check('window %dx%d: the vowel bar maps its ends correctly' % (w, h), abs(val(o, 'sv_vowel') - 128) <= 1, str(vals(o, 'sv_vowel')))
n_rect = len(layout()[1])
print('rectangles drawn per frame at the default size: %d' % n_rect)
check('draw calls per frame stay small (< 700 rectangles)', n_rect < 700, str(n_rect))
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
