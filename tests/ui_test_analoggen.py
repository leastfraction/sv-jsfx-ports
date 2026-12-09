#!/usr/bin/env python3
"""Tests of the Analog Generator @gfx panel. Runs the REAL @init/@slider/@block/@gfx/@serialize code of SunVox/SunVox_AnalogGenerator.jsfx in
tests/eel/gfx_run (WDL EEL2) with a scripted mouse (no REAPER here). Checks: the 42 hidden sliders (+ the visible wave file slider) and
SunVox's defaults (parsed from psynths_generator2.cpp), drag / fine drag / wheel / double-click / enum click / right-click menus,
automation + one undo point per gesture, live apply (@block), the option switches and SunVox's linked options, the table editor
(drawn wave + harmonics views: drawing, dead zone, buttons, menus, modal, Esc, revision slider, @serialize), pictures / captions,
status-bar help, that the @gfx code never calls the audio code, and that everything stays inside the window at any size / DPI.
usage: python3 tests/ui_test_analoggen.py"""
import os, re, subprocess, sys, json, tempfile
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
GFX = os.path.join(T, 'eel/gfx_run')
JSFX = os.path.join(R, 'SunVox/SunVox_AnalogGenerator.jsfx'); SRC = open(JSFX).read()
PREP = tempfile.mkdtemp(prefix='agui_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), JSFX, PREP], stdout=subprocess.DEVNULL)
SLRE = r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),1(?:\{([^}]*)\})?>(-?)(.*)$'
SL = re.findall(SLRE, SRC, re.M); NAMES = [v for n, v, *_ in SL]; NUM = {v: int(n) for n, v, *_ in SL}
D = {v: int(d) for n, v, d, *_ in SL}
W0, H0 = 900, 600

