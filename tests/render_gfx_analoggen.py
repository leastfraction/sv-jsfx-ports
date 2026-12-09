#!/usr/bin/env python3
"""Offline render of the Analog Generator @gfx panel (NOT a REAPER screenshot): the real @init/@slider/@gfx code runs in
tests/eel/gfx_run (WDL EEL2), every gfx_* call is recorded, and this script replays the draw list with PIL
(Liberation Sans stands in for REAPER's system font, so text metrics / anti-aliasing differ a little).
usage: python3 tests/render_gfx_analoggen.py OUT.png [--w 720 --h 380] [--state default|demo] [--hover N] [--pixel-scale 2] [--editor] [--mouse X,Y] [--bend ST]\n(--hover N: mouse over the N-th value cell, in drawing order)"""
import os, sys, json, subprocess, tempfile, argparse
from PIL import Image, ImageDraw, ImageFont
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
FD = '/usr/share/fonts/truetype/liberation/'
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--w', type=int, default=900); ap.add_argument('--h', type=int, default=600)
ap.add_argument('--state', default='demo'); ap.add_argument('--hover', default=''); ap.add_argument('--pixel-scale', type=int, default=1)
ap.add_argument('--caption', default='1'); ap.add_argument('--editor', action='store_true', help='open the custom wave editor')
ap.add_argument('--mouse', default='', help='mouse position X,Y in logical 900x600 units (scaled to the window)'); ap.add_argument('--bend', type=float, default=0.0, help='show a bend of this many semitones on channel 1')
a = ap.parse_args()
prep = tempfile.mkdtemp(prefix='svr_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_AnalogGenerator.jsfx'), prep], stdout=subprocess.DEVNULL)
# demo patch: saw + detuned osc2 (pitch +7 semitones), resonant 12 dB LP filter with an envelope, slow attack / release, 3 voices playing
DEMO_SL = [('sv_type', 1), ('sv_attack', 40), ('sv_release', 120), ('sv_pitch2_ui', 448), ('sv_o2vol', 22000), ('sv_ftype', 1), ('sv_ffreq', 2400),
           ('sv_fres', 1100), ('sv_fatk', 20), ('sv_frel', 90), ('sv_fenv', 2), ('sv_mode', 0), ('sv_pan_ui', -20), ('sv_o_vsc', 1)]
HARM_SL = [('sv_type', 16), ('sv_attack', 10), ('sv_release', 60), ('sv_ftype', 5), ('sv_ffreq', 6000), ('sv_fres', 400)]
sc = [ 'size %d %d' % (a.w, a.h), 'time 1' ]
if a.state == 'demo':
    sc += ['host %s %s' % kv for kv in DEMO_SL]
    sc += ['host ui_nvoices 3', 'host ui_fcur 1850']
elif a.state == 'harm':
    sc += ['host %s %s' % kv for kv in HARM_SL]
    sc += ['eval k = 0; loop(32, DRAWN[k] = (k === 0 ? 127 : k === 1 ? -90 : k === 2 ? 100 : k === 4 ? 70 : k === 6 ? -60 : k === 8 ? 50 : k === 11 ? 40 : 0); k += 1; );']
elif a.state.startswith('type'):
    sc += ['host sl2 %s' % a.state[4:], 'host sl4 60', 'host sl5 100']
if a.bend: sc += ['eval PBC[0] = %g;' % a.bend]
if a.editor: sc += ['eval ui_cwopen = %d; ui_cwjust = 1;' % (2 if a.state == 'harm' else 1)]
sc += ['mouse -10 -10 0', 'frame']
if a.editor: sc += ['frame']
if a.hover:
    sc += ['echo --hover']
