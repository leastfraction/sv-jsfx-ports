#!/usr/bin/env python3
"""Tests of the Generator @gfx panel. Runs the REAL @init/@slider/@block/@gfx/@serialize code of SunVox/SunVox_Generator.jsfx in tests/eel/gfx_run
(WDL EEL2) with a scripted mouse (no REAPER here). Checks: the 15 hidden sliders (the 13 old ones unchanged vs the previous version), the
Bend range cell, the drawn-wave editor (open / close / modal, drawing, buttons, menu, undo points, dirty marking), the waveform
type buttons, drag / fine drag / wheel / double-click / enum click / right-click menus, automation + undo notifications, live apply
(@block), the pictures' captions, and that everything stays inside the window at any size / DPI.
usage: python3 tests/ui_test_generator.py"""
import os, re, subprocess, sys, json, tempfile, math
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run')
JSFX = os.path.join(R, 'SunVox/SunVox_Generator.jsfx'); JSFX_OLD = os.path.join(T, 'baseline_generator_v1/SunVox_Generator_v1.jsfx')
PREP = tempfile.mkdtemp(prefix='genui_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), JSFX, PREP], stdout=subprocess.DEVNULL)
SLRE = r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),1(?:\{([^}]*)\})?>(-?)(.*)$'
SL = re.findall(SLRE, open(JSFX).read(), re.M); SLO = re.findall(SLRE, open(JSFX_OLD).read(), re.M)
NAMES = [v for n, v, *_ in SL]
W0, H0 = 720, 380

def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()
GRID = [1, 2, 3, 6, 7, 4, 5, 8, 9, 10, 11, 12, 14, 13, None]       # slider number per grid cell, row by row (None = the Edit button)
def box(t): return (t['x'], t['y'], t['r'], t['b'])
def layout(w=W0, h=H0, pre=()):
    """controls in framebuffer pixels from an idle frame: ('c', slider number), 'edit', ('t', k) type button k; also all rects"""
    f = os.path.join(PREP, 'layout.jsonl')
    run(['size %d %d' % (w, h)] + list(pre) + ['mouse -50 -50 0', 'time 1', 'frame', 'draw ' + f])
    d = [json.loads(l) for l in open(f)]
    sc = min(w / W0, h / H0)
    tx = [t for t in d if t['t'] == 'text' and t['f'] == 1]
    assert len(tx) == 15, len(tx)
    L = {}
    for k, id_ in enumerate(GRID): L[('c', id_) if id_ else 'edit'] = box(tx[k])
    ty = [t for t in d if t['t'] == 'text' and t['f'] == 2 and abs(t['y'] - 46 * sc) < 12 * sc and t['s'] in ('triangle', 'saw', 'square', 'noise', 'drawn', 'sin', 'hsin', 'asin', 'psin')]
    assert len(ty) == 9, [t['s'] for t in ty]
    for k, t in enumerate(ty): L[('t', k)] = box(t)
    return L, [t for t in d if t['t'] == 'rect'], [t for t in d if t['t'] == 'text']
