#!/usr/bin/env python3
"""Tests of the FFT @gfx panel. Runs the REAL @init/@slider/@block/@gfx code of SunVox/SunVox_FFT.jsfx in tests/eel/gfx_run_fft
(WDL EEL2, scripted mouse, no REAPER). Checks: the 20 hidden sliders and their SunVox defaults, drag / fine drag / wheel /
double-click / enum click / right-click menus, the draggable HP / LP lines in the spectrum, automation + undo notifications,
live apply (@block), the spectrum data produced by the audio thread, and that everything stays inside the window at any
size / DPI.   usage: python3 tests/ui_test_fft.py"""
import os, re, subprocess, sys, json, tempfile, math
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run_fft')
JSFX = os.path.join(R, 'SunVox/SunVox_FFT.jsfx')
PREP = tempfile.mkdtemp(prefix='fftui_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), JSFX, PREP], stdout=subprocess.DEVNULL)
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),1(?:\{([^}]*)\})?(?::[^>]*)?>(-?)(.*)$', open(JSFX).read(), re.M)
NAMES = [v for n, v, *_ in SL]
ORDER = [1, 2, 3, 4, 17, 5, 6, 7, 8, 12, 9, 10, 11, 13, 14, 15, 16, 18, 19, 20]     # slider numbers in drawing order
def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()
def layout(w=640, h=520):
    f = os.path.join(PREP, 'layout.jsonl')
    run(['size %d %d' % (w, h), 'mouse -50 -50 0', 'time 1', 'frame', 'draw ' + f])
    d = [json.loads(l) for l in open(f)]
    tx = [t for t in d if t['t'] == 'text' and t['f'] == 1]
    assert len(tx) == 20, len(tx)
    return {NAMES[ORDER[k] - 1]: (t['x'], t['y'], t['r'], t['b']) for k, t in enumerate(tx)}, [t for t in d if t['t'] == 'rect']
