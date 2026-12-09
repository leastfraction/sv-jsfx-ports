#!/usr/bin/env python3
"""Generates SunVox/SunVox_FFT.jsfx from tools/fft_template.jsfx + tools/fft_ui.eel (if present).
Generated parts: the 20 hidden sliders (slider n = SunVox FFT controller n-1 for n = 1..17), the FFT twiddle factors of
lib_dsp do_fft<float>() for every stage (computed with this machine's glibc exactly as the two SunVox builds do: strict =
(float)sin((double)theta), official x86_64 (-ffast-math) = sinf(theta) for wpi; same recipe as build_spectravoice.py),
the @gfx UI metadata and slider dispatch functions, and the MIT footer.
usage: python3 tools/build_fft.py"""
import os, re, math, ctypes, struct
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
libm = ctypes.CDLL('libm.so.6'); libm.sinf.restype = ctypes.c_float; libm.sinf.argtypes = [ctypes.c_float]
def f32(x): return struct.unpack('<f', struct.pack('<f', x))[0]
def exact(x):
    if x == 0: return '0'
    m, e = math.frexp(abs(x)); M = int(m * 2 ** 24); E = e - 24
    assert M * 2.0 ** E == abs(x)
    return '%s%d*(2^(%d))' % ('-' if x < 0 else '', M, E)
tw = []
mmax = 1
while mmax <= 65536:
    theta = f32(-math.pi / mmax)
    wtemp = f32(math.sin(0.5 * theta))
    wpr = f32(-2.0 * wtemp * wtemp)
    tw.append((wpr, f32(math.sin(theta)), libm.sinf(theta)))
    mmax *= 2
tws = ['TW_WPR[%d]=%s;TW_WPI_S[%d]=%s;TW_WPI_F[%d]=%s;' % (k, exact(a), k, exact(b), k, exact(c)) for k, (a, b, c) in enumerate(tw)]

RATES = '8000 Hz,11025 Hz,16000 Hz,22050 Hz,32000 Hz,44100 Hz,48000 Hz,88200 Hz,96000 Hz,192000 Hz'
BUFS = '64,128,256,512,1024,2048,4096,8192'
PREC = 'bit-exact: source order (strict IEEE build),fast (double + native FFT),bit-exact: official SunVox x86_64 build (-ffast-math order)'
# slider: var, default, min, max, labels, name, shape, short UI label
S = [('sv_srate', 5, 0, 9, RATES, 'Sample rate', '', 'Sample rate'),
     ('sv_stereo', 1, 0, 1, 'mono,stereo', 'Channels', '', 'Channels'),
     ('sv_bufsz', 4, 0, 7, BUFS, 'Buffer size (samples)', '', 'Buffer (samples)'),
     ('sv_overlap', 1, 0, 2, 'off,2x,4x', 'Buf overlap', '', 'Overlap'),
     ('sv_fb', 0, 0, 32768, None, 'Feedback', '', 'Feedback'),
     ('sv_nr', 0, 0, 32768, None, 'Noise reduction', ':sqr!=3', 'Noise reduction'),
     ('sv_pg', 16384, 0, 32768, None, 'Phase gain (16384 = unchanged)', '', 'Phase gain'),
     ('sv_ap', 0, 0, 32768, None, 'All-pass filter', '', 'All-pass'),
     ('sv_rf', 0, 0, 32768, None, 'Random frequency spread', ':sqr!=3', 'Random freq spread'),
     ('sv_rp', 0, 0, 32768, None, 'Random phase', ':sqr!=3', 'Random phase'),
     ('sv_rpl', 0, 0, 32768, None, 'Random phase (lite)', ':sqr!=3', 'Random phase (lite)'),
     ('sv_shift', 4096, 0, 8192, None, 'Freq shift (-4096..4096)', '', 'Freq shift'),
     ('sv_d1', 0, 0, 32768, None, 'Deform1', '', 'Deform 1'),
     ('sv_d2', 0, 0, 32768, None, 'Deform2', '', 'Deform 2'),
     ('sv_hp', 0, 0, 32768, None, 'HP cutoff', ':sqr!=3', 'HP cutoff'),
     ('sv_lp', 32768, 0, 32768, None, 'LP cutoff', ':sqr!=3', 'LP cutoff'),
     ('sv_vol', 32768, 0, 32768, None, 'Volume', '', 'Volume'),
     ('sv_prec', 1, 0, 2, PREC, 'Precision', '', 'Precision'),
     ('sv_seed', 0, 0, 4294967295, None, 'Random seed (0 = from clock)', '', 'Random seed'),
     ('sv_pdc', 1, 0, 1, 'off,on', 'Report latency (PDC)', '', 'Report latency')]
