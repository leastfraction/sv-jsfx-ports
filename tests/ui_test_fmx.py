#!/usr/bin/env python3
"""Tests of the FMX @gfx panel. Runs the REAL @init/@slider/@block/@gfx/@serialize code of SunVox/SunVox_FMX.jsfx in tests/eel/gfx_run
(WDL EEL2) with a scripted mouse (no REAPER here). Checks: the 122 hidden sliders and their SunVox defaults, the Bend range cell, the
custom wave editor (open / close / modal, drawing, buttons, menu, undo points, dirty marking), drag / fine drag /
wheel / double-click / enum click / right-click menus, routing toggles, operator copy / paste / reset, automation + undo
notifications, live apply (@block), and that everything stays inside the window at any size / DPI.
usage: python3 tests/ui_test_fmx.py"""
import os, re, subprocess, sys, json, tempfile
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run')
JSFX = os.path.join(R, 'SunVox/SunVox_FMX.jsfx')
PREP = tempfile.mkdtemp(prefix='fmxui_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), JSFX, PREP], stdout=subprocess.DEVNULL)
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),1(?:\{([^}]*)\})?>(-?)(.*)$', open(JSFX).read(), re.M)
NAMES = [v for n, v, *_ in SL]

def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()
NROUTE = [6, 5, 4, 3, 2, 1]
def layout(w=780, h=620):
    """value cells in framebuffer pixels from an idle frame: ('g', k) header k; ('e', op, col) envelope; ('o', op, col) oscillator;
    ('r', op, k) routing box k (k 0..4 = target op k+2, 5 = Out); also returns all rects of the frame"""
    f = os.path.join(PREP, 'layout.jsonl')
    run(['size %d %d' % (w, h), 'mouse -50 -50 0', 'time 1', 'frame', 'draw ' + f])
    d = [json.loads(l) for l in open(f)]
    tx = [t for t in d if t['t'] == 'text' and t['f'] == 1]
    box = lambda t: (t['x'], t['y'], t['r'], t['b'])
    L = {}
    for k in range(12): L[('g', k)] = box(tx[k])
    i = 12 + 6                                     # skip the 6 operator numbers of the routing diagram
    for o in range(1, 7):
        for c in range(13): L[('e', o, c)] = box(tx[i]); i += 1
    for o in range(1, 7):
        for c in range(8): L[('o', o, c)] = box(tx[i]); i += 1
        for k in range(6 - NROUTE[o - 1], 6): L[('r', o, k)] = box(tx[i]); i += 1
    assert i == len(tx), (i, len(tx))
    return L, [t for t in d if t['t'] == 'rect'], tx
def ctr(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)

class S:
    def __init__(s, w=780, h=620): s.l = ['size %d %d' % (w, h)]; s.t = 10.0; s.pos = (-50, -50)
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
    def go(s): return run(s.l + ['echo --final'] + ['print ' + n for n in NAMES + ['ui_commit', 'ui_drag']])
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
check('144 + 1 hidden sliders (141 controllers of the 6-operator layout + Precision + Bend range + custom wave revision), numbered 1..144 (+ the file slider 145)', [int(n) for n, *_ in SL] == list(range(1, 145)) + [146] and 'slider145:/FMXWaves:none:' in open(JSFX).read())
check('all sliders hidden in the default panel (- prefix)', all(x[6] == '-' for x in SL))
D = {v: int(d) for n, v, d, *_ in SL}
check('SunVox defaults: volume 16384, 44100 Hz, 4 voices, mono, ADSR smooth 2, noise filter off, env gain 1000, official precision',
      (D['sv_vol'], D['sv_srate'], D['sv_poly'], D['sv_stereo'], D['sv_smooth'], D['sv_nfilter'], D['sv_envgain'], D['sv_prec']) == (16384, 5, 4, 0, 2, 32768, 1000, 2))
check('SunVox default sound: op5 -> op6 -> out (op 1..4 off), op6 sustain on, sine waves, vel sens 64',
      [D['o%d_out' % o] for o in range(1, 6)] == [0, 0, 0, 0, 2] and D['o6_sus'] == 1 and D['o5_sus'] == 0 and
      all(D['o%d_wave' % o] == 6 and D['o%d_vel' % o] == 64 for o in range(1, 7)))
check('output-mode ranges 63 / 31 / 15 / 7 / 3 (only higher operators)', [int(x[4]) for x in SL if x[1].endswith('_out')] == [63, 31, 15, 7, 3])