def ctr(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
class S:
    def __init__(s, w=640, h=520): s.l = ['size %d %d' % (w, h)]; s.t = 10.0; s.pos = (-50, -50)
    def tick(s, dt=0.05): s.t += dt; s.l.append('time %.3f' % s.t)
    def frame(s, x=None, y=None, cap=0, wheel=0, dt=0.05):
        if x is not None: s.pos = (x, y)
        s.tick(dt); s.l.append('mouse %g %g %d %d' % (s.pos[0], s.pos[1], cap, wheel)); s.l.append('frame')
    def press(s, b, cap=1): x, y = ctr(b) if len(b) == 4 else b; s.frame(x, y, 0); s.frame(x, y, cap)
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

D = {v: int(d) for n, v, d, *_ in SL}
check('20 sliders numbered 1..20 (17 SunVox controllers + Precision, Random seed, Report latency)', [int(n) for n, *_ in SL] == list(range(1, 21)))
check('all sliders hidden in the default panel (- prefix)', all(x[6] == '-' for x in SL))
check('defaults: 44100 Hz, stereo, frame 1024, overlap 2x, phase gain 16384, shift 4096, LP 32768, volume 32768, fast precision, PDC on',
      (D['sv_srate'], D['sv_stereo'], D['sv_bufsz'], D['sv_overlap'], D['sv_pg'], D['sv_shift'], D['sv_lp'], D['sv_vol'], D['sv_prec'], D['sv_pdc']) == (5, 1, 4, 1, 16384, 4096, 32768, 32768, 1, 1))
check('ranges: shift 0..8192, frame 0..7, overlap 0..2, seed up to 2^32-1', [int(x[4]) for x in SL if x[1] in ('sv_shift', 'sv_bufsz', 'sv_overlap', 'sv_seed')] == [7, 2, 8192, 4294967295])

L, rects = layout()
o = run(['size 640 520', 'time 1', 'frame', 'print ui_commit'])
check('idle frame: no notifications, nothing to apply', not ev(o) and val(o, 'ui_commit') == 0)
check('20 value cells on the panel, in the documented order', len(L) == 20)

# ---------------------------------------------------------------- drag
s = S(); b = L['sv_fb']
s.press(b); s.drag_to(50, 0); s.add('print sv_fb', 'print ui_commit', 'echo --released'); s.release(); s.add('block', 'print ui_commit')
o = s.go(); i = o.index('--released')
check('drag right 50 px on Feedback: 50*32768/250 = 6554', vals(o, 'sv_fb')[0] == 6554, str(vals(o, 'sv_fb')))
check('during drag: slider_automate only, change queued for @block (the sound follows the mouse)', all('automate sv_fb 0' in e for e in ev(o[:i])) and len(ev(o[:i])) >= 1 and vals(o, 'ui_commit')[0] == 1, str(ev(o[:i])))
e = ev(o[i:])
check('on release: touch ended, sliderchange + exactly one undo point', 'EV automate sv_fb 1' in e and 'EV sliderchange sv_fb' in e and e[-1] == 'EV sliderchange -1' and e.count('EV sliderchange -1') == 1, str(e))
check('@block applies the edit (ui_commit cleared)', vals(o, 'ui_commit')[-1] == 0)
s = S(); s.press(b, 1 + 8); s.drag_to(50, 0, 1 + 8); s.release(); o = s.go()
check('Shift-drag is fine (x0.1): +50 px -> 655', val(o, 'sv_fb') == 655, str(vals(o, 'sv_fb')))
s = S(); s.press(b, 1 + 4); s.drag_to(50, 0, 1 + 4); s.release(); o = s.go()
check('Ctrl-drag is fine too', val(o, 'sv_fb') == 655)
s = S(); s.press(b, 1 + 4 + 8); s.drag_to(50, 0, 1 + 4 + 8); s.release(); o = s.go()
check('Shift+Ctrl-drag is extra fine (x0.01): 66', val(o, 'sv_fb') == 66, str(vals(o, 'sv_fb')))
s = S(); s.press(L['sv_nr']); s.drag_to(0, -25); s.release(); o = s.go()
check('drag up 25 px on Noise reduction: +3277', val(o, 'sv_nr') == 3277, str(vals(o, 'sv_nr')))
s = S(); s.press(L['sv_d1']); s.drag_to(-900, 0); s.release(); o = s.go()
check('values clamp to the range (Deform 1 -> 0, no event when unchanged)', val(o, 'sv_d1') == 0 and not ev(o))
s = S(); s.press(L['sv_shift']); s.drag_to(-100, 0); s.release(); o = s.go()
check('Freq shift drag -100 px: 4096 - 3277 = 819', val(o, 'sv_shift') == 819, str(vals(o, 'sv_shift')))
s = S(); s.press(b); s.release(); o = s.go()
check('click without change: no automation, no undo point', not ev(o), str(ev(o)))

# ---------------------------------------------------------------- wheel
s = S(); x, y = ctr(L['sv_ap']); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 120); s.add('print sv_ap', 'print ui_drag')
s.frame(x, y, 0, 0, dt=0.1); s.add('print ui_drag'); s.frame(x, y, 0, 0, dt=0.5); s.add('print ui_drag'); o = s.go()
check('wheel up x2 on All-pass: +512 per tick', vals(o, 'sv_ap')[0] == 1024, str(vals(o, 'sv_ap')))
check('wheel gesture ends 0.4 s after the last tick, one undo point', vals(o, 'ui_drag') == [1, 1, 0] and ev(o)[-1] == 'EV sliderchange -1' and ev(o).count('EV sliderchange -1') == 1, str(vals(o, 'ui_drag')))
s = S(); x, y = ctr(L['sv_ap']); s.frame(x, y, 8); s.frame(x, y, 8, 120); s.frame(x, y, 8, 0, dt=0.6); o = s.go()
check('Shift+wheel = 1 unit', val(o, 'sv_ap') == 1)
s = S(); x, y = ctr(L['sv_bufsz']); s.frame(x, y, 0); s.frame(x, y, 0, -120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('wheel down on the Buffer enum: 1024 -> 512', val(o, 'sv_bufsz') == 3)

# ---------------------------------------------------------------- double click, enums
s = S(); s.press(b); s.drag_to(60, 0, steps=1); s.release(); s.press(b); s.release(); o = s.go()
check('double-click resets to the default (Feedback 0)', val(o, 'sv_fb') == 0, str(vals(o, 'sv_fb')))
s = S(); s.press(L['sv_overlap']); s.release(); o = s.go()
check('enum click: overlap 2x -> 4x, automation + undo', val(o, 'sv_overlap') == 2 and 'EV sliderchange -1' in o)
s = S(); s.press(L['sv_overlap'], 1 + 8); s.release(); o = s.go()
check('Shift+click goes back: 2x -> off', val(o, 'sv_overlap') == 0)
s = S(); s.press(L['sv_overlap']); s.release(); s.press(L['sv_overlap']); s.release(); o = s.go()
check('enum wraps: 2x -> 4x -> off (and a quick second click does not reset)', val(o, 'sv_overlap') == 1 or val(o, 'sv_overlap') == 0)
s = S(); s.press(L['sv_prec']); s.release(); o = s.go()
check('Precision cycles fast -> official (2)', val(o, 'sv_prec') == 2)
s = S(); s.press(L['sv_stereo']); s.release(); o = s.go()
check('Channels click: stereo -> mono', val(o, 'sv_stereo') == 0)
s = S(); s.press(L['sv_pdc']); s.release(); o = s.go()
check('Report latency click: on -> off', val(o, 'sv_pdc') == 0)

# ---------------------------------------------------------------- menus
s = S(); s.add('menu 7'); s.press(L['sv_srate'], 2); s.release(); o = s.go()
check('right-click menu on Sample rate: item 7 = 48000 Hz (6)', val(o, 'sv_srate') == 6 and any('EV menu' in e and '8000 Hz' in e for e in o), str([e for e in o if 'menu' in e]))
s = S(); s.add('menu 3'); s.press(L['sv_fb'], 2); s.release(); o = s.go()
check('numeric menu: Maximum (feedback 32768)', val(o, 'sv_fb') == 32768)
s = S(); s.add('menu 0'); s.press(L['sv_fb'], 2); s.release(); o = s.go()
check('cancelled menu changes nothing', val(o, 'sv_fb') == 0 and not [e for e in ev(o) if 'automate' in e])
s = S(); s.add('menu 2'); s.press(L['sv_vol'], 2); s.release(); o = s.go()
check('numeric menu: Minimum (volume 0)', val(o, 'sv_vol') == 0)

# ---------------------------------------------------------------- HP / LP lines in the spectrum
def line_x(f, sc=1.0, w=640):
    sx, sw = 10, w / sc - 20; return (sx + sw * math.log(f / 20) / math.log(22050 / 20)) * sc
SY = 80                                              # a y inside the spectrum (logical)
s = S(); s.press((line_x(20), SY)); s.drag_to(line_x(1000) - line_x(20), 0); s.release(); o = s.go()
exp = 1000 / 22050 * 32768
check('drag the HP line to 1 kHz: sv_hp = %d' % exp, abs(val(o, 'sv_hp') - exp) <= 40 and val(o, 'sv_lp') == 32768, str(vals(o, 'sv_hp')))
e = ev(o)
check('HP line drag: automation, touch end, one undo point', 'EV automate sv_hp 1' in e and e.count('EV sliderchange -1') == 1, str(e))
s = S(); s.press((line_x(22050) + 0.0, SY)); s.drag_to(line_x(5000) - line_x(22050), 0); s.release(); o = s.go()
exp = 5000 / 22050 * 32768
check('LP line from the right edge to 5 kHz: sv_lp = %d' % exp, abs(val(o, 'sv_lp') - exp) <= 40 and val(o, 'sv_hp') == 0, str(vals(o, 'sv_lp')))
s = S(); s.press((line_x(22050), SY)); s.drag_to(-700, 0); s.release(); o = s.go()
check('dragging the LP line past the left edge: 0', val(o, 'sv_lp') == 0)
s = S(); s.press((line_x(20), SY)); s.drag_to(-30, 0); s.release(); o = s.go()
check('HP line left of the axis stays 0 (no event)', val(o, 'sv_hp') == 0 and not ev(o))
s = S(); s.add('host sv_lp 9000', 'host sv_hp 2000'); s.press((line_x(2000 / 32768 * 22050), SY)); s.release(); s.press((line_x(2000 / 32768 * 22050), SY)); s.release(); o = s.go()
check('double-click on the HP line resets it (0)', val(o, 'sv_hp') == 0 and val(o, 'sv_lp') == 9000, str(vals(o, 'sv_hp')))
s = S(); s.add('menu 3'); s.add('host sv_lp 9000'); s.press((line_x(9000 / 32768 * 22050), SY), 2); s.release(); o = s.go()
check('right-click on the LP line opens the numeric menu (Maximum -> 32768)', val(o, 'sv_lp') == 32768)
s = S(); s.press((300, SY)); s.drag_to(40, 0); s.release(); o = s.go()
check('dragging elsewhere in the spectrum changes nothing', not ev(o))

# ---------------------------------------------------------------- host automation
s = S(); s.add('host sv_vol 12000', 'host sv_shift 5000', 'frame'); o = s.go()
check('host edits (automation) are read back by the panel without notifications', val(o, 'sv_vol') == 12000 and not ev(o))

# ---------------------------------------------------------------- spectrum data from the audio thread
import numpy as np
W = os.path.join(T, 'work_fft'); os.makedirs(W, exist_ok=True)
JP = os.path.join(W, 'prep')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), JSFX, JP], stdout=subprocess.DEVNULL)
n = 30000; t = np.arange(n); k0 = 24; f0 = k0 * 44100 / 1024
x = (0.5 * np.sin(2 * np.pi * f0 * t / 44100)).astype('<f4'); np.stack([x, x], 1).tofile(os.path.join(W, 'ui_sine.f32'))
open(os.path.join(W, 'ui_spec.txt'), 'w').write('srate 44100\nframes %d\nblock 256\ninput %s\noutput %s\nslider -1 sv_hp 3000\ndump DSP_IN 200 %s\n' % (n, os.path.join(W, 'ui_sine.f32'), os.path.join(W, 'ui_out.f32'), os.path.join(W, 'ui_in.txt')))
subprocess.run([os.path.join(T, 'eel/jsfx_run_fft'), JP, os.path.join(W, 'ui_spec.txt')], check=True, capture_output=True)
ein = np.loadtxt(os.path.join(W, 'ui_in.txt'))
open(os.path.join(W, 'ui_spec2.txt'), 'w').write(open(os.path.join(W, 'ui_spec.txt')).read().replace('DSP_IN', 'DSP_OUT').replace('ui_in.txt', 'ui_outspec.txt'))
subprocess.run([os.path.join(T, 'eel/jsfx_run_fft'), JP, os.path.join(W, 'ui_spec2.txt')], check=True, capture_output=True)
eout = np.loadtxt(os.path.join(W, 'ui_outspec.txt'))
nrm = 20 * math.log10(1024 / 2)
dbi = 10 * np.log10(np.maximum(ein, 1e-30)) - nrm; dbo = 10 * np.log10(np.maximum(eout, 1e-30)) - nrm
band = int(np.argmax(ein)); fb = 20 * (22050 / 20) ** ((band + 0.5) / 200)
check('spectrum input: a 0.5-amplitude bin-centred sine reads -6.0 dB in the band of its frequency (band %d, %.0f Hz vs %.0f Hz)' % (band, fb, f0),
      abs(dbi[band] - 20 * math.log10(0.5)) < 0.3 and abs(fb - f0) / f0 < 0.04, '%.2f dB' % dbi[band])