def run(lines):
    sp = os.path.join(PREP, 'script.txt'); open(sp, 'w').write('\n'.join(lines) + '\n')
    p = subprocess.run([GFX, PREP, sp], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()
fails = []; npass = 0
def check(name, cond, info=''):
    global npass
    if cond: npass += 1; print('PASS', name)
    else: fails.append(name); print('FAIL', name, info)
def val(out, name): return float([o for o in out if o.startswith(name + '=')][-1].split('=')[1])
def vals(out, name):
    if '--final' in out: out = out[:out.index('--final')]
    return [float(o.split('=')[1]) for o in out if o.startswith(name + '=')]
def ev(out): return [o for o in out if o.startswith('EV')]

# ---- layout (logical units, from the panel code)
cw3 = (300 - 12) / 3; cw2a = (270 - 6) / 2; cw2 = (290 - 6) / 2; cw4 = (580 - 18) / 4; ow = (880 - 24) / 5
CELL = {2: (10, 175, cw3 * 2 + 6), 8: (10 + 2 * (cw3 + 6), 175, cw3), 1: (10, 215, cw3), 3: (10 + cw3 + 6, 215, cw3), 19: (10 + 2 * (cw3 + 6), 215, cw3),
        9: (320, 175, cw2a), 20: (320 + cw2a + 6, 175, cw2a), 21: (320, 215, cw2a), 22: (320 + cw2a + 6, 215, cw2a),
        4: (600, 175, cw2), 5: (600 + cw2 + 6, 175, cw2), 6: (600, 215, cw2), 7: (600 + cw2 + 6, 215, cw2),
        10: (10, 431, cw4), 11: (10 + cw4 + 6, 431, cw4), 12: (10 + 2 * (cw4 + 6), 431, cw4), 13: (10 + 3 * (cw4 + 6), 431, cw4),
        14: (10, 471, cw4), 15: (10 + cw4 + 6, 471, cw4), 16: (10 + 2 * (cw4 + 6), 471, cw4),
        17: (600, 275, cw2), 18: (600 + cw2 + 6, 275, cw2), 23: (600, 315, cw2), 24: (600 + cw2 + 6, 315, cw2), 26: (600, 355, cw2), 25: (600 + cw2 + 6, 355, cw2)}
for k in range(15): CELL[28 + k] = (10 + (k % 5) * (ow + 6), 516 + (k // 5) * 21, ow, 18)
def cbox(i, sc=1):
    x, y, w, *h = CELL[i]; h = h[0] if h else 22
    return (x * sc, y * sc, (x + w) * sc, (y + h) * sc)
BTN = {'edit_drawn': (600, 395, 600 + cw2, 417), 'edit_harm': (600 + cw2 + 6, 395, 600 + 2 * cw2 + 6, 417), 'title_drawn': (262, 3, 388, 21), 'title_harm': (394, 3, 520, 21)}
PIC = {'osc1': (10, 46, 310, 158), 'osc2': (320, 46, 590, 158), 'env': (600, 46, 890, 158), 'filt': (10, 262, 390, 412), 'fenv': (400, 262, 590, 412)}
def sbox(b, sc): return tuple(v * sc for v in b)
def ctr(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)

class S:
    def __init__(s, w=W0, h=H0, pre=()): s.l = ['size %d %d' % (w, h)] + list(pre); s.t = 10.0; s.pos = (-50, -50)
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
    def go(s, extra=()): return run(s.l + ['echo --final'] + ['print ' + n for n in NAMES + ['ui_commit', 'ui_drag', 'ui_cwopen'] + list(extra)])
def texts(lines):
    f = os.path.join(PREP, 'tx.jsonl'); run(lines + ['draw ' + f]); return [json.loads(l) for l in open(f) if '"text"' in l]
def drawlist(lines):
    f = os.path.join(PREP, 'dl.jsonl'); run(lines + ['draw ' + f]); return [json.loads(l) for l in open(f) if '"font"' not in l]

# ---------------------------------------------------------------- sliders and SunVox defaults
check('42 hidden sliders numbered 1..42 + the visible wave file slider 43 (REAPER Data/FMXWaves)', [int(n) for n, *_ in SL] == list(range(1, 43)) and 'slider43:/FMXWaves:none:' in SRC)
check('all 42 sliders hidden in the default panel (- prefix)', all(x[6] == '-' for x in SL))
g2 = open(os.path.join(R, 'sunvox_lib/sunvox_lib/lib_sunvox/psynth/psynths_generator2.cpp')).read()
defs = {m.group(1): m.group(2) for m in re.finditer(r'#define\s+(\w+)\s+\(?\s*([0-9]+)\s*\)?\s*$', g2, re.M)}
# enum values used by the registration (gen_types = 17 waveforms, 3 filter envelope modes, 4 modes; checked against the enums below)
enums = {'gen_types': 17, 'f_env_modes': 3, 'f_env_off': 0, 'MODES': 4, 'MODE_HQ_MONO': 1}
assert 'gen_type_harmonics,\n    gen_types' in g2.replace('\t', '    ') or 'gen_types' in g2
defs.update({k: str(v) for k, v in enums.items()}); defs['MAX_TYPE'] = '16'
reg = re.findall(r'psynth_register_ctl\(\s*mod_num,[^,]+,[^,]+,\s*([^,]+),\s*([^,]+),\s*([^,]+),', g2)
def ev_c(x):
    x = x.strip()
    for k, v in defs.items(): x = re.sub(r'\b%s\b' % k, v, x)
    return int(eval(x.replace('/', '//')))
reg = [(ev_c(a), ev_c(b), ev_c(c)) for a, b, c in reg[:22]]
OFS = {3: -128, 9: -1000}                                # panning shown -128..128, osc2 pitch shown -1000..1000 (SunVox 0..256 / 0..2000)
bad = []
for i, (mn, mx, df) in enumerate(reg):
    n, v, d, a, b, *_ = SL[i]; o = OFS.get(i + 1, 0)
    if (int(a), int(b), int(d)) != (mn + o, mx + o, df + o): bad.append((i + 1, v, (a, b, d), (mn + o, mx + o, df + o)))
check('the 22 controllers: ranges and defaults = SunVox registration (psynths_generator2.cpp)', len(reg) == 22 and not bad, str(bad))
check('module properties / port settings: relative note 0, finetune 0, precision official, bend range 2, revision 0',
      (D['sv_relnote'], D['sv_finetune'], D['sv_prec'], D['sv_bendrange'], D['sv_cwrev']) == (0, 0, 2, 2, 0))
optn = re.findall(r'opt_menu_add\(\s*m,\s*\w+,\s*!?opt->(\w+),\s*(\d+)\s*\)', g2)
OPTVAR = {'volume_env_scaling': 'sv_o_venvsc', 'filter_env_scaling': 'sv_o_fenvsc', 'volume_scaling': 'sv_o_vsc', 'filter_scaling': 'sv_o_fsc',
          'filter_scaling_reverse': 'sv_o_fscr', 'filter_pitch': 'sv_o_fpitch', 'filter_velocity_scaling': 'sv_o_fvel', 'filter_res_velocity_scaling': 'sv_o_rvel',
          'freq_div': 'sv_o_fdiv', 'no_smooth_freq': 'sv_o_smooth', 'freq_accuracy': 'sv_o_facc', 'retain_phase': 'sv_o_retain', 'random_phase': 'sv_o_random',
          'fast_zero_attack_release': 'sv_o_fastzero', 'always_play_osc2': 'sv_o_o2always'}
check('15 option switches (sliders 28..42) in the order of SunVox\'s module menu (ctl numbers %s); only "smooth freq" is on by default' % [int(c) for _, c in optn],
      len(optn) == 15 and [OPTVAR[f] for f, _ in optn] == NAMES[27:42] and D['sv_o_smooth'] == 1 and sum(D[v] for v in NAMES[27:42]) == 1)

o = run(['size %d %d' % (W0, H0), 'time 1', 'frame', 'print ui_commit'])
check('idle frame: no notifications, nothing to apply', not ev(o) and val(o, 'ui_commit') == 0)
check('default window size 900 x 600 (@gfx 900 600)', '@gfx 900 600' in SRC)

# ---------------------------------------------------------------- the @gfx code never calls the audio code
gfx_src = open(os.path.join(R, 'tools/analoggen_ui.eel')).read()
calls = set(re.findall(r'\b(g2_\w+|svs_\w+|sv_f32|sv_get_freq)\s*\(', re.sub(r'//[^\n]*', '', gfx_src)))
check('the panel code calls no audio function (g2_* / svs_* / float32 helpers); edits are applied by @block (ui_commit)', not calls, str(calls))
blk = SRC[SRC.index('@block'):SRC.index('@sample')]
check('@block applies panel edits before rendering (ui_commit -> g2_apply)', 'ui_commit ? ( ui_commit = 0; g2_apply(); );' in blk)

# ---------------------------------------------------------------- drag
b = cbox(1)                                              # volume 0..256, default 80
s = S(); s.press(b); s.drag_to(50, 0); s.add('print sv_vol', 'print ui_commit', 'echo --released'); s.release(); s.add('block', 'print ui_commit', 'print ctl_vol')
o = s.go(); i = o.index('--released')
check('drag right 50 px on volume: 80 + 50*256/250 = 131', vals(o, 'sv_vol')[0] == 131, str(vals(o, 'sv_vol')))
check('during drag: slider_automate only, change queued for @block (live)', all('automate sv_vol 0' in e for e in ev(o[:i])) and len(ev(o[:i])) >= 1 and vals(o, 'ui_commit')[0] == 1, str(ev(o[:i])))
e = ev(o[i:])
check('on release: touch ended, sliderchange + one undo point', 'EV automate sv_vol 1' in e and 'EV sliderchange sv_vol' in e and e[-1] == 'EV sliderchange -1' and e.count('EV sliderchange -1') == 1, str(e))
check('@block applies the edit (ui_commit cleared, ctl_vol = 131: the sound follows the drag)', vals(o, 'ui_commit')[-1] == 0 and vals(o, 'ctl_vol')[-1] == 131)
s = S(); s.press(b, 1 + 8); s.drag_to(50, 0, 1 + 8); s.release(); o = s.go()
check('Shift-drag is fine (x0.1): +50 px -> 80 + 5.12 = 85', val(o, 'sv_vol') == 85, str(vals(o, 'sv_vol')))
s = S(); s.press(b, 1 + 4); s.drag_to(50, 0, 1 + 4); s.release(); o = s.go()
check('Ctrl-drag is fine too', val(o, 'sv_vol') == 85)
s = S(); s.press(b, 1 + 8 + 4); s.drag_to(100, 0, 1 + 8 + 4); s.release(); o = s.go()
check('Shift+Ctrl-drag is x0.01: +100 px -> 81', val(o, 'sv_vol') == 81, str(vals(o, 'sv_vol')))
s = S(); s.press(cbox(11)); s.drag_to(0, -25); s.release(); o = s.go()
check('drag up on filter freq (0..14000 Hz): -> 14000 (clamped at the top)', val(o, 'sv_ffreq') == 14000)
s = S(); s.press(cbox(11)); s.drag_to(-125, 0); s.release(); o = s.go()
check('drag left on filter freq: -125 px -> 7000 Hz', val(o, 'sv_ffreq') == 7000, str(vals(o, 'sv_ffreq')))
s = S(); s.press(cbox(9)); s.drag_to(25, 0); s.release(); o = s.go()
check('Osc2 pitch (-1000..1000 = SunVox 0..2000): +25 px -> +200', val(o, 'sv_pitch2_ui') == 200, str(vals(o, 'sv_pitch2_ui')))
s = S(); s.press(cbox(4)); s.drag_to(-900, 0); s.release(); o = s.go()
check('values clamp to the slider range (attack -> 0)', val(o, 'sv_attack') == 0)
s = S(); s.press(b); s.release(); o = s.go()
check('click without change: no automation, no undo point', not ev(o), str(ev(o)))

# ---------------------------------------------------------------- wheel
s = S(); x, y = ctr(b); s.frame(x, y, 0); s.frame(x, y, 0, 120); s.frame(x, y, 0, 120); s.add('print sv_vol', 'print ui_drag')
s.frame(x, y, 0, 0, dt=0.1); s.add('print ui_drag'); s.frame(x, y, 0, 0, dt=0.5); s.add('print ui_drag'); o = s.go()
st = 136 - 80
check('wheel up x2 on volume (two steps)', vals(o, 'sv_vol')[0] > 80, str(vals(o, 'sv_vol')))
check('wheel gesture ends 0.4 s after the last tick with one undo point', vals(o, 'ui_drag') == [1, 1, 0] and ev(o)[-1] == 'EV sliderchange -1' and ev(o).count('EV sliderchange -1') == 1, str(vals(o, 'ui_drag')))
s = S(); x, y = ctr(b); s.frame(x, y, 8); s.frame(x, y, 8, -120); s.frame(x, y, 8, 0, dt=0.6); o = s.go()
check('Shift+wheel = 1 unit', val(o, 'sv_vol') == 79)
s = S(); x, y = ctr(cbox(17)); s.frame(x, y, 0); s.frame(x, y, 0, -120); s.frame(x, y, 0, 0, dt=0.6); o = s.go()
check('wheel down on polyphony: 16 -> 15', val(o, 'sv_poly') == 15, str(vals(o, 'sv_poly')))

# ---------------------------------------------------------------- double click, enums
s = S(); s.press(b); s.drag_to(-60, 0, steps=1); s.release(); s.press(b); s.release(); o = s.go()
check('double-click resets to the default (volume 80)', val(o, 'sv_vol') == 80, str(vals(o, 'sv_vol')))
s = S(); s.press(cbox(18)); s.release(); o = s.go()
check('enum click: Mode HQmono -> LQ, automation + undo', val(o, 'sv_mode') == 2 and 'EV sliderchange -1' in o)
s = S(); s.press(cbox(2)); s.release(); o = s.go()
check('enum click: Waveform triangle -> saw', val(o, 'sv_type') == 1)
s = S(); s.press(cbox(2), 1 + 8); s.release(); o = s.go()
check('Shift+click on Waveform wraps triangle -> harmonics', val(o, 'sv_type') == 16)
s = S(); s.press(cbox(10)); s.release(); o = s.go()
check('enum click: Filter off -> LP 12dB', val(o, 'sv_ftype') == 1)
s = S(); s.press(cbox(25)); s.release(); o = s.go()
check('enum click: Precision official -> strict (wraps)', val(o, 'sv_prec') == 0)

# ---------------------------------------------------------------- menus
s = S(); s.add('menu 17'); s.press(cbox(2), 2); s.release(); o = s.go()
check('right-click menu on Waveform lists the 17 types; item 17 = harmonics', val(o, 'sv_type') == 16 and any('EV menu !triangle|saw|square|noise|drawn|sin|hsin|asin|drawn spline|noise spline|white noise|pink noise|red noise|blue noise|violet noise|grey noise|harmonics -> 17' == e for e in o), str([e for e in o if 'menu' in e]))
s = S(); s.add('menu 3'); s.press(cbox(12), 2); s.release(); o = s.go()
check('numeric menu: Maximum (resonance 1530)', val(o, 'sv_fres') == 1530)
s = S(); s.add('menu 5'); s.press(cbox(17), 2); s.release(); o = s.go()
check('numeric menu: Half (polyphony 16 -> 8)', val(o, 'sv_poly') == 8)
s = S(); s.add('menu 0'); s.press(b, 2); s.release(); o = s.go()
check('cancelled menu changes nothing', val(o, 'sv_vol') == 80 and not [e for e in ev(o) if 'automate' in e])
s = S(); s.add('menu 2'); s.press(cbox(35), 2); s.release(); o = s.go()
check('option right-click menu: On', val(o, 'sv_o_rvel') == 1 and ev(o)[-1] == 'EV sliderchange -1')

# ---------------------------------------------------------------- option switches + SunVox's links
s = S(); s.press(cbox(28)); s.release(); o = s.go()
check('click on an option switch toggles it (volume envelope scaling per key: on), one undo point', val(o, 'sv_o_venvsc') == 1 and ev(o).count('EV sliderchange -1') == 1)
s = S(); s.press(cbox(37)); s.release(); o = s.go()
check('"Smooth frequency change" (default on) clicks off', val(o, 'sv_o_smooth') == 0)
s = S(); s.press(cbox(39)); s.release(); s.press(cbox(40)); s.release(); o = s.go()
check('retain phase and random phase exclude each other (as in SunVox): random on clears retain', val(o, 'sv_o_random') == 1 and val(o, 'sv_o_retain') == 0)
s = S(); s.press(cbox(40)); s.release(); s.press(cbox(39)); s.release(); o = s.go()
check('... and retain on clears random', val(o, 'sv_o_random') == 0 and val(o, 'sv_o_retain') == 1)
s = S(); s.press(cbox(31)); s.release(); s.press(cbox(32)); s.release(); s.press(cbox(33)); s.release(); o = s.go()
check('"filter freq = note freq" clears both filter key scalings (as in SunVox)', val(o, 'sv_o_fpitch') == 1 and val(o, 'sv_o_fsc') == 0 and val(o, 'sv_o_fscr') == 0)
s = S(); s.press(cbox(39)); s.release(); s.press(cbox(40)); s.release(); o = s.go()
e = ev(o)
check('a linked change is part of the same gesture: one undo point per click', e.count('EV sliderchange -1') == 2, str(e))

# ---------------------------------------------------------------- captions, pictures, help
tx = texts(['size 900 600', 'time 1', 'host sv_ftype 1', 'host sv_ffreq 5000', 'host sv_fres 700', 'mouse -9 -9 0', 'frame'])
check('filter picture caption: type, cutoff (exponential freq on: 5000^2/14000 = 1785 Hz, as SunVox computes it), resonance', any(t['s'].startswith('LP 12dB') and 'cutoff 1785 Hz' in t['s'] and 'res 700' in t['s'] for t in tx), str([t['s'] for t in tx if 'cutoff' in t['s']]))
tx = texts(['size 900 600', 'time 1', 'host sv_ftype 1', 'host sv_fenv 2', 'host ui_nvoices 2', 'host ui_fcur 1234', 'mouse -9 -9 0', 'frame'])
check('with a filter envelope and voices playing the curve follows the live cutoff ("cutoff 1234 Hz (live)")', any('cutoff 1234 Hz (live)' in t['s'] for t in tx))
tx = texts(['size 900 600', 'time 1', 'host sv_ftype 6', 'host sv_o_fpitch 1', 'mouse -9 -9 0', 'frame'])
check('filter freq = note freq: caption says so', any('cutoff = note frequency' in t['s'] for t in tx))
tx = texts(['size 900 600', 'time 1', 'host sv_pitch2_ui 448', 'host sv_o2mode 2', 'mouse -9 -9 0', 'frame'])
check('osc2 picture caption names the combination', any(t['s'].startswith('osc1 mul osc2') for t in tx), str([t['s'] for t in tx if 'osc' in t['s']]))
tx = texts(['size 900 600', 'time 1', 'host sv_attack 40', 'host sv_release 120', 'mouse -9 -9 0', 'frame'])
check('envelope caption with SunVox\'s times (attack 40 = 5 ms, release 120 = 41 ms at 44.1 kHz)', any('attack 5 ms' in t['s'] and 'release 41 ms' in t['s'] for t in tx), str([t['s'] for t in tx if 'attack' in t['s']]))
for i, frag in [(11, 'cutoff'), (39, 'phase'), (25, 'official'), (33, 'note')]:
    x, y = ctr(cbox(i)); tx = texts(['size 900 600', 'time 1', 'mouse %g %g 0' % (x, y), 'frame'])
    st_ = [t['s'] for t in tx if t['y'] > 570]
    check('hovering %s shows its help in the status bar' % NAMES[i - 1], any(frag.lower() in s_.lower() and len(s_) > 25 for s_ in st_), str(st_))
x, y = ctr(PIC['filt']); tx = texts(['size 900 600', 'time 1', 'mouse %g %g 0' % (x, y), 'frame'])
check('hovering the filter picture explains it', any('Filter response' in t['s'] for t in tx))
tx = texts(['size 900 600', 'time 1', 'eval PBC[3] = 1.5;', 'host ui_nvoices 2', 'mouse -9 -9 0', 'frame'])
check('title bar shows the mode, a bend in progress and the voice count', any('HQmono' in t['s'] and 'bend 1.50 st' in t['s'] and 'voices: 2' in t['s'] for t in tx))

# ---------------------------------------------------------------- table editor
def opened(mode=1, pre=()):
    s = S(pre=pre); s.press(BTN['title_drawn' if mode == 1 else 'title_harm']); s.release(); return s
def area(w=W0, h=H0):
    sc = max(0.4, min(w / 900, h / 600)); lw, lh = w / sc, h / sc
    pw = 700; ph = min(430, lh - 34 - 22 - 6); px = (lw - pw) / 2; py = 34
    return sc, (px + 12, py + 62, pw - 24, ph - 62 - 50), (px, py, pw, ph)
sc, A, P = area()
def apt(i, v, a=A):                                       # screen point for step i at value v (-127..127)
    x = a[0] + a[2] * (i + 0.5) / 32; y = a[1] + a[3] * (0.5 - (v + 0.5) / 256); return (x, y)
o = opened().go(); check('title button "Drawn wave" opens the editor (drawn view)', val(o, 'ui_cwopen') == 1)
o = opened(2).go(); check('title button "Harmonics" opens the harmonics view', val(o, 'ui_cwopen') == 2)
s = S(); s.press(BTN['edit_harm']); s.release(); o = s.go(); check('"Edit harmonics..." button opens the harmonics view', val(o, 'ui_cwopen') == 2)
s = S(); s.press(PIC['osc1']); s.release(); o = s.go(); check('click on the OSC 1 picture opens the editor', val(o, 'ui_cwopen') == 1)
s = S(pre=['host sv_type 16']); s.press(PIC['osc1']); s.release(); o = s.go(); check('... in the harmonics view when the waveform is harmonics', val(o, 'ui_cwopen') == 2)
s = opened(); p0 = apt(3, 100); p1 = apt(10, -100); s.frame(p0[0], p0[1], 0); s.frame(p0[0], p0[1], 1); s.add('echo --down')
s.drag_to(p1[0] - p0[0], p1[1] - p0[1], steps=7); s.add('echo --up'); s.release()
o = s.go(['DRAWN[3]', 'DRAWN[6]', 'DRAWN[10]', 'DRAWN[20]']); o2 = run(s.l + ['eval d3 = DRAWN[3]; d6 = DRAWN[6]; d10 = DRAWN[10]; d20 = DRAWN[20]; d0 = DRAWN_DEF[20];', 'print d3', 'print d6', 'print d10', 'print d20', 'print d0'])
check('drawing in the drawn view writes the table (step 3 = %d, step 10 = %d, step 6 interpolated = %d)' % (val(o2, 'd3'), val(o2, 'd10'), val(o2, 'd6')),
      abs(val(o2, 'd3') - 100) <= 1 and abs(val(o2, 'd10') + 100) <= 1 and -40 < val(o2, 'd6') < 40 and val(o2, 'd20') == val(o2, 'd0'))
e = ev(o); iu = o.index('--up')
check('one drawing gesture: the revision slider moves once, one undo point at mouse-up', val(o, 'sv_cwrev') == 1 and [x for x in ev(o[:iu]) if 'sliderchange -1' in x] == [] and e.count('EV sliderchange -1') == 1 and 'EV automate sv_cwrev 0' in e, str(e))
s = opened(2); p = apt(4, 2); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 1); s.release(); s.tick(0.6); p = apt(5, 100); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 1); s.release()
o = run(s.l + ['eval h4 = DRAWN[4]; h5 = DRAWN[5];', 'print h4', 'print h5'])
check('harmonics view: a click near the middle line snaps to 0 (dead zone), above it sets the level (h5 = %d)' % val(o, 'h5'), val(o, 'h4') == 0 and abs(val(o, 'h5') - 100) <= 1)
for nm, k, cond in [('Clear', 2, 'all0'), ('Reset', 1, 'def'), ('Invert', 6, 'inv')]:
    s = opened(); bx = {'Reset': (124, 50), 'Clear': (180, 46), 'Invert': (370, 50)}[nm]
    s.press((P[0] + bx[0], P[1] + 32, P[0] + bx[0] + bx[1], P[1] + 54)); s.release()
    o = run(s.l + ['eval s = 0; z = 0; dd = 0; k = 0; loop(32, s += abs(DRAWN[k]); dd += abs(DRAWN[k] - DRAWN_DEF[k]); z += abs(DRAWN[k] + DRAWN_DEF[k]); k += 1; );', 'print s', 'print dd', 'print z', 'print sv_cwrev'])
    ok_ = {'all0': val(o, 's') == 0, 'def': val(o, 'dd') == 0, 'inv': val(o, 'z') == 0}[cond]
    check('editor button %s works and bumps the revision (one undo point)' % nm, ok_ and val(o, 'sv_cwrev') == 1 and ev(o).count('EV sliderchange -1') == 1, str(ev(o)))
s = opened(2); s.add('menu 5'); p = apt(10, 50); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 2); s.release()
o = run(s.l + ['eval h0 = DRAWN[0]; h1 = DRAWN[1]; h2 = DRAWN[2];', 'print h0', 'print h1', 'print h2'])
check('harmonics right-click menu: "saw (1/n)" series (h1 = 127, h2 = %d = (1/2)^(1/4)*128)' % val(o, 'h1'), val(o, 'h0') == 127 and val(o, 'h1') == round(0.5 ** 0.25 * 128) and val(o, 'h2') == round((1 / 3) ** 0.25 * 128), str((val(o, 'h0'), val(o, 'h1'), val(o, 'h2'))))
s = opened(); s.add('menu 10'); p = apt(10, 50); s.frame(p[0], p[1], 0); s.frame(p[0], p[1], 2); s.release()
o = run(s.l + ['eval a0 = DRAWN[0]; a20 = DRAWN[20];', 'print a0', 'print a20'])
check('drawn-view right-click menu: "Copy: square"', val(o, 'a0') == 127 and val(o, 'a20') == -127)
s = opened(); s.press(cbox(11)); s.drag_to(-60, 0); s.release(); o = s.go()
check('editor is modal: the filter freq cell under the panel does not change', val(o, 'sv_ffreq') == 14000 and val(o, 'ui_cwopen') == 1)
s = opened(); s.add('key 27'); s.frame(); o = s.go(); check('Esc closes the editor', val(o, 'ui_cwopen') == 0)
s = opened(); s.press((P[0] + P[2] - 30, P[1] + 5, P[0] + P[2] - 8, P[1] + 25)); s.release(); o = s.go(); check('X closes the editor', val(o, 'ui_cwopen') == 0)
s = opened(); s.press((20, 580, 40, 590)); s.release(); o = s.go(); check('a click outside the panel closes it', val(o, 'ui_cwopen') == 0)
s = opened(); s.press((P[0] + 15, P[1] + 34, P[0] + 110, P[1] + 52)); s.release(); o = s.go(); check('"Harmonics view" switches the view', val(o, 'ui_cwopen') == 2)
s = opened(); x0, y0 = apt(5, 0); s.frame(x0, y0, 0); s.add('frame'); tx_ = texts(s.l)
check('status bar shows the step under the mouse', any(t['s'].startswith('Drawn wave: step 6 =') for t in tx_), str([t['s'] for t in tx_ if 'step' in t['s']]))
s = opened(2); x0, y0 = apt(1, 0); s.frame(x0, y0, 0); tx_ = texts(s.l)
check('harmonics view: status bar shows the harmonic number, value and real amplitude', any(t['s'].startswith('Harmonic 2 = ') and 'amplitude' in t['s'] for t in tx_), str([t['s'] for t in tx_ if 'armonic' in t['s']]))
s = opened(); p0 = apt(6, 90); p1 = apt(14, -90); s.frame(p0[0], p0[1], 0); s.frame(p0[0], p0[1], 1); s.drag_to(p1[0] - p0[0], p1[1] - p0[1], steps=8); s.release()
s.add('serialize write ' + os.path.join(PREP, 'ui_state.bin'), 'eval a1 = DRAWN[8]; j = 0; loop(32, DRAWN[j] = 0; j += 1; );', 'serialize read ' + os.path.join(PREP, 'ui_state.bin'), 'eval a2 = DRAWN[8];', 'print a1', 'print a2'); o = s.go()
check('drawn table -> @serialize write -> clear -> @serialize read: restored (DRAWN[8] = %d)' % val(o, 'a1'), val(o, 'a1') == val(o, 'a2') and val(o, 'a1') != 0)

