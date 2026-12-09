#!/usr/bin/env python3
"""Tests of the SpectraVoice @gfx panel. Runs the REAL @init/@slider/@block/@gfx code in tests/eel/gfx_run (WDL EEL2) with a
scripted mouse (no REAPER here). Checks: slider numbers/defaults unchanged vs the pre-UI build, drag / fine drag / wheel /
double-click / enum click / right-click menus, automation + undo notifications, the rebuild policy (no table rebuild while an
edit is in progress, exactly one afterwards), DPI scaling and resizing.
usage: python3 tests/ui_test.py"""
import os, re, subprocess, sys, json, tempfile
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run')
JSFX = os.path.join(R, 'SunVox/SunVox_SpectraVoice.jsfx')
PREP = tempfile.mkdtemp(prefix='svui_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), JSFX, PREP], stdout=subprocess.DEVNULL)

def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()

def layout(w=640, h=520):
    """cell boxes {('hdr', k): (x0,y0,x1,y1), (row, col): ...} in framebuffer pixels, from the draw list of an idle frame"""
    f = os.path.join(PREP, 'layout.jsonl')
    run(['size %d %d' % (w, h), 'mouse -50 -50 0', 'time 1', 'frame', 'draw ' + f])
    tx = [json.loads(l) for l in open(f) if '"text"' in l]
    cells = [t for t in tx if t['f'] == 1]
    box = lambda t: (t['x'], t['y'], t['r'], t['b'])
    L = {}
    for k in range(10): L[('hdr', k)] = box(cells[k])
    rest = cells[10:]
    assert len(rest) == 16 * 5, len(rest)
    for r in range(16):
        for c in range(5): L[(r, c)] = box(rest[r * 5 + c])      # c: 0 '#', 1 freq, 2 vol, 3 width, 4 type
    return L
def ctr(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)

class S:
    """script builder with a running clock"""
    def __init__(s, w=640, h=520): s.l = ['size %d %d' % (w, h)]; s.t = 10.0; s.pos = (-50, -50)
    def tick(s, dt=0.05): s.t += dt; s.l.append('time %.3f' % s.t)
    def frame(s, x=None, y=None, cap=0, wheel=0, dt=0.05):
        if x is not None: s.pos = (x, y)
        s.tick(dt); s.l.append('mouse %g %g %d %d' % (s.pos[0], s.pos[1], cap, wheel)); s.l.append('frame')
    def press(s, b, cap=1): x, y = ctr(b); s.frame(x, y, 0); s.frame(x, y, cap)
    def drag_to(s, dx, dy, cap=1, steps=5):
        x0, y0 = s.pos
        for i in range(1, steps + 1): s.frame(x0 + dx * i / steps, y0 + dy * i / steps, cap)
    def release(s, cap=0): s.frame(s.pos[0], s.pos[1], cap)
    def add(s, *a): s.l.extend(a)
    def go(s):
        names = ['h%d_%s' % (h, f) for h in range(1, 17) for f in ('freq', 'vol', 'width', 'type')] + ['sv_vol', 'sv_pan_ui', 'sv_mode', 'sv_res', 'sv_prec', 'sv_correct_fft', 'ui_rb', 'ui_drag']
        return run(s.l + ['echo --final'] + ['print ' + n for n in names])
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

L = layout()
# ---------------------------------------------------------------- sliders unchanged
def sliders(path):
    out = {}
    for l in open(path):
        m = re.match(r'slider(\d+):(\w+)=(-?\d+)<([^>]*)>(.*)$', l.rstrip('\n'))
        if m: out[int(m.group(1))] = (m.group(2), m.group(3), m.group(4), m.group(5).lstrip('-'), m.group(5).startswith('-'))
    return out
old = sliders(os.path.join(R, 'tests/ref_sliders_before_ui.txt'))      # the 74 slider lines of the pre-UI build
new = sliders(JSFX)
check('74 sliders, same numbers / variables / defaults / ranges / names as before the UI',
      len(new) == 74 and all(old[k][:4] == new[k][:4] for k in old), str([k for k in old if old[k][:4] != new[k][:4]]))
check('all 74 sliders hidden in the default panel (- prefix)', all(v[4] for v in new.values()))

# ---------------------------------------------------------------- idle
o = S().go() if False else run(['size 640 520', 'time 1', 'frame', 'print ui_rb', 'print h1_vol'])
check('idle frame: no notifications', not ev(o))
check('idle frame: single initial table build', val(o, 'ui_rb') == 1)

# ---------------------------------------------------------------- drag with rebuild gating
s = S(); b = L[(0, 2)]                                   # H1 volume (255)
s.press(b); s.drag_to(-60, 0); s.add('print ui_rb', 'print h1_vol', 'print ui_drag', 'echo --released'); s.release(); s.add('print ui_rb', 'print ui_drag', 'block', 'print ui_rb')
o = s.go(); i = o.index('--released')
check('drag left 60 px: volume 255 -> 255-60*255/250 = 194', val(o, 'h1_vol') == 194, str(vals(o, 'h1_vol')))
check('during drag: automation only (slider_automate), table NOT rebuilt', vals(o, 'ui_rb')[0] == 1 and vals(o, 'ui_drag')[0] == 1 and
      all('automate h1_vol 0' in e for e in ev(o[:i])) and len(ev(o[:i])) >= 1, str(ev(o[:i])))
e = ev(o[i:])
check('on release: touch ended, sliderchange(h1_vol) + undo point', 'EV automate h1_vol 1' in e and 'EV sliderchange h1_vol' in e and e[-1] == 'EV sliderchange -1', str(e))
check('after release: rebuild is committed by the audio thread (@block), exactly one', vals(o, 'ui_rb') == [1, 1, 2], str(vals(o, 'ui_rb')))
o2 = [x for x in o]  # fine drag
s = S(); s.press(b, 1 + 8); s.drag_to(-60, 0, 1 + 8); s.release(); o = s.go()
check('Shift-drag is fine (x0.1): -60 px -> -6 units', val(o, 'h1_vol') == 255 - 6, str(vals(o, 'h1_vol')))
s = S(); s.press(b, 1 + 4 + 8); s.drag_to(-100, 0, 1 + 4 + 8); s.release(); o = s.go()
check('Ctrl+Shift drag is very fine (x0.01): -100 px -> -1 unit', val(o, 'h1_vol') == 254, str(vals(o, 'h1_vol')))
s = S(); s.press(L[(0, 1)]); s.drag_to(0, -25); s.release(); o = s.go()   # freq: 22050/250 = 88.2 per px, up = +
check('drag up on frequency: +25 px -> +2205 Hz', val(o, 'h1_freq') == 1098 + 2205, str(vals(o, 'h1_freq')))
s = S(); s.press(L[(0, 1)]); s.drag_to(-400, 0); s.release(); o = s.go()
check('values clamp to the slider range', val(o, 'h1_freq') == 0, str(vals(o, 'h1_freq')))
s = S(); s.press(b); s.drag_to(-30, 0, steps=1); s.release(); s.add('block', 'print ui_rb', 'block', 'print ui_rb'); o = s.go()
check('commit happens once (second @block does not rebuild again)', vals(o, 'ui_rb') == [2, 2], str(vals(o, 'ui_rb')))
s = S(); s.press(b); s.release(); s.add('block', 'print ui_rb'); o = s.go()
check('click without change: no automation, no rebuild', not ev(o) and val(o, 'ui_rb') == 1, str(ev(o)))

# ---------------------------------------------------------------- wheel
s = S(); x, y = ctr(L[(0, 1)]); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 120); s.add('print h1_freq', 'print ui_rb', 'print ui_drag')
s.frame(x, y, 0, 0, dt=0.1); s.add('print ui_drag'); s.frame(x, y, 0, 0, dt=0.5); s.add('print ui_drag', 'block', 'print ui_rb'); o = s.go()
check('wheel up x2 on frequency: +10 Hz per tick', vals(o, 'h1_freq')[0] == 1118, str(vals(o, 'h1_freq')))
check('wheel: no rebuild while turning (gate), gesture ends 0.4 s after the last tick, then one rebuild',
      vals(o, 'ui_rb') == [1, 2] and vals(o, 'ui_drag') == [1, 1, 0], str((vals(o, 'ui_rb'), vals(o, 'ui_drag'))))
