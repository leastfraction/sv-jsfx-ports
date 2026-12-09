#!/usr/bin/env python3
"""Generates SunVox/SunVox_SpectraVoice.jsfx (the template is below; generated parts: the 64 harmonic sliders and
their copy into arrays, the int16 FFT phase tables g_fft_rsin/g_fft_rcos from psynths_spectravoice.cpp, and the
FFT twiddle factors of lib_dsp do_fft<float>() for every stage, computed with this machine's glibc exactly as the
two SunVox builds do: strict = (float)sin((double)theta), official x86_64 (-ffast-math) = sinf(theta) for wpi).
usage: python3 tools/build_spectravoice.py"""
import os, re, math, ctypes, struct
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(R, 'sunvox_lib/sunvox_lib/lib_sunvox/psynth/psynths_spectravoice.cpp')
src = open(SRC).read()
def tab(name):
    m = re.search(r'g_fft_%s\[ 128 \] = \{(.*?)\};' % name, src, re.S)
    v = [int(x) for x in m.group(1).replace('\n', ' ').split(',') if x.strip()]
    assert len(v) == 128
    return v
RSIN, RCOS = tab('rsin'), tab('rcos')
libm = ctypes.CDLL('libm.so.6'); libm.sinf.restype = ctypes.c_float; libm.sinf.argtypes = [ctypes.c_float]
def f32(x): return struct.unpack('<f', struct.pack('<f', x))[0]
def exact(x):
    """float32 value as an exactly-parsed EEL2 expression (integer mantissa * 2^e)"""
    if x == 0: return '0'
    m, e = math.frexp(abs(x)); M = int(m * 2 ** 24); E = e - 24
    assert M * 2.0 ** E == abs(x)
    return '%s%d*(2^(%d))' % ('-' if x < 0 else '', M, E)
tw = []
mmax = 1
while mmax <= 65536:
    theta = f32(-math.pi / mmax)                     # T theta = isign * M_PI / mmax  (isign = -1, forward FFT)
    wtemp = f32(math.sin(0.5 * theta))               # sin( 0.5 * theta ) in double (both builds)
    wpr = f32(-2.0 * wtemp * wtemp)                  # exact product in double, one rounding
    wpi_s = f32(math.sin(theta))                     # strict: (float)sin( (double)theta )
    wpi_f = libm.sinf(theta)                         # official -ffast-math build: narrowed to sinf( theta )
    tw.append((wpr, wpi_s, wpi_f))
    mmax *= 2
TYPES = 'hsin,rect,org1,org2,org3,org4,sin,random,triangle1,triangle2,overtones1,overtones2,overtones3,overtones4,overtones1+,overtones2+,overtones3+,overtones4+,metal'
sl = []; cp = []
n = 9
for h in range(16):
    d = (1098, 255, 3, 0) if h == 0 else (0, 0, 0, 0)
    sl.append('slider%d:h%d_freq=%d<0,22050,1>-H%d freq (Hz)' % (n, h + 1, d[0], h + 1)); n += 1
    sl.append('slider%d:h%d_vol=%d<0,255,1>-H%d volume' % (n, h + 1, d[1], h + 1)); n += 1
    sl.append('slider%d:h%d_width=%d<0,255,1>-H%d width' % (n, h + 1, d[2], h + 1)); n += 1
    sl.append('slider%d:h%d_type=%d<0,18,1{%s}>-H%d type' % (n, h + 1, d[3], TYPES, h + 1)); n += 1
    cp.append('HF[%d] = max(0, min(22050, floor(h%d_freq + 0.5))); HV[%d] = max(0, min(255, floor(h%d_vol + 0.5))); '
              'HB[%d] = max(0, min(255, floor(h%d_width + 0.5))); HT[%d] = max(0, min(18, floor(h%d_type + 0.5)));' % (h, h + 1, h, h + 1, h, h + 1, h, h + 1))
sl.append('slider%d:sv_correct_fft=0<0,1,1{off (SunVox default),on}>-Correct FFT (hidden SunVox option, ctl 127)' % n); n += 1
sl.append('slider%d:sv_prec=2<0,2,1{bit-exact: source order (strict IEEE build),fast (double),bit-exact: official SunVox x86_64 build (-ffast-math order)}>-Precision' % n)
tabs = []
for i in range(128): tabs.append('RSIN[%d]=%d;RCOS[%d]=%d;' % (i, RSIN[i], i, RCOS[i]))
tws = []
for k, (a, b, c) in enumerate(tw): tws.append('TW_WPR[%d]=%s;TW_WPI_S[%d]=%s;TW_WPI_F[%d]=%s;' % (k, exact(a), k, exact(b), k, exact(c)))
T = open(os.path.join(R, 'tools/spectravoice_template.jsfx')).read()
T = T.replace('//@@SLIDERS@@', '\n'.join(sl))
T = T.replace('//@@COPY@@', '\n'.join(cp))
T = T.replace('//@@TABLES@@', '\n'.join(' '.join(tabs[i:i + 4]) for i in range(0, 128, 4)))
T = T.replace('//@@TWIDDLE@@', '\n'.join(tws))