L, rects, tx = layout()
o = run(['size 780 620', 'time 1', 'frame', 'print ui_commit'])
check('idle frame: no notifications, nothing to apply', not ev(o) and val(o, 'ui_commit') == 0)

# ---------------------------------------------------------------- drag
s = S(); b = L[('e', 5, 0)]                       # op5 volume 32768
s.press(b); s.drag_to(-50, 0); s.add('print o5_vol', 'print ui_commit', 'echo --released'); s.release(); s.add('block', 'print ui_commit')
o = s.go(); i = o.index('--released')
check('drag left 50 px on op5 volume: 32768 - 50*32768/250 = 26214', vals(o, 'o5_vol')[0] == 26214, str(vals(o, 'o5_vol')))
check('during drag: slider_automate only, change queued for @block (live)', all('automate o5_vol 0' in e for e in ev(o[:i])) and len(ev(o[:i])) >= 1
      and vals(o, 'ui_commit')[0] == 1, str(ev(o[:i])))
e = ev(o[i:])
check('on release: touch ended, sliderchange + one undo point', 'EV automate o5_vol 1' in e and 'EV sliderchange o5_vol' in e and e[-1] == 'EV sliderchange -1'
      and e.count('EV sliderchange -1') == 1, str(e))
check('@block applies the edit (ui_commit cleared)', vals(o, 'ui_commit')[-1] == 0)
s = S(); s.press(b, 1 + 8); s.drag_to(-50, 0, 1 + 8); s.release(); o = s.go()
check('Shift-drag is fine (x0.1): -50 px -> -655', val(o, 'o5_vol') == 32768 - 655, str(vals(o, 'o5_vol')))
s = S(); s.press(b, 1 + 4); s.drag_to(-50, 0, 1 + 4); s.release(); o = s.go()
check('Ctrl-drag is fine too', val(o, 'o5_vol') == 32768 - 655, str(vals(o, 'o5_vol')))
s = S(); s.press(L[('e', 4, 1)]); s.drag_to(0, -25); s.release(); o = s.go()
check('drag up on op4 attack (0..10000 ms): +25 px -> 100 + 1000', val(o, 'o4_a') == 1100, str(vals(o, 'o4_a')))
s = S(); s.press(L[('o', 4, 3)]); s.drag_to(-900, 0); s.release(); o = s.go()
check('values clamp to the slider range (freq mul -> 0)', val(o, 'o4_fmul') == 0)
s = S(); s.press(b); s.release(); o = s.go()
check('click without change: no automation, no undo point', not ev(o), str(ev(o)))

# ---------------------------------------------------------------- wheel
s = S(); x, y = ctr(L[('o', 4, 3)]); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 120); s.add('print o4_fmul', 'print ui_drag')
s.frame(x, y, 0, 0, dt=0.1); s.add('print ui_drag'); s.frame(x, y, 0, 0, dt=0.5); s.add('print ui_drag'); o = s.go()
check('wheel up x2 on freq mul: +0.100 per tick', vals(o, 'o4_fmul')[0] == 1200, str(vals(o, 'o4_fmul')))
check('wheel gesture ends 0.4 s after the last tick with one undo point', vals(o, 'ui_drag') == [1, 1, 0] and ev(o)[-1] == 'EV sliderchange -1'
      and ev(o).count('EV sliderchange -1') == 1, str(vals(o, 'ui_drag')))
s = S(); x, y = ctr(L[('o', 5, 4)]); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); s.add('print o5_cpitch'); o = s.go()
check('wheel on const pitch: one semitone (64)', val(o, 'o5_cpitch') == 64)
s = S(); x, y = ctr(L[('o', 5, 4)]); s.frame(x, y, 8); s.frame(x, y, 8, -120); s.frame(x, y, 8, 0, dt=0.6); o = s.go()
check('Shift+wheel = 1 unit', val(o, 'o5_cpitch') == -1)

# ---------------------------------------------------------------- double click, enums
s = S(); s.press(b); s.drag_to(-60, 0, steps=1); s.release(); s.press(b); s.release(); o = s.go()
check('double-click resets to the default (op5 volume 32768)', val(o, 'o5_vol') == 32768, str(vals(o, 'o5_vol')))
s = S(); s.press(L[('o', 5, 0)]); s.release(); o = s.go()
check('enum click: waveform sin -> hsin, automation + undo', val(o, 'o5_wave') == 7 and 'EV sliderchange -1' in o)
s = S(); s.press(L[('o', 5, 7)], 1 + 8); s.release(); o = s.go()
check('Shift+click on mod type wraps phase -> max abs', val(o, 'o5_mod') == 11)
s = S(); s.press(L[('e', 6, 8)]); s.release(); o = s.go()
check('op6 sustain on -> repeat', val(o, 'o6_sus') == 2)