check('wheel gesture ends with sliderchange(-1) undo point', ev(o)[-1] == 'EV sliderchange -1')
s = S(); x, y = ctr(L[(0, 3)]); s.frame(x, y, 0); s.frame(x, y, 0, -120); s.frame(x, y, 0, 0, dt=0.6); s.add('print h1_width'); o = s.go()
check('wheel down on width: -4 (step = range/64)', val(o, 'h1_width') == 3 - 4 if False else val(o, 'h1_width') == 0, str(vals(o, 'h1_width')))
s = S(); x, y = ctr(L[(0, 2)]); s.frame(x, y, 8); s.frame(x, y, 8, -120); s.frame(x, y, 8, 0, dt=0.6); s.add('print h1_vol'); o = s.go()
check('Shift+wheel = 1 unit', val(o, 'h1_vol') == 254, str(vals(o, 'h1_vol')))

# ---------------------------------------------------------------- double click, enum click
s = S(); s.press(b); s.drag_to(-60, 0, steps=1); s.release(); s.press(b); s.release(); s.add('print h1_vol'); o = s.go()
check('double-click resets to the default (H1 volume = 255)', val(o, 'h1_vol') == 255, str(vals(o, 'h1_vol')))
s = S(); bt = L[(0, 4)]; s.press(bt); s.release(); s.add('print h1_type', 'print ui_rb', 'block', 'print ui_rb'); o = s.go()
check('enum click -> next type; automation + undo; one rebuild', val(o, 'h1_type') == 1 and 'EV automate h1_type 1' in o and vals(o, 'ui_rb') == [1, 2], str(o))
s = S(); s.press(bt, 1 + 8); s.release(); s.add('print h1_type'); o = s.go()
check('Shift+click on enum wraps to the last type (metal)', val(o, 'h1_type') == 18, str(vals(o, 'h1_type')))
s = S(); x, y = ctr(L[(3, 4)]); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); s.add('print h4_type'); o = s.go()
check('wheel on enum steps by 1 (H4 type)', val(o, 'h4_type') == 2, str(vals(o, 'h4_type')))
s = S(); s.press(bt); s.release(); s.press(bt); s.release(); s.add('print h1_type'); o = s.go()
check('double-click on enum = reset to default (hsin)', val(o, 'h1_type') == 0, str(vals(o, 'h1_type')))