sc += ['draw ' + os.path.join(prep, 'dl.jsonl')]
if a.hover:
    # hover frame: find the cell from the idle layout first
    idle = os.path.join(prep, 'idle.jsonl'); open(os.path.join(prep, 's1.txt'), 'w').write('\n'.join(sc[:-2] + ['draw ' + idle]) + '\n')
    subprocess.run([os.path.join(T, 'eel/gfx_run'), prep, os.path.join(prep, 's1.txt')], capture_output=True)
    tx = [json.loads(l) for l in open(idle) if '"text"' in l]; cells = [t for t in tx if t['f'] == 1]
    t = cells[int(a.hover)]
    sc = sc[:-2] + (['host ui_nvoices 3'] if a.state == 'demo' else []) + ['mouse %g %g 0' % ((t['x'] + t['r']) / 2, (t['y'] + t['b']) / 2), 'frame', 'draw ' + os.path.join(prep, 'dl.jsonl')]
if a.mouse:
    mx, my = (float(v) for v in a.mouse.split(',')); k = min(a.w / 900, a.h / 600)
    sc = sc[:-1] + ['mouse %g %g 0' % (mx * k, my * k), 'frame', sc[-1]]
open(os.path.join(prep, 's.txt'), 'w').write('\n'.join(sc) + '\n')
p = subprocess.run([os.path.join(T, 'eel/gfx_run'), prep, os.path.join(prep, 's.txt')], capture_output=True, text=True)
assert p.returncode == 0, p.stderr

K = a.pixel_scale; W, H = a.w * K, a.h * K
img = Image.new('RGB', (W, H), (0, 0, 0)); fonts = {}
def font(idx):
    face, sz, fl = fonts[idx]
    return ImageFont.truetype(FD + ('LiberationSans-Bold.ttf' if fl == 98 else 'LiberationSans-Regular.ttf'), max(1, round(sz * K)))
cur = 0
for line in open(os.path.join(prep, 'dl.jsonl')):
    d = json.loads(line)
    if d['t'] == 'font': fonts[d['i']] = (d['face'], d['sz'], d['fl'])
    elif d['t'] == 'rect':
        r, g, b, al = d['c']; x, y, w, h = d['x'] * K, d['y'] * K, d['w'] * K, d['h'] * K
        box = (int(x), int(y), int(x + w), int(y + h))
        if box[2] <= box[0] or box[3] <= box[1]: continue
        if al >= 1: img.paste((int(r * 255 + .5), int(g * 255 + .5), int(b * 255 + .5)), box)
        else:
            reg = img.crop(box); ov = Image.new('RGB', reg.size, (int(r * 255 + .5), int(g * 255 + .5), int(b * 255 + .5)))
            img.paste(Image.blend(reg, ov, al), box)
    elif d['t'] == 'text':
        f = font(d['f']); dr = ImageDraw.Draw(img); s = d['s']
        x0, y0, x1, y1 = d['x'] * K, d['y'] * K, d['r'] * K, d['b'] * K; fl = d['fl']
        bb = f.getbbox(s); tw = f.getlength(s); th = f.size * 1.15          # font line height ~ 1.15 em (GDI style)
        tx = x0 + ((x1 - x0) - tw) / 2 if fl & 1 else (x1 - tw if fl & 2 else x0)
        ty = y0 + ((y1 - y0) - th) / 2 if fl & 4 else (y1 - th if fl & 8 else y0)
        c = tuple(int(v * 255 + .5) for v in d['c'][:3])
        dr.text((tx, ty - f.size * 0.04), s, font=f, fill=c)
if a.caption == '1':
    c1 = 'MOCKUP - offline render of the real @gfx code (EEL2 + PIL, Liberation Sans), not a REAPER screenshot.'
    c2 = 'REAPER fonts / anti-aliasing differ slightly. Window %dx%d%s.' % (a.w, a.h, ', drawn at %dx pixels' % K if K > 1 else '')
    f = ImageFont.truetype(FD + 'LiberationSans-Regular.ttf', (12 if W >= 600 * K // 1 else 9) * K)
    bar = 34 * K; out = Image.new('RGB', (W, H + bar), (236, 238, 240)); out.paste(img, (0, bar))
    dd = ImageDraw.Draw(out); dd.text((8 * K, 3 * K), c1, font=f, fill=(120, 40, 40)); dd.text((8 * K, 18 * K), c2, font=f, fill=(90, 90, 90)); img = out
img.save(a.out); print('wrote', a.out, img.size)