# ---------------------------------------------------------------- menus
s = S(); s.add('menu 6'); s.press(L[('e', 3, 5)], 2); s.release(); o = s.go()
check('right-click menu on attack curve: item 6 = sin (5)', val(o, 'o3_ac') == 5 and any('EV menu !linear|exp1|' in e for e in o), str([e for e in o if 'menu' in e]))
s = S(); s.add('menu 3'); s.press(L[('e', 1, 2)], 2); s.release(); o = s.go()
check('numeric menu: Maximum (decay 10000)', val(o, 'o1_d') == 10000)
s = S(); s.add('menu 0'); s.press(b, 2); s.release(); o = s.go()
check('cancelled menu changes nothing', val(o, 'o5_vol') == 32768 and not [e for e in ev(o) if 'automate' in e])

# ---------------------------------------------------------------- routing
s = S(); s.press(L[('r', 1, 2)]); s.release(); s.press(L[('r', 1, 5)]); s.release(); o = s.go()
check('routing: op1 -> op4 and op1 -> Out = bits 3 + 0 = 9', val(o, 'o1_out') == 9, str(vals(o, 'o1_out')))
s = S(); s.press(L[('r', 5, 4)]); s.release(); o = s.go()
check('routing: clicking op5 -> 6 again turns it off (0)', val(o, 'o5_out') == 0)
check('routing: op6 has only Out, op1 has 2,3,4,5,6,Out', ('r', 6, 5) in L and ('r', 6, 4) not in L and all(('r', 1, k) in L for k in range(6)))

# ---------------------------------------------------------------- operator menu (copy / paste / reset)
opnum = [t for t in tx]                           # operator number cells are font 3: find via the env row geometry
def opbox(op): e = L[('e', op, 0)]; return (e[0] - 26, e[1], e[0] - 4, e[3])
s = S(); s.add('menu 3'); s.press(opbox(4), 2); s.release(); s.add('menu 4'); s.press(opbox(2), 2); s.release(); o = s.go()
check('copy op4 + paste into op2 keeps the output routing of op2', val(o, 'o2_out') == 0 and val(o, 'o2_vol') == 32768)
s = S(); s.press(L[('o', 4, 6)]); s.drag_to(40, 0); s.release(); s.add('menu 3'); s.press(opbox(4), 2); s.release(); s.add('echo --paste', 'menu 4'); s.press(opbox(1), 2); s.release(); o = s.go()
fb = val(o, 'o4_fb'); e2 = ev(o[o.index('--paste'):])
check('paste copies every parameter (feedback %d) in ONE undo point' % fb, fb > 0 and val(o, 'o1_fb') == fb and e2.count('EV sliderchange -1') == 1, str(e2))
s = S(); s.press(L[('e', 3, 1)]); s.drag_to(30, 0); s.release(); s.press(L[('o', 3, 0)]); s.release(); s.add('echo --reset', 'menu 2'); s.press(opbox(3), 2); s.release(); o = s.go()
check('reset operator restores its defaults in one undo point', val(o, 'o3_a') == 100 and val(o, 'o3_wave') == 6 and ev(o[o.index('--reset'):]).count('EV sliderchange -1') == 1)

# ---------------------------------------------------------------- header
s = S(); s.press(L[('g', 10)]); s.release(); o = s.go()
check('header Precision cycles 2 -> 0', val(o, 'sv_prec') == 0)
s = S(); s.press(L[('g', 1)]); s.drag_to(40, 0); s.release(); o = s.go()
check('header Panning drag (-128..128): +40 px -> +41', val(o, 'sv_pan_ui') == 41, str(vals(o, 'sv_pan_ui')))
s = S(); s.press(L[('g', 2)]); s.release(); o = s.go()
check('header Sample rate cycles 44100 -> native', val(o, 'sv_srate') == 6)
s = S(); s.press(L[('g', 9)]); s.drag_to(0, -10); s.release(); o = s.go()
check('header Env gain drag', val(o, 'sv_envgain') == 1000 + 320, str(vals(o, 'sv_envgain')))
# every cell writes its own slider
ok = []
for op in range(1, 7):
    for c in range(13):
        nm = NAMES[9 + c * 6 + op - 1]
        s = S(); s.add('menu 3'); s.press(L[('e', op, c)], 2); s.release(); o = s.go()
        if [e for e in ev(o) if 'automate' in e and nm not in e] or (int(SL[9 + c * 6 + op - 1][4]) != D[nm] and val(o, nm) == D[nm]): ok.append(nm)
    for c in range(8):
        nm = NAMES[9 + (13 + c) * 6 + op - 1]
        s = S(); s.add('menu 3'); s.press(L[('o', op, c)], 2); s.release(); o = s.go()
        if [e for e in ev(o) if 'automate' in e and nm not in e]: ok.append(nm)