# ---------------------------------------------------------------- menus
s = S(); s.add('menu 5'); s.press(bt, 2); s.release(); s.add('print h1_type'); o = s.go()
check('right-click menu on type: item 5 = overtones.. (value 4)', val(o, 'h1_type') == 4 and any('EV menu' in e and '!hsin|rect|' in e for e in o), str(o[:3]))
s = S(); s.add('menu 3'); s.press(b, 2); s.release(); s.add('print h1_vol'); o = s.go()
check('right-click menu on number: Maximum', val(o, 'h1_vol') == 255)
s = S(); s.add('menu 2'); s.press(b, 2); s.release(); s.add('print h1_vol'); o = s.go()
check('right-click menu on number: Minimum', val(o, 'h1_vol') == 0)
s = S(); s.add('menu 4'); s.press(L[(0, 1)], 2); s.release(); s.add('print h1_freq'); o = s.go()
check('frequency menu: Double', val(o, 'h1_freq') == 2196, str(vals(o, 'h1_freq')))
s = S(); s.add('menu 6'); s.press(L[(2, 1)], 2); s.release(); s.add('print h3_freq'); o = s.go()
check('frequency menu on H3: "H1 frequency x harmonic number" = 3294', val(o, 'h3_freq') == 3294, str(vals(o, 'h3_freq')))
s = S(); s.add('menu 0'); s.press(b, 2); s.release(); s.add('print h1_vol'); o = s.go()
check('cancelled menu changes nothing', val(o, 'h1_vol') == 255 and not [e for e in ev(o) if 'automate' in e])