def ctr(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
def pics(w=W0, h=H0):
    k = min(w / W0, h / H0); lw_ = w / k; lh_ = h / k
    gy = lh_ - 22 - 8 - 14 - 120 - 4; ah = gy - 8 - 30; lwid = math.floor((lw_ - 20) * 0.62)
    return dict(k=k, wave=(10 * k, 70 * k, (10 + lwid) * k, (70 + ah - 40) * k), env=((10 + lwid + 10) * k, 46 * k, (lw_ - 10) * k, (46 + ah - 16) * k))

class S:
    def __init__(s, w=W0, h=H0): s.l = ['size %d %d' % (w, h)]; s.t = 10.0; s.pos = (-50, -50)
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
def texts(lines):
    f = os.path.join(PREP, 'tx.jsonl'); run(lines + ['draw ' + f]); return [json.loads(l) for l in open(f) if '"text"' in l]

# ---------------------------------------------------------------- sliders
check('15 hidden sliders numbered 1..15 + the visible wave file slider 16', [int(n) for n, *_ in SL] == list(range(1, 16)) and 'slider16:/FMXWaves:none:' in open(JSFX).read())
check('all 15 sliders hidden in the default panel (- prefix)', all(x[6] == '-' for x in SL))
old = [(n, v, d, a, b, lab, nm) for n, v, d, a, b, lab, _, nm in SLO]; new = [(n, v, d, a, b, lab, nm) for n, v, d, a, b, lab, _, nm in SL[:13]]
check('the 13 sliders of the previous version keep number, variable, default, range, enum labels and name (old projects / presets / automation still map)', old == new and len(old) == 13, str([(x, y) for x, y in zip(old, new) if x != y]))
D = {v: int(d) for n, v, d, *_ in SL}
check('SunVox defaults: volume 128, triangle, pan 0, attack/release 0, poly 8, mono, sustain on, FM 0, duty 511, bend range 2, bit-exact',
      (D['sv_vol'], D['sv_type'], D['sv_pan_ui'], D['sv_attack'], D['sv_release'], D['sv_poly'], D['sv_mode'], D['sv_sustain'], D['sv_fm'], D['sv_duty'], D['sv_bendrange'], D['sv_prec']) ==
      (128, 0, 0, 0, 0, 8, 1, 1, 0, 511, 2, 0))
L, rects, tx = layout()
o = run(['size %d %d' % (W0, H0), 'time 1', 'frame', 'print ui_commit'])
check('idle frame: no notifications, nothing to apply', not ev(o) and val(o, 'ui_commit') == 0)
check('15 value cells (14 sliders + Edit button) and 9 waveform buttons found', len(L) == 15 + 9)

# ---------------------------------------------------------------- drag
b = L[('c', 1)]                                          # volume 0..256
s = S(); s.press(b); s.drag_to(-50, 0); s.add('print sv_vol', 'print ui_commit', 'echo --released'); s.release(); s.add('block', 'print ui_commit', 'print ctl_vol')
o = s.go(); i = o.index('--released')
check('drag left 50 px on volume: 128 - 50*256/250 = 77', vals(o, 'sv_vol')[0] == 77, str(vals(o, 'sv_vol')))
check('during drag: slider_automate only, change queued for @block (live)', all('automate sv_vol 0' in e for e in ev(o[:i])) and len(ev(o[:i])) >= 1 and vals(o, 'ui_commit')[0] == 1, str(ev(o[:i])))
e = ev(o[i:])
check('on release: touch ended, sliderchange + one undo point', 'EV automate sv_vol 1' in e and 'EV sliderchange sv_vol' in e and e[-1] == 'EV sliderchange -1' and e.count('EV sliderchange -1') == 1, str(e))
check('@block applies the edit (ui_commit cleared, ctl_vol = 77: the sound follows the drag)', vals(o, 'ui_commit')[-1] == 0 and vals(o, 'ctl_vol')[-1] == 77)
s = S(); s.press(b, 1 + 8); s.drag_to(-50, 0, 1 + 8); s.release(); o = s.go()
check('Shift-drag is fine (x0.1): -50 px -> 128 - 5.12 = 123', val(o, 'sv_vol') == 123, str(vals(o, 'sv_vol')))
s = S(); s.press(b, 1 + 4); s.drag_to(-50, 0, 1 + 4); s.release(); o = s.go()
check('Ctrl-drag is fine too', val(o, 'sv_vol') == 123)
s = S(); s.press(b, 1 + 8 + 4); s.drag_to(-100, 0, 1 + 8 + 4); s.release(); o = s.go()
check('Shift+Ctrl-drag is x0.01: -100 px -> 128 - 1.02 = 127', val(o, 'sv_vol') == 127, str(vals(o, 'sv_vol')))
s = S(); s.press(L[('c', 4)]); s.drag_to(0, -25); s.release(); o = s.go()
check('drag up on attack (0..512): +25 px -> 51', val(o, 'sv_attack') == 51, str(vals(o, 'sv_attack')))
s = S(); s.press(L[('c', 10)]); s.drag_to(-900, 0); s.release(); o = s.go()
check('values clamp to the slider range (duty cycle -> 0)', val(o, 'sv_duty') == 0)
s = S(); s.press(L[('c', 5)]); s.drag_to(900, 0); s.release(); o = s.go()
check('... and at the top (release -> 512)', val(o, 'sv_release') == 512)
s = S(); s.press(L[('c', 3)]); s.drag_to(40, 0); s.release(); o = s.go()
check('Panning drag (-128..128): +40 px -> +41', val(o, 'sv_pan_ui') == 41, str(vals(o, 'sv_pan_ui')))
s = S(); s.press(b); s.release(); o = s.go()
check('click without change: no automation, no undo point', not ev(o), str(ev(o)))

# ---------------------------------------------------------------- wheel
s = S(); x, y = ctr(b); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 120); s.add('print sv_vol', 'print ui_drag')
s.frame(x, y, 0, 0, dt=0.1); s.add('print ui_drag'); s.frame(x, y, 0, 0, dt=0.5); s.add('print ui_drag'); o = s.go()
check('wheel up x2 on volume: +4 per tick', vals(o, 'sv_vol')[0] == 136, str(vals(o, 'sv_vol')))
check('wheel gesture ends 0.4 s after the last tick with one undo point', vals(o, 'ui_drag') == [1, 1, 0] and ev(o)[-1] == 'EV sliderchange -1' and ev(o).count('EV sliderchange -1') == 1, str(vals(o, 'ui_drag')))
s = S(); x, y = ctr(L[('c', 4)]); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('wheel on attack: +8 (1/32 s)', val(o, 'sv_attack') == 8)
s = S(); x, y = ctr(L[('c', 6)]); s.frame(x, y, 0); s.frame(x, y, 0, -120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('wheel down on polyphony: 8 -> 7', val(o, 'sv_poly') == 7)
s = S(); x, y = ctr(b); s.frame(x, y, 8); s.frame(x, y, 8, -120); s.frame(x, y, 8, 0, dt=0.6); o = s.go()
check('Shift+wheel = 1 unit', val(o, 'sv_vol') == 127)

# ---------------------------------------------------------------- double click, enums
s = S(); s.press(b); s.drag_to(-60, 0, steps=1); s.release(); s.press(b); s.release(); o = s.go()
check('double-click resets to the default (volume 128)', val(o, 'sv_vol') == 128, str(vals(o, 'sv_vol')))
s = S(); s.press(L[('c', 7)]); s.release(); o = s.go()
check('enum click: Mode mono -> stereo (wraps), automation + undo', val(o, 'sv_mode') == 0 and 'EV sliderchange -1' in o)
s = S(); s.press(L[('c', 2)]); s.release(); o = s.go()
check('enum click: Waveform triangle -> saw', val(o, 'sv_type') == 1)
s = S(); s.press(L[('c', 2)], 1 + 8); s.release(); o = s.go()
check('Shift+click on Waveform wraps triangle -> psin', val(o, 'sv_type') == 8)
s = S(); s.press(L[('c', 8)]); s.release(); o = s.go()
check('enum click: Sustain on -> off', val(o, 'sv_sustain') == 0)
s = S(); s.press(L[('c', 13)]); s.release(); o = s.go()
check('enum click: Precision exact -> fast', val(o, 'sv_prec') == 1)
check('all enum cells show their label (stereo/mono, on/off, drawn ...)', any(t['s'] == 'mono' for t in layout()[2]) and any(t['s'] == 'on' for t in layout()[2]) and any(t['s'] == 'exact' for t in layout()[2]))

# ---------------------------------------------------------------- waveform buttons
for k, nm in enumerate(['triangle', 'saw', 'square', 'noise', 'drawn', 'sin', 'hsin', 'asin', 'psin']):
    s = S(); s.press(L[('t', k)]); s.release(); o = s.go()
    if k == 0: check('waveform button "triangle" (already selected): no change, no undo point', not ev(o))
    else: check('waveform button "%s" selects type %d (automation + one undo point)' % (nm, k), val(o, 'sv_type') == k and ev(o)[-1] == 'EV sliderchange -1' and ev(o).count('EV sliderchange -1') == 1, str(ev(o)))
x, y = ctr(L[('t', 6)])
check('hovering a waveform button names it in the status bar', any(t['s'] == 'Waveform type: hsin (click to select)' for t in texts(['size 720 380', 'time 1', 'mouse %g %g 0' % (x, y), 'frame'])))

# ---------------------------------------------------------------- menus
s = S(); s.add('menu 6'); s.press(L[('c', 2)], 2); s.release(); o = s.go()
check('right-click menu on Waveform: item 6 = sin (5), menu lists the types', val(o, 'sv_type') == 5 and any('EV menu !triangle|saw|square|noise|drawn|sin|hsin|asin|psin' in e for e in o), str([e for e in o if 'menu' in e]))
s = S(); s.add('menu 3'); s.press(L[('c', 10)], 2); s.release(); o = s.go()
check('numeric menu: Maximum (duty cycle 1022)', val(o, 'sv_duty') == 1022)
s = S(); s.add('menu 4'); s.press(L[('c', 6)], 2); s.release(); o = s.go()
check('numeric menu: Double (polyphony 8 -> 16)', val(o, 'sv_poly') == 16)
s = S(); s.add('menu 0'); s.press(b, 2); s.release(); o = s.go()
check('cancelled menu changes nothing', val(o, 'sv_vol') == 128 and not [e for e in ev(o) if 'automate' in e])
ok = []
for id_ in [1, 2, 3, 6, 7, 4, 5, 8, 9, 10, 11, 12, 14, 13]:
    nm = NAMES[id_ - 1]; lab = [x for x in SL if int(x[0]) == id_][0][5]
    s = S()
    if lab: s.add('menu %d' % (1 if int(D[nm]) != int(SL[id_ - 1][3]) else 2)); s.press(L[('c', id_)], 2)
    else: s.add('menu 3'); s.press(L[('c', id_)], 2)
    s.release(); o = s.go()
    a_ = [e for e in ev(o) if 'automate' in e]
    if not a_ or any(nm not in e for e in a_): ok.append(nm)
check('all 14 cells are wired to their own slider (menu pick changes exactly that slider)', not ok, str(ok))

# ---------------------------------------------------------------- hover help
ds = {1: 'Volume (0-256', 4: 'Attack time', 9: 'Frequency modulation by the audio input', 14: 'Pitch bend range', 10: 'Duty cycle (square'}
bad = []
for id_, pre in ds.items():
    x, y = ctr(L[('c', id_)])
    if not any(t['s'].startswith(pre) for t in texts(['size 720 380', 'time 1', 'mouse %g %g 0' % (x, y), 'frame'])): bad.append(id_)
check('hovering a cell shows its help text in the status bar', not bad, str(bad))

# ---------------------------------------------------------------- Bend range cell
check('Bend range: slider 14, default 2, 0..24 semitones, hidden', (D['sv_bendrange'], [x for x in SL if x[1] == 'sv_bendrange'][0][3:5], [x for x in SL if x[1] == 'sv_bendrange'][0][0]) == (2, ('0', '24'), '14'))
Bd = L[('c', 14)]
s = S(); s.press(Bd); s.drag_to(25, 0); s.release(); o = s.go()
check('Bend range drag: +25 px of 250 -> +2.4 -> 4 st', val(o, 'sv_bendrange') == 4, str(vals(o, 'sv_bendrange')))
s = S(); x, y = ctr(Bd); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('Bend range wheel: +1 semitone per tick', val(o, 'sv_bendrange') == 3)
s = S(); s.add('menu 3'); s.press(Bd, 2); s.release(); o = s.go()
check('Bend range right-click menu: Maximum = 24', val(o, 'sv_bendrange') == 24)
s = S(); s.press(Bd); s.drag_to(40, 0, steps=1); s.release(); s.press(Bd); s.release(); o = s.go()
check('Bend range double-click: back to 2', val(o, 'sv_bendrange') == 2)
check('Bend range cell shows "2 st"; 0 shows "off"', any(t['s'] == '2 st' for t in layout()[2]) and any(t['s'] == 'off' for t in layout(pre=['host sv_bendrange 0'])[2]))
check('title bar shows the live bend ("bend 1.50 st")', any('bend 1.50 st' in t['s'] for t in texts(['size 720 380', 'time 1', 'eval PBC[0] = 1.5;', 'mouse -9 -9 0', 'frame'])))
check('no bend text at centre', not any('bend' in t['s'] for t in texts(['size 720 380', 'time 1', 'mouse -9 -9 0', 'frame']) if 'voices' in t['s']))
check('title bar shows the voice count and mode', any(t['s'] == 'mono  |  voices: 0' for t in texts(['size 720 380', 'time 1', 'mouse -9 -9 0', 'frame'])) and
      any(t['s'] == 'stereo  |  voices: 3' for t in texts(['size 720 380', 'time 1', 'host sv_mode 0', 'host ui_nvoices 3', 'mouse -9 -9 0', 'frame'])))

# ---------------------------------------------------------------- picture captions
P = pics()
cap = lambda pre, w=W0, h=H0: [t['s'] for t in texts(['size %d %d' % (w, h), 'time 1'] + list(pre) + ['mouse -9 -9 0', 'frame']) if t['f'] == 2]
check('envelope caption follows attack / release / sustain ("attack 0.50 s   sustain   release 1.00 s")', 'attack 0.50 s   sustain   release 1.00 s' in cap(['host sv_attack 128', 'host sv_release 256']))
check('... sustain off says "(no sustain)"', 'attack 0.25 s   (no sustain)   release 0.00 s' in cap(['host sv_attack 64', 'host sv_sustain 0']))
check('... no attack, no release, no FM: "no envelope"', any(s_.startswith('no envelope') for s_ in cap([])) and not any(s_.startswith('no envelope') for s_ in cap(['host sv_fm 10'])))
check('waveform caption: "drawn  (click to edit)", others just the name', 'drawn  (click to edit)' in cap(['host sv_type 4']) and 'sin' in cap(['host sv_type 5']) and 'triangle' in cap([]))
# ---------------------------------------------------------------- editor open / close
def geo(w=W0, h=H0):
    k = min(w / W0, h / H0); lw = w / k; lh = h / k; ph = min(400, lh - 62); px = (lw - 640) / 2; py = 34
    return dict(k=k, px=px, py=py, ph=ph, area=(px + 12, py + 62, 616, ph - 112), btn=(206, 3, 132, 18),
                reset=(px + 12, py + 32, 54, 22), clear=(px + 72, py + 32, 50, 22), smooth=(px + 128, py + 32, 58, 22), norm=(px + 192, py + 32, 72, 22),
                inv=(px + 270, py + 32, 52, 22), rev=(px + 328, py + 32, 60, 22), close=(px + 610, py + 5, 22, 20), typ=(px + 486, py + 32, 142, 22))
def pxbox(b, k): return (b[0] * k, b[1] * k, (b[0] + b[2]) * k, (b[1] + b[3]) * k)
def area_pt(G, i, v):                                    # pixel position of step i (centre) at SunVox value v (-127..127)
    ax, ay, aw, ah = G['area']; v = v + (0.5 if v >= 0 else -0.5); return ((ax + aw * (i + 0.5) / 32) * G['k'], (ay + ah * (0.5 - v / 256)) * G['k'])
EDIT = ['eval ui_cwopen = 1; ui_cwjust = 1;']
def opened(w=W0, h=H0):
    s = S(w, h); s.add(*EDIT); s.frame(-9, -9, 0); return s
CK = ['print ck0', 'print ck1', 'print ck2', 'print ck3', 'print ck4', 'print ui_cwopen', 'print sv_cwrev']
def chk(*exprs): return ['eval ' + '; '.join('ck%d = %s' % (i, e) for i, e in enumerate(exprs)) + ';'] + CK[:len(exprs)]
G = geo(); k = G['k']
s = S(); s.press(pxbox(G['btn'], k)); s.add('print ui_cwopen'); s.release(); s.press(pxbox(G['btn'], k)); s.add('print ui_cwopen'); o = s.go()
check('title-bar "Custom wave" button opens and closes the editor', vals(o, 'ui_cwopen') == [1, 0], str(vals(o, 'ui_cwopen')))
Pw = pics()['wave']
s = S(); s.press(Pw); s.add('print ui_cwopen'); o = s.go()
check('click on the waveform picture opens the editor (type triangle too)', val(o, 'ui_cwopen') == 1)
s = S(); s.add('host sv_type 4'); s.press(Pw); s.add('print ui_cwopen'); o = s.go()
check('... and with the drawn type selected', val(o, 'ui_cwopen') == 1)
s = S(); s.press(L['edit']); s.add('print ui_cwopen'); o = s.go()
check('the "Edit..." button in the controls opens the editor', val(o, 'ui_cwopen') == 1)
s = S(); s.press(pics()['env']); s.add('print ui_cwopen'); o = s.go()
check('a click on the envelope picture does nothing', val(o, 'ui_cwopen') == 0 and not ev(o))
check('hovering the picture / Edit button / title button explains them', all(any(t['s'].startswith(pre) for t in texts(['size 720 380', 'time 1', 'mouse %g %g 0' % ctr(bx), 'frame'])) for bx, pre in
      [(Pw, 'One period of the current waveform'), (L['edit'], 'Open the drawn waveform editor'), (pxbox(G['btn'], k), 'Drawn waveform: draw it')]))
rb = L[('c', 6)]; x_, y_ = ctr(rb)
s = opened(); s.frame(x_, y_, 0); s.frame(x_, y_, 0, 120); s.frame(x_, y_, 0, 0, dt=0.6); o = s.go()
check('editor open: the controls under the panel are inert (wheel over Polyphony does nothing, no automation)', val(o, 'sv_poly') == 8 and not ev(o), str(ev(o)))
s = opened(); s.frame(20, y_, 0); s.frame(20, y_, 1); s.drag_to(-5, 0); s.release(); s.add('print ui_cwopen'); o = s.go()
check('a click outside the panel (on the volume cell strip left of it) only closes it, volume untouched', val(o, 'sv_vol') == 128 and val(o, 'ui_cwopen') == 0 and not ev(o), str(ev(o)))
# drawing: one gesture
s = opened(); p0 = area_pt(G, 5, 60); p1 = area_pt(G, 12, -60)
s.frame(p0[0], p0[1], 0); s.frame(p0[0], p0[1], 1)
for i in range(1, 11): s.frame(p0[0] + (p1[0] - p0[0]) * i / 10, p0[1] + (p1[1] - p0[1]) * i / 10, 1)
s.add('echo --released'); s.release(); s.add(*chk('DRAWN[5]', 'DRAWN[8]', 'DRAWN[12]', 'DRAWN[4]', 'DRAWN[13]')); o = s.go(); i = o.index('--released')
dv = [val(o, 'ck%d' % q) for q in range(5)]
check('draw a stroke from (step 5, +60) to (step 12, -60): end points exact, line in between, neighbours untouched (%s)' % dv, dv[0] == 60 and dv[2] == -60 and abs(dv[1]) <= 20 and dv[3] == 90 and dv[4] == -98)
check('drawing: ONE slider_automate on the hidden revision slider during the stroke (project becomes dirty)', [e for e in ev(o[:i]) if 'automate' in e] == ['EV automate sv_cwrev 0'], str(ev(o[:i])))
e = ev(o[i:])
check('end of the stroke: touch ended + sliderchange + exactly one undo point; revision +1', e == ['EV automate sv_cwrev 1', 'EV sliderchange sv_cwrev', 'EV sliderchange -1'] and val(o, 'sv_cwrev') == 1, str(e))
# the value formula is SunVox's: ((h/2 - y) * 256) / h truncated, +-127
s = opened(); pt = area_pt(G, 20, 0); ax, ay, aw, ah = G['area']
for (yy, want) in [(ay + ah * 0.5, 0), (ay + ah * 0.25 - 0.01, 64), (ay + ah * 0.75 + 0.01, -64), (ay + ah * 0.5 + ah * 0.3 / 256 * 1.0, 0), (ay + 0.2, 127), (ay + ah - 0.2, -127), (ay + ah * 0.5 - ah * 100.5 / 256, 100), (ay + ah * 0.5 + ah * 100.5 / 256, -100)]:
    s = opened(); s.frame(pt[0], yy * k, 0); s.frame(pt[0], yy * k, 1); s.release(); s.add(*chk('DRAWN[20]')); o = s.go()
    check('click at y = %.1f -> %d as SunVox computes it (got %d)' % (yy, want, val(o, 'ck0')), val(o, 'ck0') == want)
for (w, h) in [(1440, 760), (1200, 500), (600, 316)]:
    Gx = geo(w, h); s = opened(w, h); p = area_pt(Gx, 17, -75); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 1); s.release(); s.add(*chk('DRAWN[17]')); o = s.go()
    check('draw at %dx%d hits step 17 / value -75 (got %d)' % (w, h, val(o, 'ck0')), abs(val(o, 'ck0') + 75) <= 2)
