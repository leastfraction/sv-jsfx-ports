#!/usr/bin/env python3
"""Offline render of the Reverb+ @gfx panel (NOT a REAPER screenshot): the real @init/@slider/@gfx code runs in
tests/eel/gfx_run (WDL EEL2), every gfx_* call is recorded, and this script replays the draw list with PIL
(Liberation Sans stands in for REAPER's system font, so text metrics / anti-aliasing differ a little).
usage: python3 tests/render_gfx_reverbplus.py OUT.png [--w 640 --h 400] [--state default|demo] [--hover N] [--pixel-scale 2]\n(--hover N: mouse over the N-th value cell, in drawing order)"""
import os, sys, json, subprocess, tempfile, argparse
from PIL import Image, ImageDraw, ImageFont
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
FD = '/usr/share/fonts/truetype/liberation/'
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--w', type=int, default=640); ap.add_argument('--h', type=int, default=400)
ap.add_argument('--state', default='default'); ap.add_argument('--hover', default=''); ap.add_argument('--pixel-scale', type=int, default=1)
ap.add_argument('--caption', default='1')
a = ap.parse_args()
prep = tempfile.mkdtemp(prefix='svr_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_ReverbPlus.jsfx'), prep], stdout=subprocess.DEVNULL)
# demo states: "demo" = tenor, vowel between a and e... random frequency on; "default" = SunVox defaults
DEMOS = {'demo': {'sv_wet': 90, 'sv_pre': 40, 'sv_mdep': 35, 'sv_sha': 60, 'sv_shi': 2, 'sv_lod': 20, 'sv_hid': 30, 'sv_duck': 30, 'sv_fb': 230, 'sv_shfade': 2000},
         'hold': {'sv_hold': 1, 'sv_sha': 30, 'sv_wet': 120},
         'default': {}}
# fake level history (what the audio code would have written): two input bursts, the reverb tail with shimmer bloom, ducking while the input plays
HIST = ('i = 0; loop(200, UHIN[i] = (i < 14 || (i > 70 && i < 96)) ? 0.35 : 0; '
        'UHDK[i] = (i < 14 || (i > 70 && i < 96)) ? 0.62 : (i > 14 && i < 22 ? 0.9 : 1); '
        'UHWET[i] = i < 6 ? 0.02 * i : (i < 14 ? 0.5 * exp(-(i - 6) * 0.02) : (i < 70 ? 0.42 * exp(-(i - 14) * 0.05) + 0.04 * sin(i * 0.3) * (i / 70) : '
        '(i < 96 ? 0.35 + 0.01 * (i - 70) : 0.58 * exp(-(i - 96) * 0.028)))); i += 1; ); UHW[0] = 37;')
def pre(mouse='-10 -10 0'):
    c = ['size %d %d' % (a.w, a.h), 'time 1']
    if a.state in DEMOS: c += ['host %s %s' % kv for kv in DEMOS[a.state].items()]
    return c + ['eval ' + HIST, 'mouse %s' % mouse, 'frame']
dl = os.path.join(prep, 'dl.jsonl')
sc = pre()
if a.hover:
    idle = os.path.join(prep, 'idle.jsonl'); open(os.path.join(prep, 's1.txt'), 'w').write('\n'.join(pre() + ['draw ' + idle]) + '\n')
    subprocess.run([os.path.join(T, 'eel/gfx_run'), prep, os.path.join(prep, 's1.txt')], capture_output=True)
    tx = [json.loads(l) for l in open(idle) if '"text"' in l]; cells = [t for t in tx if t['f'] == 1]
    if a.hover == 'meter': mp = '%g %g' % (a.w * 0.35, a.h * 0.20)
    elif a.hover == 'decay': mp = '%g %g' % (a.w * 0.85, a.h * 0.20)
    else:
        t = cells[int(a.hover)]; mp = '%g %g' % ((t['x'] + t['r']) / 2, (t['y'] + t['b']) / 2)
    sc = pre(mp + ' 0')
sc += ['draw ' + dl]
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