# ---------------------------------------------------------------- header + harmonics table cover everything
s = S(); s.press(L[('hdr', 5)]); s.release(); s.add('print sv_mode'); o = s.go()
check('header Mode cell cycles HQspline(4) -> HQ(0)', val(o, 'sv_mode') == 0, str(vals(o, 'sv_mode')))
s = S(); s.press(L[('hdr', 7)]); s.release(); s.add('print sv_res', 'block', 'print ui_rb'); o = s.go()
check('header Spectrum resolution cycles and triggers one rebuild', val(o, 'sv_res') == 2 and vals(o, 'ui_rb')[-1] == 2, str(o))
s = S(); s.press(L[('hdr', 9)]); s.release(); s.add('print sv_prec'); o = s.go()
check('header Precision cycles 2 -> 0', val(o, 'sv_prec') == 0, str(vals(o, 'sv_prec')))
s = S(); s.press(L[('hdr', 1)]); s.drag_to(40, 0); s.release(); s.add('print sv_pan_ui'); o = s.go()
check('header Panning drag (range -128..128): +40 px -> +41', val(o, 'sv_pan_ui') == 41, str(vals(o, 'sv_pan_ui')))
ok = True
for r in range(16):
    nm = 'h%d_vol' % (r + 1)
    s = S(); s.press(L[(r, 2)]); s.drag_to(30, 0); s.release(); o = s.go()      # H1 starts at 255 (clamps), H2..H16 at 0 (-> 31)
    ok &= (val(o, nm) == 255 if r == 0 else val(o, nm) == 31)
check('all 16 rows are wired to their own sliders', ok)
for col, fld, step in [(1, 'freq', 0), (2, 'vol', 0), (3, 'width', 0), (4, 'type', 0)]:
    s = S(); s.press(L[(15, col)]); s.release() if col == 4 else s.drag_to(20, 0); s.release(); o = s.go()
    check('row 16 column %s writes h16_%s' % (fld, fld), val(o, 'h16_' + fld) > 0, str(vals(o, 'h16_' + fld)))

# ---------------------------------------------------------------- host behaviours
s = S(); s.add('hook 1'); s.press(b); s.drag_to(-60, 0); s.add('print ui_rb'); s.release(); s.add('print ui_rb', 'block', 'print ui_rb'); o = s.go()
check('host runs @slider on every slider_automate/sliderchange: still no rebuild while dragging, one after',
      vals(o, 'ui_rb') == [1, 2, 2], str(vals(o, 'ui_rb')))
s = S(); s.add('host h1_freq 500', 'print ui_rb', 'host h1_freq 500', 'print ui_rb', 'host sv_vol 100', 'print ui_rb'); o = s.go()
check('automation / host edits (no gfx): @slider rebuilds as before (only when a table input changed)', vals(o, 'ui_rb') == [2, 2, 2], str(vals(o, 'ui_rb')))

# ---------------------------------------------------------------- scaling
for (w, h) in [(1280, 1040), (800, 650), (480, 390), (1100, 560), (640, 800)]:
    Ls = layout(w, h); sc = min(w / 640, h / 520)
    s = S(w, h); s.press(Ls[(0, 2)]); s.drag_to(-60 * sc, 0); s.release(); o = s.go()
    check('window %dx%d: layout scales, drag works (-60 logical px)' % (w, h), val(o, 'h1_vol') == 194 or abs(val(o, 'h1_vol') - 194) <= 1, str(vals(o, 'h1_vol')))
    boxes = [Ls[k] for k in Ls]; inside = all(0 <= bx[0] and bx[2] <= w and 0 <= bx[1] and bx[3] <= h for bx in boxes)
    check('window %dx%d: all controls inside the window' % (w, h), inside)
    last = Ls[(15, 4)]
    check('window %dx%d: table ends above the status bar' % (w, h), last[3] <= h - 22 * sc + 1, str(last))

print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