check('all 105 table cells are wired to their own slider (menu "Maximum" / last item)', not ok, str(ok))

# ---------------------------------------------------------------- sizes / DPI
for (w, h) in [(780, 620), (1620, 1240), (1200, 600), (600, 431), (500, 700), (2340, 1860)]:
    Ls, rs, _ = layout(w, h); sc = min(w / 780, h / 620)
    bad = [r for r in rs if r['x'] < 0 or r['y'] < 0 or r['x'] + r['w'] > w + 0.5 or r['y'] + r['h'] > h + 0.5]
    check('window %dx%d: every drawn rectangle inside the window' % (w, h), not bad, str(bad[:3]))
    tb = [Ls[k] for k in Ls]
    check('window %dx%d: every control inside, table above the status bar' % (w, h),
          all(0 <= q[0] and q[2] <= w and 0 <= q[1] and q[3] <= h - 22 * sc + 1 for q in tb))
    s = S(w, h); s.press(Ls[('e', 5, 0)]); s.drag_to(-50 * sc, 0); s.release(); o = s.go()
    check('window %dx%d: drag scales with the window (-50 logical px)' % (w, h), abs(val(o, 'o5_vol') - 26214) <= 132, str(vals(o, 'o5_vol')))

# ================================================================ Bend range cell, custom wave editor
check('Bend range: slider 121, default 2, 0..24 semitones, hidden', (D['sv_bendrange'], [x for x in SL if x[1] == 'sv_bendrange'][0][3:5]) == (2, ('0', '24')))
Lg = lambda k, w=780, h=620: layout(w, h)[0][('g', k)]
s = S(); s.press(Lg(11)); s.drag_to(25, 0); s.release(); o = s.go()
check('header Bend range drag: +25 px of 250 -> +2.4 -> 4 st', val(o, 'sv_bendrange') == 4, str(vals(o, 'sv_bendrange')))
s = S(); x, y = ctr(Lg(11)); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('Bend range wheel: +1 semitone per tick', val(o, 'sv_bendrange') == 3)
s = S(); s.add('menu 3'); s.press(Lg(11), 2); s.release(); o = s.go()
check('Bend range right-click menu: Maximum = 24', val(o, 'sv_bendrange') == 24)
s = S(); s.press(Lg(11)); s.drag_to(40, 0, steps=1); s.release(); s.press(Lg(11)); s.release(); o = s.go()
check('Bend range double-click: back to 2', val(o, 'sv_bendrange') == 2)
check('Bend range cell shows "2 st"', any(t['s'] == '2 st' for t in layout()[2]))
def texts(lines):
    f = os.path.join(PREP, 'tx.jsonl'); run(lines + ['draw ' + f]); return [json.loads(l) for l in open(f) if '"text"' in l]
check('title bar shows the live bend ("bend 1.50 st")', any('bend 1.50 st' in t['s'] for t in texts(['size 780 620', 'time 1', 'eval PBC[0] = 1.5;', 'mouse -9 -9 0', 'frame'])))
check('no bend text at centre', not any('bend' in t['s'] for t in texts(['size 780 620', 'time 1', 'mouse -9 -9 0', 'frame'])))

def geo(w=780, h=620):                                  # custom wave editor geometry in pixels (logical: panel 640 x 400 at y 34)
    k = min(w / 780, h / 620); lw = w / k; px = (lw - 640) / 2; py = 34
    G = dict(k=k, px=px, py=py, area=(px + 12, py + 62, 616, 280), btn=(176, 3, 132, 18),
             reset=(px + 12, py + 32, 54, 22), clear=(px + 72, py + 32, 50, 22), smooth=(px + 128, py + 32, 58, 22), norm=(px + 192, py + 32, 72, 22),
             inv=(px + 270, py + 32, 52, 22), rev=(px + 328, py + 32, 60, 22), close=(px + 610, py + 5, 22, 20), cap=(px + 12 + 394 + 92, py + 32, px + 640 - 12 - (px + 12 + 394 + 92), 22))
    return G