# ---- @gfx UI metadata and the slider-number dispatch functions (generated from the final slider lines)
SHORT = {'bit-exact: source order (strict IEEE build)': 'bit-exact (strict)', 'fast (double)': 'fast (double)',
         'bit-exact: official SunVox x86_64 build (-ffast-math order)': 'bit-exact (official)', 'off (SunVox default)': 'off'}
HLAB = ['Volume', 'Panning', 'Attack (1/256 s)', 'Release (1/256 s)', 'Polyphony (ch)', 'Mode', 'Sustain', 'Spectrum resolution',
        'Correct FFT', 'Precision']
DESC = {1: 'Output volume (0-256, SunVox default 128)', 2: 'Panning (-128 left .. +128 right)',
        3: 'Attack time in 1/256 s (0-512)', 4: 'Release time in 1/256 s (0-512)', 5: 'Polyphony: simultaneous voices (1-32)',
        6: 'Interpolation mode (click = next, right-click = menu)', 7: 'Sustain: hold the level until note-off',
        8: 'Spectrum resolution = wavetable size: 4096 .. 131072 samples', 73: 'SunVox hidden option (ctl 127): corrected FFT',
        74: 'Precision: bit-exact strict / fast / bit-exact official x86_64'}
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),(\d+)(?:\{([^}]*)\})?>(.*)$', T, re.M)
assert len(SL) == 74, len(SL)
sets = {}; meta = []; wr = []; nt = []; chg = []
for num, var, dflt, mn, mx, st, labs, name in SL:
    num, dflt, mn, mx = int(num), int(dflt), int(mn), int(mx)
    ls = 0
    if labs:
        labs = tuple(SHORT.get(x, x) for x in labs.split(','))
        assert len(labs) == mx - mn + 1, (num, labs)
        ls = sets.setdefault(labs, len(sets) + 1)
    m = re.match(r'h(\d+)_(freq|vol|width|type)$', var)
    hn, fld = (int(m.group(1)), ['freq', 'vol', 'width', 'type'].index(m.group(2)) + 1) if m else (0, 0)
    step = 10 if fld == 1 else max(1, round((mx - mn) / 64))
    meta.append('UMIN[%d]=%d;UMAX[%d]=%d;UDEF[%d]=%d;UST[%d]=%d;UL[%d]=%d;UU[%d]=%d;UH[%d]=%d;UF[%d]=%d;' %
                (num, mn, num, mx, num, dflt, num, step, num, ls, num, 1 if fld == 1 else 0, num, hn, num, fld))
    wr.append('id === %d ? ( %s = v );' % (num, var))
    nt.append('id === %d ? ( e ? slider_automate(%s, 1) : slider_automate(%s) );' % (num, var, var))
    chg.append('id === %d ? sliderchange(%s);' % (num, var))
rd = ['UV[%d] = %s;' % (int(n_), v_) for n_, v_, *_ in SL]
lbl = []
for labs, k in sets.items():
    for i, l in enumerate(labs): lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
hl = ['k === %d ? strcpy(s, "%s");' % (i, l) for i, l in enumerate(HLAB)]
ds = []
for i, v in DESC.items(): ds.append('id === %d ? strcpy(s, "%s") :' % (i, v))
ds.append('UF[id] === 1 ? sprintf(s, "H%d frequency in Hz (0-22050)", UH[id]) :')
ds.append('UF[id] === 2 ? sprintf(s, "H%d volume (0-255; 0 = harmonic unused)", UH[id]) :')
ds.append('UF[id] === 3 ? sprintf(s, "H%d width (0-255; half-width = (w+1) x 5.38 Hz)", UH[id]) :')
ds.append('sprintf(s, "H%d spectral shape (click = next, right-click = menu)", UH[id]);')
funcs = ('function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) ( ' + '\n  '.join(wr) + ' );\n'
         'function ui_notify(id, e) ( ' + '\n  '.join(nt) + ' );   // slider_automate(var) = touch / change, (var, 1) = end touch\n'
         'function ui_chg(id) ( ' + '\n  '.join(chg) + ' );\n'
         'function ui_lbl(set, v, s) ( ' + '\n  '.join(lbl) + ' );\n'
         'function ui_hlabel(k, s) ( ' + ' '.join(hl) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n')
T = T.replace('//@@UIMETA@@', '\n'.join(meta))
T = T.replace('//@@UIFUNCS@@', funcs)
T = T.replace('//@@UICODE@@', open(os.path.join(R, 'tools/spectravoice_ui.eel')).read())
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
open(os.path.join(R, 'SunVox/SunVox_SpectraVoice.jsfx'), 'w').write(T)
print('wrote SunVox/SunVox_SpectraVoice.jsfx (%d lines)' % T.count('\n'))