# double-click -> default, buttons, menu
DEFW = [0, -100, -90, 0, 90, -119, -20, 45, 2, -20, 111, -23, 2, -98, 60, 32, 100, 50, 0, -50, 65, 98, 50, 32, -90, -120, 100, 90, 59, 21, 0, 54]
def press_btn(name, pre=()):
    s = opened(); s.add(*pre); s.press(pxbox(G[name], k)); s.release(); return s
WAVE = 'eval j = 0; loop(32, DRAWN[j] = (j % 2 ? 50 : -50) * (1 - j / 40); j += 1; );'
s = opened(); s.add('eval DW0 = 33000; j = 0; loop(32, DW0[j] = DRAWN_DEF[j]; j += 1; );'); s.add(WAVE); p = area_pt(G, 7, 20); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 1); s.release(); s.frame(p[0], p[1], 1); s.release()
s.add('eval sm = 0; j = 0; loop(32, sm += abs(DRAWN[j] - DRAWN_DEF[j]); j += 1; );', 'print sm'); o = s.go()
check('double-click in the drawing area resets to SunVox\'s default wave', val(o, 'sm') == 0 and 'EV sliderchange -1' in o, str(val(o, 'sm')))
s = press_btn('reset', [WAVE]); s.add('eval sm = 0; j = 0; loop(32, sm += abs(DRAWN[j] - DRAWN_DEF[j]); j += 1; );', 'print sm', 'print sv_cwrev'); o = s.go()
check('Reset button: SunVox default wave, ONE undo point, revision +1', val(o, 'sm') == 0 and ev(o).count('EV sliderchange -1') == 1 and val(o, 'sv_cwrev') == 1, str(ev(o)))
s = press_btn('clear', [WAVE]); s.add(*chk('DRAWN[3] + DRAWN[4] + DRAWN[31]')); o = s.go()
check('Clear button: all steps 0, ONE undo point, revision +1', val(o, 'ck0') == 0 and ev(o).count('EV sliderchange -1') == 1 and val(o, 'sv_cwrev') == 1, str(ev(o)))
s = press_btn('smooth', [WAVE]); s.add(*chk('abs(DRAWN[10])', 'abs(DRAWN[11])', 'DRAWN[10]')); o = s.go()
exp10 = lambda w, i: math.floor((w[(i + 31) % 32] + 2 * w[i] + w[(i + 1) % 32]) / 4 + 0.5)
W_ = [(50 if j % 2 else -50) * (1 - j / 40) for j in range(32)]; W_ = [math.floor(v) if False else v for v in W_]
check('Smooth button: the zigzag is flattened (|step 10| = %d, was 50), integers' % val(o, 'ck0'), val(o, 'ck0') < 15 and val(o, 'ck0') == int(val(o, 'ck0')) and ev(o).count('EV sliderchange -1') == 1)
s = press_btn('norm', ['eval j = 0; loop(32, DRAWN[j] = floor(30 * sin(j * 0.3) + 0.5); j += 1; );']); s.add('eval pk = 0; j = 0; loop(32, pk = max(pk, abs(DRAWN[j])); j += 1; );', 'print pk'); o = s.go()
check('Normalize button: peak becomes 127', val(o, 'pk') == 127)
s = press_btn('inv', [WAVE]); s.add(*chk('DRAWN[7]', 'DRAWN[8]')); o = s.go()
check('Invert button negates the wave (step 7: 41.25 -> -41, step 8: -40 -> 40; got %d, %d)' % (val(o, 'ck0'), val(o, 'ck1')), (val(o, 'ck0'), val(o, 'ck1')) == (-41, 40))
s = press_btn('inv', ['eval j = 0; loop(32, DRAWN[j] = -128; j += 1; );']); s.add(*chk('DRAWN[3]')); o = s.go()
check('Invert of -128 gives 127 (clamped)', val(o, 'ck0') == 127)
s = press_btn('rev', ['eval j = 0; loop(32, DRAWN[j] = j * 3 - 40; j += 1; );']); s.add(*chk('DRAWN[0]', 'DRAWN[31]', 'DRAWN[10]')); o = s.go()
check('Reverse button mirrors the wave (step 0 = 53, step 31 = -40, step 10 = 23)', (val(o, 'ck0'), val(o, 'ck1'), val(o, 'ck2')) == (53, -40, 23))
s = opened(); s.add('menu 11'); p = area_pt(G, 3, 0); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 2); s.release()
s.add(*chk('DRAWN[0]', 'DRAWN[8]', 'DRAWN[16]', 'DRAWN[24]', 'DRAWN[31]')); o = s.go()
dv = [val(o, 'ck%d' % q) for q in range(5)]
check('right-click menu "Copy: sin": a 32-step sine (%s), one undo point' % dv, dv[1] > 80 and dv[3] < -80 and abs(dv[0] - 127 * math.sin(2 * math.pi * 0.5 / 32)) <= 1 and ev(o).count('EV sliderchange -1') == 1 and any('EV menu Reset (SunVox default wave)|Clear|Smooth|Normalize|Remove DC offset|Invert|Reverse|Copy: triangle' in e for e in o))
for (item, nm, fn) in [(8, 'triangle', lambda ph: 4 * ph - 1 if ph < .5 else 3 - 4 * ph), (9, 'saw', lambda ph: 1 - 2 * ph), (10, 'square', lambda ph: 1 if ph > .5 else -1),
                       (12, 'hsin', lambda ph: math.sin(2 * math.pi * ph) if ph < .5 else 0), (13, 'asin', lambda ph: math.sin(math.pi * ph))]:
    s = opened(); s.add('menu %d' % item); p = area_pt(G, 3, 0); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 2); s.release(); s.add('eval j = 0; loop(32, SH[j] = DRAWN[j]; j += 1; );', 'print SH')
    s.add('eval bad = 0; j = 0; loop(32, ph = (j + 0.5) / 32; bad += SH[j] === DRAWN[j] ? 0 : 1; j += 1; );')
    s.l.insert(1, 'eval SH = 33200;')
    s.add(*chk(*['DRAWN[%d]' % q for q in range(32)][:5]))
    o = s.go(); dv = [val(o, 'ck%d' % q) for q in range(5)]
    want = [math.floor(fn((q + 0.5) / 32) * 127 + 0.5) for q in range(5)]
    check('right-click menu "Copy: %s" gives the 32-step %s (first steps %s)' % (nm, nm, dv), dv == want, str(want))