def pxbox(b, k): return (b[0] * k, b[1] * k, (b[0] + b[2]) * k, (b[1] + b[3]) * k)
def area_pt(G, i, v):                                    # pixel position of point i (centre) at value v
    ax, ay, aw, ah = G['area']; return ((ax + aw * (i + 0.5) / 256) * G['k'], (ay + ah * (1 - v) / 2) * G['k'])
EDIT = ['eval ui_cwopen = 1; ui_cwjust = 1;']
def opened(w=780, h=620):
    s = S(w, h); s.add(*EDIT); s.frame(-9, -9, 0); return s
CK = ['print ck0', 'print ck1', 'print ck2', 'print ck3', 'print ck4', 'print ui_cwopen', 'print sv_cwrev']
def chk(*exprs): return ['eval ' + '; '.join('ck%d = %s' % (i, e) for i, e in enumerate(exprs)) + ';'] + CK[:len(exprs)]
G = geo(); k = G['k']
s = S(); s.press(pxbox(G['btn'], k)); s.add('print ui_cwopen'); s.release(); s.press(pxbox(G['btn'], k)); s.add('print ui_cwopen'); o = s.go()
check('title-bar "Custom wave" button opens and closes the editor', vals(o, 'ui_cwopen') == [1, 0], str(vals(o, 'ui_cwopen')))
s = S(); s.add('host o3_wave 0'); L3, _, _ = layout(); s = S(); s.add('host o3_wave 0')
pic = lambda o_, w=780, h=620: (lambda r, kk: (r[2] + 3 * kk, r[1], r[2] + 3 * kk + 96 * kk, r[3]))(layout(w, h)[0][('r', o_, 5)], min(w / 780, h / 620))
s.press(pic(3)); s.add('print ui_cwopen'); o = s.go()
check('click on the picture of an operator whose waveform is custom opens the editor', val(o, 'ui_cwopen') == 1)
s = S(); s.press(pic(2)); s.add('print ui_cwopen'); o = s.go()
check('click on a picture of a non-custom waveform does nothing', val(o, 'ui_cwopen') == 0 and not ev(o))
rb = L[('g', 3)]; pg = geo(); inside = pg['px'] * pg['k'] < rb[0] and rb[2] < (pg['px'] + 640) * pg['k'] and rb[3] < (pg['py'] + 62) * pg['k']
s = opened(); s.press(rb); s.drag_to(40, 0); s.release(); x_, y_ = ctr(rb); s.frame(x_, y_, 0, 120); s.frame(x_, y_, 0, 0, dt=0.6); o = s.go()
check('editor open: the header controls under the panel are inert (Polyphony drag / wheel do nothing, no automation)', inside and val(o, 'sv_poly') == 4 and not ev(o), str((inside, ev(o))))
s = opened(); s.press(L[('e', 5, 0)]); s.drag_to(-50, 0); s.release(); o = s.go()
check('a click outside the panel only closes it (the volume cell below is not touched)', val(o, 'o5_vol') == 32768 and val(o, 'ui_commit') == 0 and not ev(o), str(ev(o)))
# drawing: one gesture
s = opened(); p0 = area_pt(G, 10, 0.5); p1 = area_pt(G, 20, -0.5)
s.frame(p0[0], p0[1], 0); s.frame(p0[0], p0[1], 1)
for i in range(1, 11): s.frame(p0[0] + (p1[0] - p0[0]) * i / 10, p0[1] + (p1[1] - p0[1]) * i / 10, 1)
s.add('echo --released'); s.release(); s.add(*chk('CW[10]', 'CW[15]', 'CW[20]', 'CW[9]', 'CW[256] - CW[0]')); o = s.go(); i = o.index('--released')
check('draw a stroke from (point 10, +0.5) to (point 20, -0.5): end points exact, line in between', val(o, 'ck0') == 0.5 and val(o, 'ck2') == -0.5 and abs(val(o, 'ck1')) < 0.06 and val(o, 'ck3') == 0 and val(o, 'ck4') == 0,
      str([val(o, 'ck%d' % q) for q in range(5)]))