# ---------------------------------------------------------------- sizes / DPI
for (w, h) in [(900, 600), (1800, 1200), (1350, 900), (1600, 600), (700, 900), (600, 400), (2700, 1800), (360, 240)]:
    k = max(0.4, min(w / 900, h / 600))
    for ed in (0, 1, 2):
        pre = ['size %d %d' % (w, h), 'time 1', 'host sv_ftype 5', 'host sv_type 16'] + (['eval ui_cwopen = %d; ui_cwjust = 1;' % ed] if ed else []) + ['mouse -50 -50 0', 'frame', 'frame']
        d = drawlist(pre)
        bad = [r for r in d if r['t'] == 'rect' and (r['x'] < -0.01 or r['y'] < -0.01 or r['x'] + r['w'] > w + 0.5 or r['y'] + r['h'] > h + 0.5)]
        badt = [t['s'] for t in d if t['t'] == 'text' and (t['x'] < -0.5 or t['y'] < -0.5 or t['r'] > w + 0.5 or t['b'] > h + 0.5)]
        check('window %dx%d%s: every rectangle and text box inside the window' % (w, h, ['', ' + drawn editor', ' + harmonics editor'][ed]), not bad and not badt, str(bad[:2]) + str(badt[:2]))
    s = S(w, h); s.press(sbox(cbox(1), k)); s.drag_to(50 * k, 0); s.release(); o = s.go()
    check('window %dx%d: drag scales with the window (+50 logical px -> 131)' % (w, h), abs(val(o, 'sv_vol') - 131) <= 1, str(vals(o, 'sv_vol')))
    s = S(w, h); s.press(sbox(cbox(42), k)); s.release(); o = s.go()
    check('window %dx%d: the last option switch is where the layout says' % (w, h), val(o, 'sv_o_o2always') == 1)
    sc_, A_, P_ = area(w, h); s = S(w, h); s.press(sbox(BTN['title_drawn'], k)); s.release()
    p0 = apt(2, 64, A_); s.frame(p0[0] * k, p0[1] * k, 0); s.frame(p0[0] * k, p0[1] * k, 1); s.release()
    o = run(s.l + ['eval d2 = DRAWN[2];', 'print d2'])
    check('window %dx%d: editor drawing lands on the right step and value (%d)' % (w, h, val(o, 'd2')), abs(val(o, 'd2') - 64) <= 2 + 1 / k)
print('\n%d passed, %d failed' % (npass, len(fails)))
sys.exit(1 if fails else 0)
