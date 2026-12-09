#!/usr/bin/env python3
"""Offline render of the FFT @gfx panel (NOT a REAPER screenshot): the real @init/@slider/@gfx code runs in
tests/eel/gfx_run (WDL EEL2), every gfx_* call is recorded, and this script replays the draw list with PIL
(Liberation Sans stands in for REAPER's system font, so text metrics / anti-aliasing differ a little).
usage: python3 tests/render_gfx_fft.py OUT.png [--w 780 --h 560] [--state default|demo] [--hover N] [--pixel-scale 2]\n(--hover N: mouse over the N-th value cell, in drawing order)"""
import os, sys, json, subprocess, tempfile, argparse
from PIL import Image, ImageDraw, ImageFont
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
FD = '/usr/share/fonts/truetype/liberation/'
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--w', type=int, default=640); ap.add_argument('--h', type=int, default=520)
ap.add_argument('--state', default='demo'); ap.add_argument('--hover', default=''); ap.add_argument('--pixel-scale', type=int, default=1)
ap.add_argument('--caption', default='1')
a = ap.parse_args()
prep = tempfile.mkdtemp(prefix='svr_')
subprocess.check_call([sys.executable, os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_FFT.jsfx'), prep], stdout=subprocess.DEVNULL)
# demo state: a bright pad (harmonic peaks on a falling spectrum) through HP 180 Hz / LP 9 kHz with feedback, phase gain and deform
import math
DEMO = {'sv_bufsz': 5, 'sv_overlap': 1, 'sv_fb': 9000, 'sv_pg': 21000, 'sv_ap': 6000, 'sv_shift': 4096 + 40, 'sv_d2': 9000,
        'sv_hp': 1100, 'sv_lp': 13500, 'sv_vol': 29000, 'sv_prec': 1}
def demo_spectrum(bufsize=2048, rate=44100, hp=1100, lp=13500):
    nrm = 20 * math.log10(bufsize / 2); ND = 200; fin = []; fout = []
    for b in range(ND):
        f = 20 * (rate / 2 / 20) ** ((b + 0.5) / ND)
        db = -22 - 9.5 * math.log2(max(f, 20) / 100) if f > 100 else -22 + 0.0
        h = f / 110.0; near = abs(h - round(h)) * 110 / max(f * 0.03, 1)
        if round(h) >= 1 and near < 1 and f < 6000: db += 17 * (1 - near) - 4
        db += 3 * math.sin(b * 1.7) + 2 * math.sin(b * 0.37)
        fin.append(db)
        o = db + (3 if f < 400 else 0)
        if f < hp / 32768 * rate / 2 or f > lp / 32768 * rate / 2: o = -120
        fout.append(o + 2 * math.sin(b * 0.9))
    return [10 ** ((d + nrm) / 10) for d in fin], [10 ** ((d + nrm) / 10) for d in fout]
sc = [ 'size %d %d' % (a.w, a.h), 'time 1' ]
if a.state == 'demo':
    sc += ['host %s %d' % kv for kv in DEMO.items()]
    ein, eout = demo_spectrum(2048, 44100, DEMO['sv_hp'], DEMO['sv_lp'])
    for nm, e in (('DSP_IN', ein), ('DSP_OUT', eout)):
        open(os.path.join(prep, nm + '.txt'), 'w').write('\n'.join('%.10g' % v for v in e) + '\n'); sc += ['memfile %s %s' % (nm, os.path.join(prep, nm + '.txt'))]
    sc += ['block']
sc += ['mouse -10 -10 0', 'frame']
if a.hover:
    sc += ['echo --hover']
sc += ['draw ' + os.path.join(prep, 'dl.jsonl')]
if a.hover:
    # hover frame: find the cell from the idle layout first
    idle = os.path.join(prep, 'idle.jsonl'); open(os.path.join(prep, 's1.txt'), 'w').write('\n'.join(sc[:-2] + ['draw ' + idle]) + '\n')
    subprocess.run([os.path.join(T, 'eel/gfx_run_fft'), prep, os.path.join(prep, 's1.txt')], capture_output=True)
    tx = [json.loads(l) for l in open(idle) if '"text"' in l]; cells = [t for t in tx if t['f'] == 1]
    t = cells[int(a.hover)]
    sc = sc[:-2] + [] + ['mouse %g %g 0' % ((t['x'] + t['r']) / 2, (t['y'] + t['b']) / 2), 'frame', 'draw ' + os.path.join(prep, 'dl.jsonl')]
open(os.path.join(prep, 's.txt'), 'w').write('\n'.join(sc) + '\n')
p = subprocess.run([os.path.join(T, 'eel/gfx_run_fft'), prep, os.path.join(prep, 's.txt')], capture_output=True, text=True)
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