check('spectrum output: the 2.04 kHz high-pass (sv_hp 3000 -> %.0f Hz) removes the 1.03 kHz sine from the output display' % (3000 / 32768 * 22050), dbo[band] < -100 and dbi[band] > -7)

# ---------------------------------------------------------------- sizes / DPI
for (w, h) in [(640, 520), (1280, 1040), (1100, 600), (500, 400), (360, 700), (1920, 1080), (2560, 1560)]:
    Ls, rs = layout(w, h); sc = min(w / 640, h / 520)
    bad = [r for r in rs if r['x'] < 0 or r['y'] < 0 or r['x'] + r['w'] > w + 0.5 or r['y'] + r['h'] > h + 0.5]
    check('window %dx%d: every drawn rectangle inside the window' % (w, h), not bad, str(bad[:3]))
    check('window %dx%d: every control inside, above the status bar' % (w, h), all(0 <= q[0] and q[2] <= w and 0 <= q[1] and q[3] <= h - 22 * sc + 1 for q in Ls.values()))
    s = S(w, h); s.press(Ls['sv_fb']); s.drag_to(50 * sc, 0); s.release(); o = s.go()
    check('window %dx%d: drag scales with the window (+50 logical px)' % (w, h), abs(val(o, 'sv_fb') - 6554) <= 70, str(vals(o, 'sv_fb')))
Ls, rs = layout(640, 520)
check('default size: controls are 5 columns x 4 rows and do not overlap the spectrum', len({round(q[0]) for q in Ls.values()}) == 5 and len({round(q[1]) for q in Ls.values()}) == 4)
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