check('drawing: ONE slider_automate on the hidden revision slider during the stroke (project becomes dirty)', [e for e in ev(o[:i]) if 'automate' in e] == ['EV automate sv_cwrev 0'], str(ev(o[:i])))
e = ev(o[i:])
check('end of the stroke: touch ended + sliderchange + exactly one undo point; revision +1', e == ['EV automate sv_cwrev 1', 'EV sliderchange sv_cwrev', 'EV sliderchange -1'] and val(o, 'sv_cwrev') == 1, str(e))
# drawing at HiDPI / other window sizes hits the same points
for (w, h) in [(1620, 1240), (1200, 600), (600, 431)]:
    Gx = geo(w, h); s = opened(w, h); p = area_pt(Gx, 100, -0.75); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 1); s.release(); s.add(*chk('CW[100]')); o = s.go()
    check('draw at %dx%d hits point 100 / value -0.75 (got %.4f)' % (w, h, val(o, 'ck0')), abs(val(o, 'ck0') + 0.75) < 0.004)
# double-click -> sine, buttons, menu
s = opened(); p = area_pt(G, 40, 0.2); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 1); s.release(); s.frame(p[0], p[1], 1); s.release()
s.add(*chk('CW[64]', 'CW[0]', 'CW[128]', 'CW[192]')); o = s.go()
check('double-click in the drawing area resets to the sine (CW[64] = %.3f, CW[192] = %.3f)' % (val(o, 'ck0'), val(o, 'ck3')), abs(val(o, 'ck0') - 1) < 1e-3 and abs(val(o, 'ck1')) < 1e-3 and abs(val(o, 'ck3') + 1) < 1e-3 and 'EV sliderchange -1' in o)
def press_btn(name, pre=()):
    s = opened(); s.add(*pre); s.press(pxbox(G[name], k)); s.release(); return s
