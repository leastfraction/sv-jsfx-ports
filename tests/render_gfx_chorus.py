#!/usr/bin/env python3
"""Offline render of the Chorus @gfx panel (NOT a REAPER screenshot): the real @init/@slider/@gfx code runs in
tests/eel/gfx_run (WDL EEL2), every gfx_* call is recorded, and this script replays the draw list with PIL
(Liberation Sans stands in for REAPER's system font, so text metrics / anti-aliasing differ a little).
usage: python3 tests/render_gfx_chorus.py OUT.png [--w 640 --h 400] [--state default|demo] [--hover N] [--pixel-scale 2]\n(--hover N: mouse over the N-th value cell, in drawing order)"""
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
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_Chorus.jsfx'), prep], stdout=subprocess.DEVNULL)
# demo states: "demo" = tenor, vowel between a and e... random frequency on; "default" = SunVox defaults
import math
# demo states (slider values); the live values UX[] that @block would write are computed here with the plugin's formulas
DEMOS = {'demo': {'sv_mode': 4, 'sv_depth': 60, 'sv_mix': 55, 'sv_sat': 30, 'sv_hiss': 10},
         'juno1': {'sv_mode': 1},
         'i2': {'sv_mode': 3, 'sv_depth': 55},
         'manual': {'sv_mode': 0, 'sv_voices': 1, 'sv_vibd': 40, 'sv_lfou': 4, 'sv_lfof': 8, 'sv_wave': 1, 'sv_delay': 300, 'sv_sweep': 250},
         'default': {}}
MODES = {1: (2, 1.66, 3.7, 0.51, 7.0, 0), 2: (2, 1.66, 3.7, 0.86, 7.0, 0), 3: (2, 1.66, 3.0, 0.51, 7.5, 0.06), 4: (3, 4.0, 2.0, 0.62, 6.2, 0.07)}
def live(st, ph=0.30, pv=0.15):
    v = {'sv_mode': 1, 'sv_depth': 50, 'sv_voices': 0, 'sv_delay': 166, 'sv_sweep': 370, 'sv_vibr': 70, 'sv_vibd': 0, 'sv_wave': 0, 'sv_lfof': 10, 'sv_lfou': 0}
    v.update(st); m = v['sv_mode']; wv = v['sv_wave']
    if m: nv, b, sw, fs, fv, av = MODES[m]
    else:
        nv, b, sw, fv, av = 2 + v['sv_voices'], v['sv_delay'] / 100, v['sv_sweep'] / 100, v['sv_vibr'] / 10, v['sv_vibd'] / 100 * 0.25
        u, f, tk = v['sv_lfou'], v['sv_lfof'], 60 / (24 * 125)
        fs = 0 if f <= 0 else [f * 200 / 4096, 1000 / max(f, 1), f, 1 / (f * tk)][u] if u < 4 else (u - 3) / (f * 6 * tk)
    s = 4 * (v['sv_depth'] / 100) ** 2; ks = [2, 3, math.pi][wv]
    ps = ks * sw * s / 1000 * fs; pv_ = 2 * math.pi * fv * av * s / 1000; p = (ps + pv_) / 0.012; g = (1 + p ** 4) ** -0.25
    sw_e = min(25, sw * s * g); av_e = av * s * g
    def slow(q):
        q -= math.floor(q); t = 1 - 4 * abs(q - 0.5)
        t = 1.5 * t - 0.5 * t ** 3 if wv == 1 else (-math.cos(2 * math.pi * q) if wv == 2 else t)
        return 0.5 + 0.5 * t
    o2, q2 = (1 / 3, 1 / 3) if nv == 3 else (0.5, 0.25)
    d = [b + sw_e * slow(ph + o) + av_e * (1 + math.sin(2 * math.pi * (pv + q))) for o, q in ((0, 0), (o2, q2), (2 / 3, 2 / 3))]
    if nv < 3: d[2] = 0
    vals = d + [ph, pv, 125, nv, b, sw_e, av_e, fs, fv, (ps + pv_) * g, 1 if nv == 3 else 0, o2, q2, 9000]
    return ' '.join('UX[%d] = %.6f;' % (i, x) for i, x in enumerate(vals))
HIST = None
def pre(mouse='-10 -10 0'):
    c = ['size %d %d' % (a.w, a.h), 'time 1']
    if a.state in DEMOS: c += ['host %s %s' % kv for kv in DEMOS[a.state].items()]
    return c + ['eval ' + live(DEMOS.get(a.state, {})), 'mouse %s' % mouse, 'frame']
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
