#!/usr/bin/env python3
"""Offline render of the FMX @gfx panel (NOT a REAPER screenshot): the real @init/@slider/@gfx code runs in
tests/eel/gfx_run (WDL EEL2), every gfx_* call is recorded, and this script replays the draw list with PIL
(Liberation Sans stands in for REAPER's system font, so text metrics / anti-aliasing differ a little).
usage: python3 tests/render_gfx_fmx.py OUT.png [--w 780 --h 620] [--state default|demo] [--hover N] [--pixel-scale 2] [--editor] [--mouse X,Y] [--bend ST]\n(--hover N: mouse over the N-th value cell, in drawing order)"""
import os, sys, json, subprocess, tempfile, argparse
from PIL import Image, ImageDraw, ImageFont
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
FD = '/usr/share/fonts/truetype/liberation/'
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--w', type=int, default=780); ap.add_argument('--h', type=int, default=620)
ap.add_argument('--state', default='demo'); ap.add_argument('--hover', default=''); ap.add_argument('--pixel-scale', type=int, default=1)
ap.add_argument('--caption', default='1'); ap.add_argument('--editor', action='store_true', help='open the custom wave editor')
ap.add_argument('--mouse', default='', help='mouse position X,Y in logical 780x620 units (scaled to the window)'); ap.add_argument('--bend', type=float, default=0.0, help='show a bend of this many semitones on channel 1')
a = ap.parse_args()
prep = tempfile.mkdtemp(prefix='svr_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_FMX.jsfx'), prep], stdout=subprocess.DEVNULL)
# demo patch: "DX algorithm 5" e-piano-ish (three 2-op stacks: op1 -> op2, op3 -> op4, op5 -> op6, feedback on op 1)
DEMO = {'o1_vol': 12000, 'o1_fmul': 1000, 'o1_out': 32, 'o1_a': 0, 'o1_d': 900, 'o1_s': 0, 'o1_dc': 2, 'o1_fb': 5000,
        'o2_vol': 20000, 'o2_fmul': 1000, 'o2_out': 1, 'o2_a': 1, 'o2_d': 2500, 'o2_s': 6000, 'o2_r': 700, 'o2_sus': 1,
        'o3_vol': 14000, 'o3_fmul': 14000, 'o3_out': 8, 'o3_d': 300, 'o3_s': 0, 'o3_dc': 1, 'o3_vel': 100,
        'o4_vol': 9000, 'o4_fmul': 1000, 'o4_out': 1, 'o4_d': 1200, 'o4_s': 0, 'o4_sus': 1,
        'o5_vol': 18000, 'o5_fmul': 1000, 'o5_out': 2, 'o5_a': 1, 'o5_d': 700, 'o5_s': 9000, 'o5_dc': 2, 'o5_sus': 1, 'o5_wave': 0,
        'o6_a': 3, 'o6_d': 2500, 'o6_s': 12000, 'o6_r': 600, 'o6_rc': 1,
        'sv_poly': 8, 'sv_stereo': 1, 'sv_pan_ui': -12, 'sv_vol': 20000}
sc = [ 'size %d %d' % (a.w, a.h), 'time 1' ]
if a.state == 'demo':
    sc += ['host %s %d' % kv for kv in DEMO.items()]
    sc += ['host ui_opact 127', 'host ui_nvoices 3']
    # custom wave of the demo: an e-piano-like tine (fundamental + 2nd / 3rd / 5th harmonic, a little drawn wobble), 16 bit values
    sc += ['eval k = 0; loop(256, x = 0.62 * sin(6.283185307 * k / 256) + 0.28 * sin(12.566370614 * k / 256 + 0.6) + 0.14 * sin(18.849555921 * k / 256 + 1.2) + 0.06 * sin(31.415926535 * k / 256 + 2.0); CW[k] = floor(x * 32768 + 0.5) / 32768; k += 1; ); CW[256] = CW[0];']
if a.bend: sc += ['eval PBC[0] = %g;' % a.bend]
if a.editor: sc += ['eval ui_cwopen = 1; ui_cwjust = 1;']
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
    sc = sc[:-2] + (['host ui_opact 127', 'host ui_nvoices 3'] if a.state == 'demo' else []) + ['mouse %g %g 0' % ((t['x'] + t['r']) / 2, (t['y'] + t['b']) / 2), 'frame', 'draw ' + os.path.join(prep, 'dl.jsonl')]
if a.mouse:
    mx, my = (float(v) for v in a.mouse.split(',')); k = min(a.w / 780, a.h / 620)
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