s = opened(); s.add('menu 5', WAVE.replace('(j % 2 ? 50 : -50) * (1 - j / 40)', '30 + 20 * sin(j)')); p = area_pt(G, 3, 0); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 2); s.release()
s.add('eval m = 0; j = 0; loop(32, m += DRAWN[j]; j += 1; );', 'print m'); o = s.go()
check('menu "Remove DC offset": mean of the wave becomes ~0 (sum %d)' % val(o, 'm'), abs(val(o, 'm')) <= 16)
# closing
s = opened(); s.add('key 27'); s.frame(-9, -9, 0); s.add('print ui_cwopen'); o = s.go(); check('Esc closes the editor', val(o, 'ui_cwopen') == 0)
s = press_btn('close'); s.add('print ui_cwopen'); o = s.go(); check('X button closes the editor', val(o, 'ui_cwopen') == 0)
s = opened(); s.press((10, 300, 10, 300)); s.add('print ui_cwopen'); o = s.go(); check('click outside the panel closes it', val(o, 'ui_cwopen') == 0)
s = opened(); yy = (G['py'] + G['ph'] - 10) * k; s.frame(G['px'] * k + 300, yy, 0); s.frame(G['px'] * k + 300, yy, 1); s.release(); s.add('print ui_cwopen'); o = s.go()
check('click on the help text inside the panel keeps it open, nothing changes', val(o, 'ui_cwopen') == 1 and not ev(o))
# waveform type cell inside the editor = slider 2
s = opened(); s.press(pxbox(G['typ'], k)); s.release(); o = s.go()
check('the "Waveform type" cell in the editor is slider 2 (triangle -> saw)', val(o, 'sv_type') == 1)
tx_ = texts(['size 720 380', 'time 1'] + EDIT + ['mouse %g %g 0' % area_pt(G, 23, 10), 'frame', 'frame'])
check('hovering the drawing area shows "step 23" in the status bar', any(t['s'].startswith('Drawn waveform: step 23 =') for t in tx_), str([t['s'] for t in tx_ if 'step' in t['s']]))
check('editor text: title, usage lines, type hint are drawn', all(any(t['s'].startswith(x) for t in tx_) for x in ['Drawn waveform', '32 steps, -128..127', 'Drag with the left', "Files: pick a .wav", 'Whole file = one cycle']))
check("editor says whether the type is 'drawn'", any("Waveform type is not 'drawn'" in t['s'] for t in tx_) and any("Waveform type is 'drawn'" in t['s'] for t in texts(['size 720 380', 'time 1', 'host sv_type 4'] + EDIT + ['mouse -9 -9 0', 'frame', 'frame'])))
for (w, h) in [(720, 380), (1440, 760), (1200, 500), (500, 700), (600, 316), (2160, 1140)]:
    f = os.path.join(PREP, 'ed.jsonl'); run(['size %d %d' % (w, h), 'time 1'] + EDIT + ['mouse -50 -50 0', 'frame', 'frame', 'draw ' + f]); d = [json.loads(l) for l in open(f)]
    bad = [r for r in d if r['t'] == 'rect' and (r['x'] < 0 or r['y'] < 0 or r['x'] + r['w'] > w + 0.5 or r['y'] + r['h'] > h + 0.5)]
    Gx = geo(w, h); kk = Gx['k']
    check('window %dx%d with the editor open: everything inside, panel above the status bar (panel bottom %.0f of %.0f)' % (w, h, (Gx['py'] + Gx['ph']) * kk, h - 22 * kk), not bad and (Gx['py'] + Gx['ph']) * kk <= h - 22 * kk + 0.5 and Gx['area'][3] >= 100, str(bad[:2]))