sl = []
for n, (var, d, mn, mx, labs, name, shape, _) in enumerate(S, 1):
    lab = '{%s}' % labs if labs else ''
    sl.append('slider%d:%s=%d<%d,%d,1%s%s>-%s' % (n, var, d, mn, mx, lab, shape, name))
# Hann window corrections for the official build (libmvec vector sinf vs scalar sinf), see fft_make_window in the template
import subprocess, tempfile
csrc = r'''#include <stdio.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#include <xmmintrin.h>
__m128 _ZGVbN4v_sinf(__m128);
static uint32_t bits(float f) { uint32_t u; memcpy(&u, &f, 4); return u; }
int main(void) {
  for (int size = 64; size <= 8192; size *= 2) {
    int size2 = size - 1;
    for (int i = 0; i < size; i += 4) {
      float a[4], o[4];
      for (int k = 0; k < 4; k++) a[k] = (float)(M_PI * (i + k) / size2);
      _mm_storeu_ps(o, _ZGVbN4v_sinf(_mm_loadu_ps(a)));
      for (int k = 0; k < 4; k++) { float s = sinf(a[k]); printf("%d\n", (int)(bits(fabsf(o[k])) - bits(fabsf(s))) + ((bits(o[k]) >> 31) != (bits(s) >> 31) ? 1000 : 0)); }
    }
  }
  return 0;
}
'''
wc_lines = []
try:
    d = tempfile.mkdtemp(); open(d + '/w.c', 'w').write(csrc)
    subprocess.run(['gcc', '-O1', '-ffp-contract=off', d + '/w.c', '-lm', '-o', d + '/w'], check=True, capture_output=True)
    deltas = [int(x) for x in subprocess.run([d + '/w'], check=True, capture_output=True, text=True).stdout.split()]
    assert len(deltas) == 16320 and all(-2 <= x <= 1 for x in deltas), set(deltas)
    words = []
    for k in range(0, len(deltas), 24):
        w = 0
        for m, x in enumerate(deltas[k:k + 24]): w += (x + 2) * 4 ** m
        words.append(w)
    for k in range(0, len(words), 8): wc_lines.append(''.join('WCP[%d]=%d;' % (k + m, w) for m, w in enumerate(words[k:k + 8])))
    print('window corrections: %d of %d entries' % (sum(1 for x in deltas if x), len(deltas)))
except Exception as ex:
    print('WARNING: no window corrections (%s); precision 2 will differ from the official build by ~3e-7' % ex)
T = open(os.path.join(R, 'tools/fft_template.jsfx')).read()
T = T.replace('//@@WINCORR@@', '\n'.join(wc_lines))
T = T.replace('//@@SLIDERS@@', '\n'.join(sl))
T = T.replace('//@@TWIDDLE@@', '\n'.join(tws))
uip = os.path.join(R, 'tools/fft_ui.eel')
if os.path.exists(uip):
    exec(open(os.path.join(R, 'tools/fft_ui_gen.py')).read())
else:
    T = T.replace('//@@UIMETA@@', '').replace('//@@UIFUNCS@@', '').replace('//@@UICODE@@', '')
T += open(os.path.join(R, 'tools/mit_footer.txt')).read()
open(os.path.join(R, 'SunVox/SunVox_FFT.jsfx'), 'w').write(T)
print('wrote SunVox/SunVox_FFT.jsfx (%d lines)' % T.count('\n'))