WAVE = 'eval j = 0; loop(256, CW[j] = (j % 2 ? 0.5 : -0.5) * (1 - j / 300); j += 1; ); CW[256] = CW[0];'
s = press_btn('clear', [WAVE]); s.add(*chk('CW[3] + CW[4] + CW[255] + CW[256]')); o = s.go()
check('Clear button: all points 0, ONE undo point, revision +1', val(o, 'ck0') == 0 and ev(o).count('EV sliderchange -1') == 1 and val(o, 'sv_cwrev') == 1, str(ev(o)))
s = press_btn('smooth', [WAVE]); s.add(*chk('abs(CW[100])', 'abs(CW[101])')); o = s.go()
check('Smooth button: the +-0.5 zigzag is flattened (|CW[100]| = %.3f)' % val(o, 'ck0'), val(o, 'ck0') < 0.1 and ev(o).count('EV sliderchange -1') == 1)
s = press_btn('norm', ['eval j = 0; loop(256, CW[j] = 0.2 * sin(j * 0.05); j += 1; ); CW[256] = CW[0];']); s.add('eval pk = 0; j = 0; loop(256, pk = max(pk, abs(CW[j])); j += 1; );', 'print pk'); o = s.go()
check('Normalize button: peak becomes 1', abs(val(o, 'pk') - 1) < 1e-4)
s = press_btn('inv', [WAVE]); s.add(*chk('CW[7]', 'CW[8]')); o = s.go()
check('Invert button negates the wave (CW[7] = %.4f, was -0.5 * (1 - 7/300) ... odd points +0.5 * (1 - j/300))' % val(o, 'ck0'), abs(val(o, 'ck0') + 0.5 * (1 - 7 / 300)) < 1e-3 and abs(val(o, 'ck1') - 0.5 * (1 - 8 / 300)) < 1e-3)
s = press_btn('rev', ['eval j = 0; loop(256, CW[j] = j / 256; j += 1; ); CW[256] = CW[0];']); s.add(*chk('CW[0]', 'CW[255]', 'CW[100]')); o = s.go()
check('Reverse button mirrors the wave (CW[0] = 255/256, CW[255] = 0)', abs(val(o, 'ck0') - 255 / 256) < 1e-4 and abs(val(o, 'ck1')) < 1e-4 and abs(val(o, 'ck2') - 155 / 256) < 1e-4)
s = press_btn('reset', [WAVE]); s.add(*chk('CW[64]')); o = s.go()
check('Reset button: sine', abs(val(o, 'ck0') - 1) < 1e-3)
s = opened(); s.add('menu 10'); p = area_pt(G, 50, 0); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 2); s.release(); s.add(*chk('abs(CW[100] - WT[2 * 257 + 100]) + abs(CW[256] - CW[0])', 'abs(CW[100]) > 0.01')); o = s.go()
check('right-click menu "Copy: saw" copies base waveform 3 (menu string listed)', val(o, 'ck0') == 0 and val(o, 'ck1') == 1 and any('EV menu Reset (sine)|Clear|Smooth|Normalize|Remove DC offset|Invert|Reverse|Copy: triangle' in e for e in o) and ev(o).count('EV sliderchange -1') == 1, str([e for e in o if 'menu' in e]))
s = opened(); s.add('menu 5', WAVE.replace('(j % 2 ? 0.5 : -0.5) * (1 - j / 300)', '0.3 + 0.2 * sin(j * 0.1)')); p = area_pt(G, 50, 0); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 2); s.release()
s.add('eval m = 0; j = 0; loop(256, m += CW[j]; j += 1; );', 'print m'); o = s.go()
check('menu "Remove DC offset": mean of the wave becomes 0 (%.4f)' % val(o, 'm'), abs(val(o, 'm')) < 0.01)
# closing
s = opened(); s.add('key 27'); s.frame(-9, -9, 0); s.add('print ui_cwopen'); o = s.go(); check('Esc closes the editor', val(o, 'ui_cwopen') == 0)
s = press_btn('close'); s.add('print ui_cwopen'); o = s.go(); check('X button closes the editor', val(o, 'ui_cwopen') == 0)
s = opened(); s.press((10, 300, 10, 300)); s.add('print ui_cwopen'); o = s.go(); check('click outside the panel closes it', val(o, 'ui_cwopen') == 0)
s = opened(); s.frame(G['px'] * k + 300, (G['py'] + 389) * k, 0); s.frame(G['px'] * k + 300, (G['py'] + 389) * k, 1); s.release(); s.add('print ui_cwopen'); o = s.go()
check('click on the help text inside the panel keeps it open, nothing changes', val(o, 'ui_cwopen') == 1 and not ev(o))
# capture cell inside the editor = slider 7
s = opened(); s.press(pxbox(G['cap'], k)); s.release(); o = s.go()
check('the "Capture input" cell in the editor is the Input > Wave slider (off -> single cycle)', val(o, 'sv_capture') == 1)
# hover text and layout with the editor open
tx_ = texts(['size 780 620', 'time 1'] + EDIT + ['mouse %g %g 0' % area_pt(G, 33, 0.5), 'frame', 'frame'])
check('hovering the drawing area shows "point 33" in the status bar', any(t['s'].startswith('Custom waveform: point 33 =') for t in tx_), str([t['s'] for t in tx_ if 'point' in t['s']]))
check('editor text: title, usage line and all three help lines are drawn', all(any(t['s'].startswith(x) for t in tx_) for x in ['Custom waveform', '256 points. Used by operators:', 'Drag with the left', 'Files: pick a .wav', 'Whole file = one cycle']))
for (w, h) in [(780, 620), (1620, 1240), (1200, 600), (600, 431), (500, 700), (2340, 1860)]:
    f = os.path.join(PREP, 'ed.jsonl'); run(['size %d %d' % (w, h), 'time 1'] + EDIT + ['mouse -50 -50 0', 'frame', 'frame', 'draw ' + f]); d = [json.loads(l) for l in open(f)]
    bad = [r for r in d if r['t'] == 'rect' and (r['x'] < 0 or r['y'] < 0 or r['x'] + r['w'] > w + 0.5 or r['y'] + r['h'] > h + 0.5)]
    Gx = geo(w, h); kk = Gx['k']; ax, ay, aw, ah = Gx['area']
    check('window %dx%d with the editor open: everything inside, panel above the status bar' % (w, h), not bad and (Gx['py'] + 400) * kk <= h - 22 * kk + 0.5 and
          max(r['x'] + r['w'] for r in d if r['t'] == 'rect' and r['c'][3] >= 1 and r['y'] < h - 22 * kk - 1) <= w + 0.5, str(bad[:2]))