# @serialize is part of the panel's plugin: a drawn wave survives a save / load
s = opened(); p0 = area_pt(G, 6, 90); p1 = area_pt(G, 14, -90); s.frame(p0[0], p0[1], 0); s.frame(p0[0], p0[1], 1); s.drag_to(p1[0] - p0[0], p1[1] - p0[1], steps=8); s.release()
s.add('serialize write ' + os.path.join(PREP, 'ui_state.bin'), 'eval a1 = DRAWN[8]; j = 0; loop(32, DRAWN[j] = 0; j += 1; );', 'serialize read ' + os.path.join(PREP, 'ui_state.bin'), 'eval a2 = DRAWN[8];', 'print a1', 'print a2'); o = s.go()
check('drawn wave -> @serialize write -> clear -> @serialize read: restored (DRAWN[8] = %d)' % val(o, 'a1'), val(o, 'a1') == val(o, 'a2') and val(o, 'a1') != 0)

# ---------------------------------------------------------------- sizes / DPI
for (w, h) in [(720, 380), (1440, 760), (1200, 500), (600, 316), (500, 700), (2160, 1140), (360, 190)]:
    Ls, rs, tt = layout(w, h); sc = min(w / W0, h / H0)
    bad = [r for r in rs if r['x'] < 0 or r['y'] < 0 or r['x'] + r['w'] > w + 0.5 or r['y'] + r['h'] > h + 0.5]
    check('window %dx%d: every drawn rectangle inside the window' % (w, h), not bad, str(bad[:3]))
    tb = list(Ls.values())
    check('window %dx%d: every control inside, above the status bar' % (w, h), all(0 <= q[0] and q[2] <= w and 0 <= q[1] and q[3] <= h - 22 * sc + 1 for q in tb))
    badt = [t['s'] for t in tt if t['x'] < -0.5 or t['y'] < -0.5 or t['r'] > w + 0.5 or t['b'] > h + 0.5]
    check('window %dx%d: all text boxes inside the window' % (w, h), not badt, str(badt[:3]))
    s = S(w, h); s.press(Ls[('c', 1)]); s.drag_to(-50 * sc, 0); s.release(); o = s.go()
    check('window %dx%d: drag scales with the window (-50 logical px -> 77)' % (w, h), abs(val(o, 'sv_vol') - 77) <= 1, str(vals(o, 'sv_vol')))
    Pq = pics(w, h); s = S(w, h); s.press(Pq['wave']); s.add('print ui_cwopen'); o = s.go()
    check('window %dx%d: the waveform picture is where the layout says (click opens the editor)' % (w, h), val(o, 'ui_cwopen') == 1)
check('default window size is 720 x 380 (@gfx 720 380)', '@gfx 720 380' in open(JSFX).read())
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