# @serialize is part of the panel's plugin: a drawn wave survives a save / load (checksum)
s = opened(); p0 = area_pt(G, 30, 0.9); p1 = area_pt(G, 60, -0.9); s.frame(p0[0], p0[1], 0); s.frame(p0[0], p0[1], 1); s.drag_to(p1[0] - p0[0], p1[1] - p0[1], steps=8); s.release()
s.add('serialize write ' + os.path.join(PREP, 'ui_state.bin'), 'eval a1 = CW[40]; j = 0; loop(257, CW[j] = 0; j += 1; );', 'serialize read ' + os.path.join(PREP, 'ui_state.bin'), 'eval a2 = CW[40];', 'print a1', 'print a2'); o = s.go()
check('drawn wave -> @serialize write -> clear -> @serialize read: restored (CW[40] = %.4f)' % val(o, 'a1'), val(o, 'a1') == val(o, 'a2') and val(o, 'a1') != 0)

# ---------------------------------------------------------------- DX algorithm picker (title line of the routing diagram)
SRC = open(JSFX).read()
ALGM = {int(i): int(v) for i, v in re.findall(r'ALGM\[(\d+)\]=(\d+);', SRC)}; ALGF = {int(i): int(v) for i, v in re.findall(r'ALGF\[(\d+)\]=(\d+);', SRC)}
PK = (634, 33, 764, 48)                                   # logical = pixels at 780 x 620
LEFT = (PK[0], PK[1], PK[0] + 14, PK[3]); RIGHT = (PK[2] - 14, PK[1], PK[2], PK[3]); MID = (PK[0] + 30, PK[1], PK[2] - 30, PK[3])
def masks(o): return [int(val(o, 'o%d_out' % k)) for k in range(1, 6)]
def amask(a): return [ALGM[(a - 1) * 8 + i] for i in range(5)]
tt = lambda pre: [t['s'] for t in texts(['size 780 620', 'time 1'] + pre + ['mouse -9 -9 0', 'frame', 'frame'])]
check('default routing is not a DX algorithm: picker shows "custom"', 'DX algorithm: custom' in tt([]))
s = S(); s.press(RIGHT); s.release(); o = s.go()
check('">" from custom picks DX algorithm 1: masks %s, one undo point' % masks(o), masks(o) == amask(1) == [32, 16, 8, 1, 2] and ev(o).count('EV sliderchange -1') == 1, str(ev(o)))
check('... and the picker then shows "DX algorithm 1"', 'DX algorithm 1' in tt(['host o1_out 32', 'host o2_out 16', 'host o3_out 8', 'host o4_out 1', 'host o5_out 2']))
s = S(); s.press(RIGHT); s.release(); s.press(RIGHT); s.release(); s.press(LEFT); s.release(); s.press(LEFT); s.release(); o = s.go()
check('> > < < : 1 -> 2 -> 1 -> 32 (wraps)', masks(o) == amask(32) == [1, 1, 1, 1, 1], str(masks(o)))
s = S(); s.add('host o2_fb 5000'); s.add('menu 3'); s.press(MID); s.release(); o = s.go()
check('list (click the name) -> DX algorithm 2: routing set, feedback 5000 moved to its feedback op (DX op 2 = op 5)',
      masks(o) == amask(2) and ALGF[1] == 5 and val(o, 'o5_fb') == 5000 and val(o, 'o2_fb') == 0 and ev(o).count('EV sliderchange -1') == 1, str((masks(o), ev(o)[-3:])))
s = S(); s.add('menu 17'); s.press(PK, 2); s.release(); o = s.go()
check('right-click list -> DX algorithm 16 (one carrier: only op 6 -> Out)', masks(o) == amask(16) and all((m & 1) == 0 for m in masks(o)), str(masks(o)))
pre = ['host o%d_out %d' % (k + 1, m) for k, m in enumerate(amask(5))]
check('editing the routing afterwards shows "custom" again', 'DX algorithm 5' in tt(pre) and 'DX algorithm: custom' in tt(pre + ['host o1_out 33']))
check('the 32 algorithms are 32 distinct (routing, feedback op) pairs', len({tuple(amask(a)) + (ALGF[a - 1],) for a in range(1, 33)}) == 32)
s = S(); x, y = ctr(MID); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('wheel on the picker steps the algorithm (custom -> 1)', masks(o) == amask(1))

# ---------------------------------------------------------------- de-click toggle (title bar)
DC = (314, 3, 400, 21)
check('de-click slider 146 defaults to on (1)', D['sv_declick'] == 1)
check('title bar shows "De-click: on"', 'De-click: on' in tt([]))
s = S(); s.press(DC); s.release(); o = s.go()
check('click on the de-click button turns it off, one undo point', val(o, 'sv_declick') == 0 and ev(o).count('EV sliderchange -1') == 1, str(ev(o)))
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
