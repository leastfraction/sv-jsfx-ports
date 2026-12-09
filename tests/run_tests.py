#!/usr/bin/env python3
"""SunVox Generator / Filter / Distortion / Reverb / DrumSynth / SpectraVoice / FM / Pitch shifter / WaveShaper: C reference (unmodified SunVox module code) vs. JSFX port.
Builds both harnesses if needed, renders every test case through
  ref/svref_strict  (IEEE-strict build of the SunVox sources)
  ref/svref_fast    (-O3 -ffast-math, the flags of SunVox's own x86_64 release builds)
  ref/official/svofficial (the prebuilt sunvox.so via its C API)
  JSFX port in bit-exact mode (float32 emulation), fast mode (plain double) and, where the plugin has it,
  the "-ffast-math order" mode
and writes tests/results.md + tests/results.csv (or results_<modules>.md/.csv with --only A,B)."""
import os, sys, subprocess, csv, math
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
W = os.path.join(T, 'work'); os.makedirs(W, exist_ok=True)
SR = 44100; BLOCK = 256; FR = 44100
ALLMODS = ['Generator', 'Filter', 'Distortion', 'Reverb', 'DrumSynth', 'SpectraVoice', 'FM', 'PitchShifter', 'WaveShaper']
ONLY = ALLMODS
for a in sys.argv:
    if a.startswith('--only='): ONLY = a[7:].split(',')
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
if not os.path.exists(os.path.join(R, 'ref/svref_fast')): sh(os.path.join(R, 'ref/build.sh'))
if not os.path.exists(os.path.join(T, 'eel/jsfx_run')): sh(os.path.join(T, 'eel/build.sh'))
PREP = {}
for m in ONLY:
    d = os.path.join(W, 'prep_' + m); PREP[m] = d
    sh('python3', os.path.join(T, 'eel/jsfx_prep.py'), os.path.join(R, 'SunVox/SunVox_%s.jsfx' % m), d)

# ---------------- inputs (float32 stereo)
rng = np.random.default_rng(12345)
noise = (rng.uniform(-0.5, 0.5, (FR, 2))).astype(np.float32)
t = np.arange(FR)
saw = np.stack([((t * 110.0 / SR) % 1.0) - 0.5, ((t * 165.0 / SR + 0.25) % 1.0) - 0.5], 1).astype(np.float32)
fm_in = np.stack([np.sin(2 * np.pi * 3.0 * t / SR) * 0.8, np.zeros(FR)], 1).astype(np.float32)
INPUTS = {}
# Distortion / Reverb test signals
ph = 2 * np.pi * 20.0 * (np.exp(np.log(1000.0) * t / FR) - 1) * FR / np.log(1000.0)    # 20 Hz -> 20 kHz exponential sweep
sweep = np.stack([np.sin(ph), np.sin(ph * 1.01 + 0.3)], 1)
sweep09 = (sweep * 0.9).astype(np.float32)
sweep2 = (sweep * 2.0).astype(np.float32)          # hot: exercises clipping / folding / overflow
noise15 = (rng.uniform(-1.5, 1.5, (FR, 2))).astype(np.float32)
imp = np.zeros((FR, 2), np.float32); imp[100, 0] = 0.9; imp[100, 1] = 0.5; imp[22150, 0] = -0.7; imp[22150, 1] = 0.7
burst = np.zeros((FR, 2), np.float32); burst[:11025] = noise[:11025]       # 0.25 s noise burst, then silence (tail)
tiny = (noise * 1e-36).astype(np.float32)          # float32-subnormal-range products (FTZ/DAZ paths)
for name, arr in (('noise', noise), ('saw', saw), ('fm', fm_in), ('sweep09', sweep09), ('sweep2', sweep2), ('noise15', noise15),
                  ('imp', imp), ('burst', burst), ('tiny', tiny)):
    p = os.path.join(W, 'in_%s.f32' % name); arr.tofile(p); INPUTS[name] = p

GEN_CTL = ['sv_vol', 'sv_type', 'sv_pan_ui', 'sv_attack', 'sv_release', 'sv_poly', 'sv_mode', 'sv_sustain', 'sv_fm', 'sv_duty']
FLT_CTL = ['sv_vol', 'sv_freq', 'sv_res', 'sv_type', 'sv_resp', 'sv_mode', 'sv_imp', 'sv_mix', 'sv_lfo_freq', 'sv_lfo_amp',
           'sv_lfo_phase', 'sv_exp', 'sv_rolloff', 'sv_lfo_unit', 'sv_lfo_wave']
FLT_MAX = [256, 14000, 1530, 3, 256, 3, 14000, 256, 1024, 256, 256, 1, 3, 6, 4]
DIS_CTL = ['sv_vol', 'sv_type', 'sv_power', 'sv_bits', 'sv_freq', 'sv_noise']
REV_CTL = ['sv_dry', 'sv_wet', 'sv_fb', 'sv_damp', 'sv_width', 'sv_freeze', 'sv_mode', 'sv_allpass', 'sv_room', 'sv_seed']
DRM_CTL = ['sv_vol', 'sv_pan_ui', 'sv_poly', 'sv_bd_vol', 'sv_bd_power', 'sv_bd_tone', 'sv_bd_len', 'sv_hh_vol', 'sv_hh_len',
           'sv_sd_vol', 'sv_sd_tone', 'sv_sd_len', 'sv_bd_pan_ui', 'sv_hh_pan_ui', 'sv_sd_pan_ui']
SPV_CTL = ['sv_vol', 'sv_pan_ui', 'sv_attack', 'sv_release', 'sv_poly', 'sv_mode', 'sv_sustain', 'sv_res']
FM_CTL = ['sv_cvol', 'sv_mvol', 'sv_pan_ui', 'sv_cmul', 'sv_mmul', 'sv_selfmod', 'sv_ca', 'sv_cd', 'sv_cs', 'sv_cr',
          'sv_ma', 'sv_md', 'sv_ms', 'sv_mr', 'sv_mscale', 'sv_poly', 'sv_mode']
PS_CTL = ['sv_vol', 'sv_pitch_ui', 'sv_scale', 'sv_fb', 'sv_grain', 'sv_mode', 'sv_ret']
WS_CTL = ['sv_invol', 'sv_mix', 'sv_outvol', 'sv_sym', 'sv_mode', 'sv_dc']
MOD = {  # names: JSFX slider per SunVox ctl index; ui_off: ctl index -> JSFX value offset; ffm: plugin has sv_prec 2
    'Generator': dict(svname='generator', names=GEN_CTL, ui_off={2: -128}, ffm=False),
    'Filter': dict(svname='filter', names=FLT_CTL, ui_off={}, ffm=True),
    'Distortion': dict(svname='distortion', names=DIS_CTL, ui_off={}, ffm=True),
    'Reverb': dict(svname='reverb', names=REV_CTL, ui_off={}, ffm=True),
    'DrumSynth': dict(svname='drumsynth', names=DRM_CTL, ui_off={1: -128, 12: -128, 13: -128, 14: -128}, ffm=True),
    # SpectraVoice rebuilds its wavetable in a worker thread: the official run gets a silent pre-roll and waits
    # 300 ms after every callback that sent controller events (ref/official 'preroll' / 'settle')
    'SpectraVoice': dict(svname='spectravoice', names=SPV_CTL, ui_off={1: -128}, ffm=True, offextra=['preroll 1024', 'settle 300']),
    'FM': dict(svname='fm', names=FM_CTL, ui_off={2: -128}, ffm=True),
    'PitchShifter': dict(svname='pitch_shifter', names=PS_CTL, ui_off={1: -600}, ffm=True),
    'WaveShaper': dict(svname='waveshaper', names=WS_CTL, ui_off={}, ffm=True),
}

def gen_case(name, ctl, notes, changes=(), inp=None, sr=SR, relnote=0, finetune=0):
    """ctl: dict ctl_index->value (initial). notes: list of (t, 'on'|'off', note, midivel). changes: (t, ctl_index, value)"""
    return dict(module='Generator', name=name, ctl=ctl, notes=notes, changes=list(changes), inp=inp, sr=sr, relnote=relnote, finetune=finetune)
def flt_case(name, ctl, inp, changes=(), notes=(), sr=SR):
    return dict(module='Filter', name=name, ctl=ctl, notes=list(notes), changes=list(changes), inp=inp, sr=sr, relnote=0, finetune=0)

def mod_case(module, name, ctl, inp=None, changes=(), notes=(), sr=SR, note='', **extra):
    d = dict(module=module, name=name, ctl=ctl, notes=list(notes), changes=list(changes), inp=inp, sr=sr, relnote=0, finetune=0, note=note)
    d.update(extra)
    return d

def gen_wave_files(name, wv):
    """32 int8 values (-128..127) -> (curve file for SunVox: 256 float32, value/127 + 0.4 step so that the C float -> int8 truncation gives
    exactly the value; @serialize file for the JSFX: [version 1, file slider value 0, 32 values])"""
    assert len(wv) == 32
    cf = os.path.join(W, name + '_curve.f32'); sf = os.path.join(W, name + '_ser.f32')
    f = np.zeros(256, np.float32)
    for i, n in enumerate(wv): f[i] = np.float32((n + (0.4 if n >= 0 else -0.4)) / 127.0)
    f.tofile(cf)
    np.array([1, 0] + list(wv), np.float32).tofile(sf)
    return cf, sf

def write_specs(c):
    base = os.path.join(W, c['name'])
    M = MOD[c['module']]
    sv = ['module ' + M['svname'], 'srate %d' % c['sr'], 'frames %d' % FR,
          'block %d' % BLOCK, 'output %s_REF.f32' % base, 'speed 125 6']
    js = ['srate %d' % c['sr'], 'frames %d' % FR, 'block %d' % BLOCK, 'tempo 125', 'output %s_JS.f32' % base]
    if c['inp']: sv.append('input ' + INPUTS[c['inp']]); js.append('input ' + INPUTS[c['inp']])
    if c.get('curve'):
        sv.append('curve -1 ' + c['curve']); js.append('curve -1 ' + c['curve'])
    for (tt, path) in c.get('cchanges', ()):
        assert tt % BLOCK == 0
        sv.append('curve %d %s' % (tt, path)); js.append('curve %d %s' % (tt, path))
    if c.get('drawn') is not None:          # Generator drawn waveform: SunVox gets it as a curve, the JSFX through @serialize
        sv.append('curve -1 ' + gen_wave_files(c['name'] + '_d0', c['drawn'])[0]); js.append('serialize 0 read ' + gen_wave_files(c['name'] + '_d0', c['drawn'])[1])
    for k, (tt, wv) in enumerate(c.get('dchanges', ())):
        assert tt % BLOCK == 0
        f = gen_wave_files(c['name'] + '_d%d' % (k + 1), wv)
        sv.append('curve %d %s' % (tt, f[0])); js.append('serialize %d read %s' % (tt, f[1]))
    names = M['names']
    def js_val(i, v): return v + M['ui_off'].get(i, 0)
    for i, v in sorted(c['ctl'].items()):
        sv.append('ctl -1 %d %d' % (i, v)); js.append('slider -1 %s %d' % (names[i], js_val(i, v)))
    HN = ('freq', 'vol', 'width', 'type')
    def harm_lines(tt, h, vals):
        # SunVox: ctl 8 selects the harmonic, 9..12 write its freq / volume / width / type; JSFX: one slider each
        sv.append('ctl %d 8 %d' % (tt, h))
        for k, v in enumerate(vals):
            sv.append('ctl %d %d %d' % (tt, 9 + k, v)); js.append('slider %d h%d_%s %d' % (tt, h + 1, HN[k], v))
    for hh in c.get('harm', ()): harm_lines(-1, hh[0], hh[1:])
    if c.get('correct'):
        sv.append('ctl -1 126 1 1'); js.append('slider -1 sv_correct_fft 1')
    for hh in c.get('hchanges', ()): harm_lines(hh[0], hh[1], hh[2:])
    for (tt, i, v) in c['changes']:
        assert tt % BLOCK == 0
        raw = ''
        if c['module'] == 'Filter' and i in (6, 10): raw = ' %d' % ((v * 32768) // FLT_MAX[i])  # handler sees ctl_val
        sv.append('ctl %d %d %d%s' % (tt, i, v, raw)); js.append('slider %d %s %d' % (tt, names[i], js_val(i, v)))
    js.append('slider -1 sv_prec 0')   # bit-exact, source order (Filter's plugin default is 2)
    if c['relnote'] or c['finetune']:
        js.append('slider -1 sv_relnote %d' % c['relnote']); js.append('slider -1 sv_finetune %d' % c['finetune'])
    for (tt, kind, note, vel) in c['notes']:
        if kind == 'on':
            # GET_PITCH: 30720 - (nn-1)*256 - finetune - relative_note*256, nn = MIDI note + 1
            sv.append('on %d %d %d %d' % (tt, note, 30720 - note * 256 - c['finetune'] - c['relnote'] * 256, (vel * 128 // 127) * 2))
            js.append('midi %d 144 %d %d' % (tt, note, vel))
        else:
            sv.append('off %d %d' % (tt, note)); js.append('midi %d 128 %d 0' % (tt, note))
    open(base + '.sv', 'w').write('\n'.join(sv) + '\n')
    open(base + '.js', 'w').write('\n'.join(js) + '\n')
    open(base + '_fast.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JSF.f32') + '\nslider -1 sv_prec 1\n')
    if M['ffm']:
        open(base + '_ffm.js', 'w').write('\n'.join(js).replace('_JS.f32', '_JSM.f32') + '\nslider -1 sv_prec 2\n')
    return base

# ---------------- test cases
WAVES = ['triangle', 'saw', 'square', 'noise', 'drawn', 'sin', 'hsin', 'asin', 'psin']
melody = [(0, 'on', 57, 127), (5000, 'on', 64, 100), (9000, 'on', 69, 64), (14000, 'off', 57, 0),
          (17777, 'on', 76, 90), (22050, 'off', 64, 0), (26000, 'off', 69, 0), (30001, 'on', 45, 127),
          (35000, 'off', 76, 0), (40000, 'off', 45, 0)]
cases = []
for w in range(9):
    cases.append(gen_case('gen_%d_%s_default' % (w, WAVES[w]), {1: w}, melody))
for w in (0, 1, 2, 3, 5, 8):
    cases.append(gen_case('gen_%d_%s_stereo_pan_env' % (w, WAVES[w]),
                          {1: w, 6: 0, 2: 60, 3: 20, 4: 40, 0: 200}, melody, changes=[(20480, 2, 220)]))
cases.append(gen_case('gen_saw_sustain_off_env', {1: 1, 7: 0, 3: 10, 4: 30}, melody))
cases.append(gen_case('gen_tri_sustain_off_noenv', {1: 0, 7: 0}, melody))
steal = [(i * 1500, 'on', 40 + (i * 7) % 36, 30 + (i * 13) % 97) for i in range(20)] + [(i * 1500 + 9000, 'off', 40 + (i * 7) % 36, 0) for i in range(0, 20, 3)]
cases.append(gen_case('gen_sq_poly4_stealing_release', {1: 2, 5: 4, 4: 60}, steal))
cases.append(gen_case('gen_sin_poly16_dense', {1: 5, 5: 16, 3: 5, 4: 80}, steal))
for d in (100, 900):
    cases.append(gen_case('gen_square_duty%d' % d, {1: 2, 9: d}, melody))
    cases.append(gen_case('gen_psin_duty%d' % d, {1: 8, 9: d}, melody))
cases.append(gen_case('gen_saw_extreme_pitches', {1: 1}, [(0, 'on', 0, 127), (8000, 'on', 120, 127), (16000, 'on', 127, 127),
                                                          (24000, 'off', 0, 0), (30000, 'off', 120, 0), (36000, 'off', 127, 0)]))
cases[-1]['api_skip'] = True   # MIDI 127 -> SunVox note 128, which the API reserves for note-off
cases.append(gen_case('gen_tri_fm128', {1: 0, 8: 128, 6: 0}, melody, inp='fm'))
cases.append(gen_case('gen_sin_fm256_env', {1: 5, 8: 256, 3: 8, 4: 8}, melody, inp='fm'))
cases.append(gen_case('gen_noise_stereo', {1: 3, 6: 0}, melody))
cases.append(gen_case('gen_saw_relnote-12_finetune37', {1: 1}, melody, relnote=-12, finetune=37))
cases.append(gen_case('gen_tri_48k_env', {1: 0, 3: 30, 4: 100, 6: 0, 2: 90}, melody, sr=48000))
cases.append(gen_case('gen_square_96k_poly3', {1: 2, 5: 3, 4: 20}, steal, sr=96000))
cases.append(gen_case('gen_saw_volume_change', {1: 1}, melody, changes=[(10240, 0, 40), (20480, 0, 256), (30720, 9, 3)]))

# ---- Generator: DRAWN waveform (psynths_generator.cpp g_gen_drawn_waveform / drawn_wave[32], written like SunVox's curve API / saved chunk)
dr = np.random.default_rng(777)
DW_RAND = [int(v) for v in dr.integers(-128, 128, 32)]
DW_SIN = [int(round(127 * math.sin(2 * math.pi * (i + 0.5) / 32))) for i in range(32)]
DW_SAW = [int(round(127 - 254 * (i + 0.5) / 32)) for i in range(32)]
DW_EXT = [127 if i % 2 else -128 for i in range(32)]
DW_ZERO = [0] * 32
DW_DC = [127] * 32
DW_ALT = [int(v) for v in dr.integers(-127, 128, 32)]
def drc(name, wv, ctl, notes=melody, **k):
    dch = k.pop('dchanges', None)
    d = gen_case(name, {**ctl, 1: 4}, notes, **k); d['drawn'] = wv
    if dch: d['dchanges'] = dch
    return d
cases.append(drc('gen_drawn_rand', DW_RAND, {}))
cases.append(drc('gen_drawn_sin32', DW_SIN, {}))
cases.append(drc('gen_drawn_saw32', DW_SAW, {}))
cases.append(drc('gen_drawn_extremes_-128_127', DW_EXT, {}))
cases.append(drc('gen_drawn_all_zero', DW_ZERO, {}))
cases.append(drc('gen_drawn_dc127', DW_DC, {}))
cases.append(drc('gen_drawn_rand_stereo_pan_env', DW_ALT, {6: 0, 2: 60, 3: 20, 4: 40, 0: 200}, changes=[(20480, 2, 220)]))
cases.append(drc('gen_drawn_poly4_stealing_release', DW_RAND, {5: 4, 4: 60}, steal))
cases.append(drc('gen_drawn_poly16_dense', DW_SIN, {5: 16, 3: 5, 4: 80}, steal))
cases.append(drc('gen_drawn_fm256_env', DW_ALT, {8: 256, 3: 8, 4: 8}, inp='fm'))
cases.append(drc('gen_drawn_sustain_off_env', DW_RAND, {7: 0, 3: 10, 4: 30}))
cases.append(drc('gen_drawn_noenv_sustain_off', DW_SAW, {7: 0}))
cases.append(drc('gen_drawn_relnote-12_finetune37', DW_RAND, {}, relnote=-12, finetune=37))
cases.append(drc('gen_drawn_48k_env', DW_RAND, {3: 30, 4: 100, 6: 0, 2: 90}, sr=48000))
cases.append(drc('gen_drawn_96k_poly3', DW_ALT, {5: 3, 4: 20}, steal, sr=96000))
cases.append(drc('gen_drawn_volume_change', DW_SIN, {}, changes=[(10240, 0, 40), (20480, 0, 256)]))
cases.append(drc('gen_drawn_wave_changed_midnote', DW_RAND, {3: 6, 4: 60}, dchanges=[(15360, DW_SIN), (25600, DW_EXT)]))
cases.append(drc('gen_drawn_wave_changed_midnote_poly', DW_SAW, {5: 4, 4: 100, 6: 0}, steal, dchanges=[(20480, DW_ALT)]))
cases.append(drc('gen_drawn_type_switch', DW_RAND, {}, changes=[(10240, 1, 1), (20480, 1, 4), (30720, 1, 0)]))
cases.append(gen_case('gen_tri_with_custom_drawn_loaded', {1: 0}, melody)); cases[-1]['drawn'] = DW_RAND   # a loaded wave must not touch other waveforms
cases.append(gen_case('gen_noise_with_custom_drawn_loaded', {1: 3, 6: 0}, melody)); cases[-1]['drawn'] = DW_RAND

cuts = (300, 2000, 9000)
ress = (0, 900, 1500)
for typ, tn in enumerate(['LP', 'HP', 'BP', 'Notch']):
    for mode, mn in ((0, 'HQ'), (2, 'LQ')):
        for cu in cuts:
            for rs in ress:
                for inp in ('noise', 'saw'):
                    if inp == 'saw' and rs == 900: continue
                    cases.append(flt_case('flt_%s_%s_f%d_r%d_%s' % (tn, mn, cu, rs, inp), {3: typ, 5: mode, 1: cu, 2: rs}, inp))
for ro in (1, 2, 3):
    cases.append(flt_case('flt_LP_HQ_rolloff%d_noise' % ro, {12: ro, 1: 1500, 2: 1200}, 'noise'))
    cases.append(flt_case('flt_HP_LQ_rolloff%d_saw' % ro, {12: ro, 3: 1, 5: 2, 1: 800, 2: 600}, 'saw'))
cases.append(flt_case('flt_mono_HQmono_BP', {5: 1, 3: 2, 1: 1000, 2: 1400}, 'saw'))
cases.append(flt_case('flt_mono_LQmono_Notch', {5: 3, 3: 3, 1: 3000, 2: 700}, 'noise'))
cases.append(flt_case('flt_exp_freq', {11: 1, 1: 7000, 2: 1000}, 'noise'))
cases.append(flt_case('flt_mix128_vol200', {7: 128, 0: 200, 1: 1000, 2: 1300}, 'saw'))
cases.append(flt_case('flt_mix0_vol100', {7: 0, 0: 100, 1: 1000}, 'saw'))
cases.append(flt_case('flt_response_glide', {1: 200, 2: 1400, 4: 3}, 'saw',
                      changes=[(8192, 1, 12000), (20480, 2, 200), (25600, 0, 60), (33280, 1, 500)]))
cases.append(flt_case('flt_response0_nomove', {1: 2000, 4: 0}, 'noise', changes=[(10240, 1, 200)]))
cases.append(flt_case('flt_impulse', {1: 300, 2: 1450, 4: 20}, 'saw', changes=[(10240, 6, 7000), (30720, 6, 3500)]))
cases.append(flt_case('flt_cutoff0_LP_decay', {1: 3000}, 'saw', changes=[(4096, 1, 0)]))
cases.append(flt_case('flt_cutoff0_BP_decay', {1: 3000, 3: 2, 2: 1000}, 'noise', changes=[(4096, 1, 0)]))
for wv, wn in enumerate(['sin', 'saw', 'saw2', 'square', 'random']):
    cases.append(flt_case('flt_lfo_%s_hz002' % wn, {1: 3000, 2: 1300, 9: 200, 8: 300, 14: wv, 4: 50}, 'saw'))
for un, unn in enumerate(['hz002', 'ms', 'hz', 'tick', 'line', 'line2', 'line3']):
    cases.append(flt_case('flt_lfo_unit_%s' % unn, {1: 5000, 2: 1000, 9: 256, 8: 3, 13: un, 4: 100, 10: 64}, 'noise',
                          notes=[(22222, 'on', 60, 100)]))
cases.append(flt_case('flt_LP_HQ_48k_lfo_line', {1: 2500, 2: 1200, 9: 200, 8: 2, 13: 4}, 'saw', sr=48000))
cases.append(flt_case('flt_BP_LQ_96k_rolloff2', {3: 2, 5: 2, 1: 4000, 2: 1000, 12: 2}, 'noise', sr=96000))
cases.append(flt_case('flt_lfo_setphase_change', {1: 4000, 9: 180, 8: 20, 4: 256}, 'saw', changes=[(15360, 10, 200)]))

# ---------------- Distortion
def api_rep(v, mn, mx):
    # nearest value the SunVox API can set: real = min + ((max - min) * s >> 15), s = 0..32768
    vals = {mn + ((mx - mn) * k >> 15) for k in range(32769)}
    return min(vals, key=lambda x: (abs(x - v), x))
def dfq(v): return api_rep(v, 0, 44100)
NZN = 'official binary seeds the noise from the wall clock: not reproducible'
SINN = 'sinf(): glibc scalar vs libmvec vector sinf'
RCPN = 'official/-ffast-math: rcpps/rsqrtps approximations (CPU-specific)'
DTYPES = ['clip', 'foldback', 'foldback2', 'foldback3', 'overflow', 'overflow2', 'satfold', 'satfold_sin', 'sat3', 'sat4', 'sat5']
TYN = {7: SINN, 9: RCPN, 10: RCPN}
for ty in range(11):
    for pw in (64, 200, 256):
        cases.append(mod_case('Distortion', 'dis_%s_p%d_sweep2' % (DTYPES[ty], pw), {1: ty, 2: pw}, 'sweep2', note=TYN.get(ty, '')))
    cases.append(mod_case('Distortion', 'dis_%s_p128_noise15' % DTYPES[ty], {1: ty, 2: 128}, 'noise15', note=TYN.get(ty, '')))
for b in (1, 4, 8, 12):
    cases.append(mod_case('Distortion', 'dis_bits%d_sweep09' % b, {3: b}, 'sweep09'))
for fq in map(dfq, (100, 3000, 11025, 22050, 44099)):
    cases.append(mod_case('Distortion', 'dis_freq%d_sweep09' % fq, {4: fq}, 'sweep09'))
cases.append(mod_case('Distortion', 'dis_freq0_saw', {4: 0}, 'saw'))
cases.append(mod_case('Distortion', 'dis_bits6_freq8000_fold_p180', {3: 6, 4: dfq(8000), 1: 1, 2: 180}, 'sweep2'))
for nz in (32, 256):
    cases.append(mod_case('Distortion', 'dis_noise%d_saw' % nz, {5: nz}, 'saw', note=NZN))
cases.append(mod_case('Distortion', 'dis_noise100_clip_p100_vol200', {5: 100, 1: 0, 2: 100, 0: 200}, 'sweep2', note=NZN))
for v in (0, 64, 256):
    cases.append(mod_case('Distortion', 'dis_vol%d_sat3_p150' % v, {0: v, 1: 8, 2: 150}, 'sweep2'))
cases.append(mod_case('Distortion', 'dis_tiny_sat5_p256', {1: 10, 2: 256}, 'tiny', note=RCPN))
cases.append(mod_case('Distortion', 'dis_changes', {1: 1, 2: 100}, 'sweep2',
                      changes=[(8192, 1, 4), (16384, 2, 250), (20480, 4, dfq(5000)), (28672, 3, 5), (33024, 5, 80), (36864, 0, 50)], note=NZN))
cases.append(mod_case('Distortion', 'dis_48k_overflow2_freq6000', {1: 5, 2: 220, 4: dfq(6000)}, 'sweep2', sr=48000))
cases.append(mod_case('Distortion', 'dis_96k_sat4_noise_bits10', {1: 9, 2: 256, 5: 60, 3: 10}, 'sweep2', sr=96000, note=NZN))

# ---------------- Reverb   ctl: 0 dry 1 wet 2 fb 3 damp 4 width 5 freeze 6 mode 7 allpass 8 room 9 seed
RMODES = ['HQ', 'HQmono', 'LQ', 'LQmono']
for inp in ('imp', 'burst', 'sweep09', 'noise'):
    cases.append(mod_case('Reverb', 'rev_default_%s' % inp, {}, inp))
for md in range(4):
    for ap in range(3):
        cases.append(mod_case('Reverb', 'rev_%s_ap%d_burst' % (RMODES[md], ap), {6: md, 7: ap, 1: 120}, 'burst'))
for rm in (0, 1, 64, 128):
    cases.append(mod_case('Reverb', 'rev_room%d_imp' % rm, {8: rm, 1: 200}, 'imp'))
for sd in (1, 12345, 32768):
    cases.append(mod_case('Reverb', 'rev_seed%d_imp' % sd, {9: sd, 1: 200, 8: 40}, 'imp'))
cases.append(mod_case('Reverb', 'rev_freeze_burst', {5: 1, 1: 100}, 'burst'))
cases.append(mod_case('Reverb', 'rev_freeze_toggle', {1: 100}, 'burst', changes=[(8192, 5, 1), (30720, 5, 0)]))
for nm, ct in (('damp0', {3: 0}), ('damp256', {3: 256}), ('fb0', {2: 0}), ('fb128_damp200', {2: 128, 3: 200}),
               ('width0', {4: 0}), ('width100', {4: 100}), ('dry0_wet256', {0: 0, 1: 256}), ('dry100', {0: 100, 1: 80})):
    cases.append(mod_case('Reverb', 'rev_%s_burst' % nm, ct, 'burst'))
cases.append(mod_case('Reverb', 'rev_tiny_input', {1: 256}, 'tiny'))
cases.append(mod_case('Reverb', 'rev_48k_room40_seed7', {8: 40, 9: 7, 1: 150}, 'burst', sr=48000))
cases.append(mod_case('Reverb', 'rev_96k_LQ_improved', {6: 2, 7: 2, 1: 150, 8: 30}, 'burst', sr=96000))
cases.append(mod_case('Reverb', 'rev_96k_room128_seed32768', {8: 128, 9: 32768, 1: 150}, 'imp', sr=96000))
cases.append(mod_case('Reverb', 'rev_changes', {1: 120}, 'noise',
                      changes=[(4096, 8, 64), (12288, 9, 99), (16384, 7, 2), (20480, 6, 2), (24576, 3, 30), (28672, 4, 60),
                               (32768, 8, 8), (36864, 2, 200)]))

# ---------------- DrumSynth  ctl: 0 vol 1 pan 2 poly 3 bd_vol 4 bd_power 5 bd_tone 6 bd_len 7 hh_vol 8 hh_len
#                                  9 sd_vol 10 sd_tone 11 sd_len 12 bd_pan 13 hh_pan 14 sd_pan
SR22N = 'official sunvox.so renders rates < 44100 exactly as at 44100 (library-level, not the module): not comparable'
NN = ['C', 'Cs', 'D', 'Ds', 'E', 'F', 'Fs', 'G', 'Gs', 'A', 'As', 'B']
def dseq(nn, step=4410, vel=127):
    return [(k * step, 'on', 12 * k + nn, vel) for k in range(10)]
for nn in range(12):
    cases.append(mod_case('DrumSynth', 'drm_%s_oct0-9' % NN[nn], {2: 8}, None, notes=dseq(nn)))
groove = []
for k in range(16):
    t = k * 2756
    groove.append((t, 'on', 36 if k % 4 == 0 else (43 if k % 4 == 2 else 40), 127 - 5 * k))
    if k % 2: groove.append((t + 1378, 'on', 30 + k, 60 + 4 * k))
cases.append(mod_case('DrumSynth', 'drm_groove_poly4', {}, None, notes=groove))
cases.append(mod_case('DrumSynth', 'drm_groove_poly1_steal', {2: 1}, None, notes=groove))
cases.append(mod_case('DrumSynth', 'drm_groove_poly8_vel', {2: 8}, None, notes=groove))
cases.append(mod_case('DrumSynth', 'drm_same_note_retrigger', {2: 3}, None, notes=[(k * 3000, 'on', 47, 100) for k in range(14)]))
cases.append(mod_case('DrumSynth', 'drm_tone_len_power', {4: 100, 5: 200, 6: 30, 8: 200, 10: 30, 11: 220, 3: 300, 7: 100, 9: 512}, None, notes=groove))
cases.append(mod_case('DrumSynth', 'drm_pans_vol', {0: 400, 1: 60, 12: 0, 13: 256, 14: 200}, None, notes=groove))
cases.append(mod_case('DrumSynth', 'drm_ctl_changes_smoothing', {2: 8}, None, notes=groove,
                      changes=[(4096, 0, 100), (8192, 1, 0), (12288, 12, 250), (16384, 0, 512), (20480, 13, 10), (24576, 1, 256),
                               (28672, 14, 30), (32768, 0, 0), (36864, 0, 300)]))
cases.append(mod_case('DrumSynth', 'drm_vol0_silence', {0: 0}, None, notes=groove[:6]))
cases.append(mod_case('DrumSynth', 'drm_48k_groove', {2: 6}, None, notes=groove, sr=48000))
cases.append(mod_case('DrumSynth', 'drm_96k_groove', {2: 8}, None, notes=groove, sr=96000))
cases.append(mod_case('DrumSynth', 'drm_22050_snares', {2: 8}, None, notes=dseq(9, 4000), sr=22050, note=SR22N))
cases.append(mod_case('DrumSynth', 'drm_48k_changes', {2: 8}, None, notes=groove, sr=48000,
                      changes=[(4096, 0, 100), (12288, 1, 30), (20480, 0, 450)]))

# ---------------- SpectraVoice  ctl: 0 vol 1 pan 2 attack 3 release 4 poly 5 mode 6 sustain 7 resolution
#                  harm: (harmonic 0..15, freq Hz, volume, width, type) written through ctl 8 + 9..12
ASYN = 'official sunvox.so rebuilds the table in a worker thread: the switch time inside the render call is not deterministic'
SVT = ['hsin', 'rect', 'org1', 'org2', 'org3', 'org4', 'sin', 'random', 'tri1', 'tri2', 'ot1', 'ot2', 'ot3', 'ot4',
       'ot1p', 'ot2p', 'ot3p', 'ot4p', 'metal']
H3 = [(0, 440, 255, 6, 0), (1, 880, 160, 20, 2), (2, 1765, 120, 3, 10)]
def spv(name, ctl, notes=melody, harm=(), **k):
    c = mod_case('SpectraVoice', name, ctl, None, notes=notes, **{x: y for x, y in k.items() if x in ('changes', 'sr', 'note')})
    c['harm'] = list(harm); c['correct'] = k.get('correct', False); c['hchanges'] = k.get('hchanges', [])
    return c
cases.append(spv('spv_default_melody', {}))
for md, mn in enumerate(['HQ', 'HQmono', 'LQ', 'LQmono', 'HQspline']):
    cases.append(spv('spv_mode_%s_h3' % mn, {5: md}, harm=H3))
for ty in range(19):
    cases.append(spv('spv_type%d_%s' % (ty, SVT[ty]), {}, harm=[(0, 330 + 37 * ty, 255, 4 + 9 * ty, ty), (1, 1500 + 211 * ty, 140, 30, (ty + 7) % 19)]))
for rs in range(6):
    cases.append(spv('spv_res%d_%d_h3' % (rs, 4096 << rs), {7: rs}, harm=H3 + [(3, 6000, 90, 60, 18)]))
cases.append(spv('spv_correct_fft_h3', {}, harm=H3, correct=True))
cases.append(spv('spv_correct_fft_metal_res3', {7: 3}, harm=[(0, 2000, 255, 100, 18), (1, 300, 200, 2, 1)], correct=True))
H16 = [(h, 110 * (h + 1) + 13 * h * h, 255 - 13 * h, (h * 37) % 256, (h * 5) % 19) for h in range(16)]
cases.append(spv('spv_16_harmonics', {}, harm=H16))
cases.append(spv('spv_16_harmonics_res4_HQ', {7: 4, 5: 0}, harm=H16))
cases.append(spv('spv_edge_freqs', {}, harm=[(0, 0, 255, 255, 0), (1, 22050, 255, 255, 1), (2, 21000, 255, 0, 14), (3, 1, 10, 0, 7)]))
cases.append(spv('spv_noenv_sustain_on', {2: 0, 3: 0}, harm=H3))
cases.append(spv('spv_noenv_sustain_off', {2: 0, 3: 0, 6: 0}, harm=H3))
cases.append(spv('spv_env_a100_r50', {2: 100, 3: 50}, harm=H3))
cases.append(spv('spv_sustain_off_a20_r200', {2: 20, 3: 200, 6: 0}, harm=H3))
cases.append(spv('spv_poly1_stealing', {4: 1, 3: 30}, notes=steal, harm=H3))
cases.append(spv('spv_poly32_dense', {4: 32, 3: 300, 0: 60}, notes=steal, harm=H3))
cases.append(spv('spv_pan_vol_changes', {1: 40, 0: 200}, harm=H3, changes=[(8192, 1, 230), (16384, 0, 60), (24576, 1, 128), (32768, 0, 256)]))
cases.append(spv('spv_extreme_pitches', {}, notes=[(0, 'on', 0, 127), (8000, 'on', 120, 127), (16000, 'on', 126, 127),
                                                  (24000, 'off', 0, 0), (30000, 'off', 120, 0), (36000, 'off', 126, 0)], harm=H3))
cases.append(spv('spv_harmonic_change_midrun', {}, harm=H3, hchanges=[(12288, 1, 2500, 255, 9, 6), (25600, 0, 220, 255, 40, 18)], note=ASYN))
cases.append(spv('spv_48k_h3', {3: 100}, harm=H3, sr=48000))
cases.append(spv('spv_96k_spline_res2', {7: 2}, harm=H3, sr=96000))
cases.append(spv('spv_22050_h3', {}, harm=H3, sr=22050, note=SR22N))

# ---------------- FM  ctl: 0 cvol 1 mvol 2 pan 3 cmul 4 mmul 5 selfmod 6..9 C ADSR 10..13 M ADSR 14 mscale 15 poly 16 mode
def fmc(name, ctl, notes=melody, **k): return mod_case('FM', name, ctl, None, notes=notes, **k)
cases.append(fmc('fm_default_melody', {}))
for md, mn in enumerate(['HQ', 'HQmono', 'LQ', 'LQmono']):
    cases.append(fmc('fm_mode_%s_pan60' % mn, {16: md, 2: 60, 1: 90}))
for sm in (1, 64, 256):
    cases.append(fmc('fm_selfmod%d' % sm, {5: sm, 1: 120}))
for cm, mm in ((0, 1), (1, 0), (2, 3), (16, 16), (1, 7), (0, 0)):
    cases.append(fmc('fm_ratio_c%d_m%d' % (cm, mm), {3: cm, 4: mm, 1: 100}))
for ms in range(1, 5):
    cases.append(fmc('fm_mscale%d' % ms, {14: ms, 1: 200}))
cases.append(fmc('fm_env_zero_times', {6: 0, 7: 0, 9: 0, 10: 0, 11: 0, 13: 0}))
cases.append(fmc('fm_env_long', {6: 400, 7: 300, 8: 40, 9: 512, 10: 200, 11: 100, 12: 256, 13: 512}))
cases.append(fmc('fm_sustain0_mod_hot', {8: 0, 12: 0, 1: 256, 0: 256}))
cases.append(fmc('fm_mvol0', {1: 0}))
cases.append(fmc('fm_poly1_stealing', {15: 1, 9: 30}, notes=steal))
cases.append(fmc('fm_poly16_dense', {15: 16, 9: 200, 0: 60}, notes=steal))
cases.append(fmc('fm_ctl_changes', {}, changes=[(8192, 1, 150), (12288, 2, 30), (16384, 3, 3), (20480, 5, 100), (24576, 9, 10), (28672, 16, 0), (32768, 0, 40)]))
cases.append(fmc('fm_extreme_pitches', {}, notes=[(0, 'on', 0, 127), (8000, 'on', 120, 127), (16000, 'on', 126, 127),
                                                  (24000, 'off', 0, 0), (30000, 'off', 120, 0), (36000, 'off', 126, 0)]))
cases.append(fmc('fm_48k_selfmod', {5: 80, 1: 100}, sr=48000))
cases.append(fmc('fm_96k_stereo', {16: 0, 2: 200}, sr=96000))
cases.append(fmc('fm_22050', {}, sr=22050, note=SR22N))

# ---------------- Pitch shifter  ctl: 0 vol 1 pitch (0..1200, 600 = 0) 2 scale 3 feedback 4 grain 5 mode 6 bypass-if-0
def psc(name, ctl, inp='sweep09', **k): return mod_case('PitchShifter', name, ctl, inp, **k)
for pt in (720, 480, 670, 550, 840, 360, 601):
    cases.append(psc('ps_pitch%+d_sweep' % (pt - 600), {1: pt}))
for inp in ('saw', 'noise', 'burst', 'imp'):
    cases.append(psc('ps_up7_%s' % inp, {1: 670}, inp))
for md, mn in enumerate(['HQ', 'HQmono', 'LQ', 'LQmono']):
    cases.append(psc('ps_mode_%s_down5_saw' % mn, {1: 550, 5: md}, 'saw'))
for sc in (0, 50, 200):
    cases.append(psc('ps_scale%d_up12' % sc, {1: 720, 2: sc}))
for fb in (128, 256):
    cases.append(psc('ps_fb%d_up5_burst' % fb, {1: 650, 3: fb}, 'burst'))
for gr in (0, 16, 256):
    cases.append(psc('ps_grain%d_down12_saw' % gr, {1: 480, 4: gr}, 'saw'))
PSAPI = 'the SunVox API cannot preset controllers: "bypass if pitch=0" arrives as an event, so the official run starts with the processed->original crossfade (compare the _event_t0 twin)'
for rt in (0, 1, 2):
    cases.append(psc('ps_pitch0_ret%d_changes' % rt, {6: rt}, 'saw', changes=[(8192, 1, 700), (20480, 1, 600), (30720, 1, 500)], note=PSAPI if rt else ''))
for rt in (1, 2):
    cases.append(psc('ps_pitch0_ret%d_event_t0' % rt, {}, 'saw', changes=[(0, 6, rt), (8192, 1, 700), (20480, 1, 600), (30720, 1, 500)]))
cases.append(psc('ps_vol_changes', {1: 640}, 'noise', changes=[(8192, 0, 100), (16384, 0, 512), (24576, 0, 0), (32768, 0, 300)]))
cases.append(psc('ps_midi_notes', {}, 'saw', notes=[(0, 'on', 60, 100), (8192, 'on', 67, 100), (16384, 'on', 48, 100), (24576, 'on', 72, 100), (32768, 'off', 72, 0)]))
cases.append(psc('ps_48k_up12_fb100', {1: 720, 3: 100}, sr=48000))
cases.append(psc('ps_96k_down7', {1: 530}, 'saw', sr=96000))
cases.append(psc('ps_22050_up3', {1: 630}, sr=22050, note=SR22N))


# ---------------- WaveShaper  ctl: 0 in-vol 1 mix 2 out-vol 3 symmetric 4 mode 5 dc-blocker
# curve files: 256 float32 values 0..1 (PS_CMD_WRITE_CURVE / sv_module_curve units)
def wscurve(name, uints):
    arr = (np.asarray(uints, dtype=np.float64) / 65535.0).astype(np.float32)
    path = os.path.join(W, 'curve_%s.f32' % name)
    arr.tofile(path)
    return path
CUR_INV = wscurve('inv', [(255 - i) * 256 for i in range(256)])
CUR_CLIP = wscurve('clip', [min(i * 256, 40000) for i in range(256)])
CUR_S = wscurve('s', [int(round((3 * u * u - 2 * u * u * u) * 65535)) for i in range(256) for u in [i / 255]])
# the listcomp above is wrong (nested for). Fix below if needed — we'll verify length.
CUR_MAX = wscurve('max', [65535] * 256)
CUR_ZERO = wscurve('zero', [0] * 256)
CUR_DC0 = wscurve('dc0', [20000] + [i * 256 for i in range(1, 256)])          # shape[0] != 0 (DC from silence, symmetric)
CUR_MID = wscurve('mid', [i * 256 if i != 128 else 10000 for i in range(256)])  # shape[128] != 32768 (DC, non-symmetric)
CUR_STEP = wscurve('step', [0 if i < 128 else 65535 for i in range(256)])
CUR_RAND = wscurve('rand', (rng.integers(0, 65536, 256)).tolist())

def wsc(name, ctl, inp='sweep2', **k):
    return mod_case('WaveShaper', name, ctl, inp, **k)

# fix CUR_S if the comprehension produced the wrong length
if len(np.fromfile(CUR_S, np.float32)) != 256:
    CUR_S = wscurve('s', [int(round((3 * (i / 255) ** 2 - 2 * (i / 255) ** 3) * 65535)) for i in range(256)])

WSMODES = ['HQ', 'HQmono', 'LQ', 'LQmono']
for inp in ('sweep2', 'noise15', 'saw', 'sweep09', 'imp', 'tiny'):
    cases.append(wsc('ws_default_%s' % inp, {}, inp))
for md in range(4):
    for sm in (1, 0):
        cases.append(wsc('ws_%s_sym%d_sweep2' % (WSMODES[md], sm), {4: md, 3: sm}, 'sweep2'))
        cases.append(wsc('ws_%s_sym%d_noise15' % (WSMODES[md], sm), {4: md, 3: sm}, 'noise15'))
for v in (0, 128, 512):
    cases.append(wsc('ws_invol%d_sweep2' % v, {0: v}))
    cases.append(wsc('ws_outvol%d_sweep2' % v, {2: v}))
for mx in (0, 64, 128):
    cases.append(wsc('ws_mix%d_sweep2' % mx, {1: mx}))
cases.append(wsc('ws_dcoff_sweep2', {5: 0}))
cases.append(wsc('ws_dcoff_tiny', {5: 0}, 'tiny'))
# custom curves
for nm, cv in (('inv', CUR_INV), ('clip', CUR_CLIP), ('s', CUR_S), ('max', CUR_MAX),
               ('zero', CUR_ZERO), ('step', CUR_STEP), ('rand', CUR_RAND)):
    cases.append(wsc('ws_curve_%s_HQ_sym' % nm, {}, 'sweep2', curve=cv))
    cases.append(wsc('ws_curve_%s_HQ_nonsym' % nm, {3: 0}, 'sweep2', curve=cv))
cases.append(wsc('ws_curve_inv_LQ_sym', {4: 2}, 'sweep2', curve=CUR_INV))
cases.append(wsc('ws_curve_step_LQ_nonsym', {4: 2, 3: 0}, 'sweep2', curve=CUR_STEP))
cases.append(wsc('ws_curve_s_HQmono', {4: 1}, 'noise15', curve=CUR_S))
# DC-producing curves: silence / burst with DC blocker on and off
cases.append(wsc('ws_dc0_sym_dcon_burst', {}, 'burst', curve=CUR_DC0))
cases.append(wsc('ws_dc0_sym_dcoff_burst', {5: 0}, 'burst', curve=CUR_DC0))
cases.append(wsc('ws_mid_nonsym_dcon_burst', {3: 0}, 'burst', curve=CUR_MID))
cases.append(wsc('ws_mid_nonsym_dcoff_burst', {3: 0, 5: 0}, 'burst', curve=CUR_MID))
cases.append(wsc('ws_dc0_LQ_dcoff_burst', {4: 2, 5: 0}, 'burst', curve=CUR_DC0))
cases.append(wsc('ws_changes', {4: 0, 3: 1}, 'sweep2',
                 changes=[(8192, 0, 400), (16384, 1, 128), (24576, 2, 200), (32768, 3, 0), (36864, 4, 2), (40960, 5, 0)]))
cases.append(wsc('ws_curve_change', {}, 'sweep2', curve=CUR_INV, cchanges=[(22016, CUR_S), (33024, CUR_CLIP)]))
cases.append(wsc('ws_48k_clip_HQmono', {4: 1}, 'sweep2', curve=CUR_CLIP, sr=48000))
cases.append(wsc('ws_96k_inv_LQmono_nonsym', {4: 3, 3: 0}, 'noise15', curve=CUR_INV, sr=96000))
cases.append(wsc('ws_22050_default', {}, 'sweep2', sr=22050, note=SR22N))

# ---------------- run + compare
OFFICIAL = os.path.join(R, 'ref/official/svofficial')
if not os.path.exists(OFFICIAL) or '--no-official' in sys.argv: OFFICIAL = None
API_PAD = 256 * 200   # silent lead-in for the "API-mode" Filter comparison (< 2 s so no module goes input-empty)
def filter_api_mode(c, base):
    """The SunVox API cannot create a module with preset controller values: they arrive as controller events and the
    Filter then glides to them. So the official binary, the -ffast-math reference and the JSFX ("-ffast-math order"
    mode) all render the SAME transformed spec: defaults, initial controllers sent as events at t=0, API_PAD silent
    frames, then the original test shifted by API_PAD. The lead-in is trimmed before comparing."""
    P = API_PAD
    def shift(line, timed_keys):
        f = line.split()
        if f and f[0] in timed_keys:
            t = int(f[1])
            f[1] = '0' if t < 0 else str(t + P)
        return ' '.join(f)
    pad = base + '_in_api.f32'
    inp = c['inp'] and INPUTS[c['inp']]
    if inp: np.concatenate([np.zeros((P, 2), np.float32), np.fromfile(inp, np.float32).reshape(-1, 2)]).tofile(pad)
    sv = []
    for line in open(base + '.sv').read().splitlines():
        f = line.split()
        if f[0] == 'frames': line = 'frames %d' % (FR + P)
        elif f[0] == 'input': line = 'input ' + pad
        elif f[0] == 'output': line = 'output %s_APIREF.f32' % base
        elif f[0] == 'ctl' and int(f[1]) < 0 and int(f[2]) in (6, 10) and len(f) == 4:
            line = line + ' %d' % ((int(f[3]) * 32768) // FLT_MAX[int(f[2])])
        sv.append(shift(line, ('ctl', 'on', 'off', 'alloff')))
    # JSFX applies simultaneous slider changes in one @slider pass, so "Set LFO phase" is interpreted with the
    # final LFO unit; send ctl 10 last so SunVox does the same (it applies same-time events in sending order)
    c10 = [l for l in sv if l.startswith('ctl 0 10 ')]
    sv = [l for l in sv if not l.startswith('ctl 0 10 ')]
    k = max([i for i, l in enumerate(sv) if l.startswith('ctl 0 ')] + [5]) + 1
    sv = sv[:k] + c10 + sv[k:]
    open(base + '_api.sv', 'w').write('\n'.join(sv) + '\n')
    js = []
    for line in open(base + '_ffm.js').read().splitlines():
        f = line.split()
        if f[0] == 'frames': line = 'frames %d' % (FR + P)
        elif f[0] == 'input': line = 'input ' + pad
        elif f[0] == 'output': line = 'output %s_APIJS.f32' % base
        if f[0] == 'slider' and f[2] in ('sv_prec', 'sv_tpl'): js.append(line); continue
        js.append(shift(line, ('slider', 'midi')))
    open(base + '_api.js', 'w').write('\n'.join(js) + '\n')
    open(base + '_apioff.sv', 'w').write('\n'.join(sv).replace('_APIREF.f32', '_OFF.f32') + '\n')
    sh(os.path.join(R, 'ref/svref_fast'), base + '_api.sv')
    subprocess.run([os.path.join(T, 'eel/jsfx_run'), PREP['Filter'], base + '_api.js'], check=True, capture_output=True)
    subprocess.run([OFFICIAL, base + '_apioff.sv'], check=True, capture_output=True, cwd=os.path.dirname(OFFICIAL))
    o, r, j = rd(base + '_OFF.f32')[P:], rd(base + '_APIREF.f32')[P:], rd(base + '_APIJS.f32')[P:]
    for suf in ('_in_api.f32', '_APIREF.f32', '_APIJS.f32'):
        if os.path.exists(base + suf): os.remove(base + suf)
    return o, (r, j)
def rd(p): return np.fromfile(p, dtype=np.float32).reshape(-1, 2).astype(np.float64)
import re
cases = [c for c in cases if c['module'] in ONLY]
rows = []
def jsrun(c, spec):
    r = subprocess.run([os.path.join(T, 'eel/jsfx_run'), PREP[c['module']], spec], check=True, capture_output=True, text=True)
    m = re.search(r'\(([\d.]+)x realtime', r.stderr); mt = re.search(r'memtop=(\d+)', r.stderr)
    return (float(m.group(1)) if m else 0.0), (int(mt.group(1)) if mt else None)
def cmp(a, b):
    d = np.abs(a - b)
    return d.max(), math.sqrt((d ** 2).mean()), int((a != b).any(axis=1).sum())
for c in cases:
    M = MOD[c['module']]
    base = write_specs(c)
    sh(os.path.join(R, 'ref/svref_strict'), base + '.sv')
    os.replace(base + '_REF.f32', base + '_REFS.f32')
    sh(os.path.join(R, 'ref/svref_fast'), base + '.sv')
    os.replace(base + '_REF.f32', base + '_REFF.f32')
    rt_exact, memtop = jsrun(c, base + '.js')
    rt_fast, _ = jsrun(c, base + '_fast.js')
    jm = None
    if M['ffm']:
        jsrun(c, base + '_ffm.js'); jm = rd(base + '_JSM.f32')
    # official prebuilt SunVox binary (ref/official/svofficial, public C API)
    off = offref = None
    if OFFICIAL and not c.get('finetune') and not c.get('api_skip'):
        if c['module'] != 'Filter':
            spec = open(base + '.sv').read().replace('_REF.f32', '_OFF.f32')
            spec += ''.join(l + '\n' for l in M.get('offextra', ()))
            open(base + '_off.sv', 'w').write(spec)
            subprocess.run([OFFICIAL, base + '_off.sv'], check=True, capture_output=True, cwd=os.path.dirname(OFFICIAL))
            off = rd(base + '_OFF.f32')
        else:
            off, offref = filter_api_mode(c, base)
    rs, rf, js, jf = rd(base + '_REFS.f32'), rd(base + '_REFF.f32'), rd(base + '_JS.f32'), rd(base + '_JSF.f32')
    peak = np.abs(rs).max()
    m1 = cmp(js, rs); m2 = cmp(js, rf); m3 = cmp(jf, rs); m4 = cmp(rs, rf)
    jtarget = offref[1] if offref else (jm if jm is not None else js)    # JSFX render meant to match the official build
    mo = cmp(jtarget, off) if off is not None else None
    rows.append(dict(case=c['name'], module=c['module'], sr=c['sr'], peak=peak,
                     exact_vs_strict_max=m1[0], exact_vs_strict_rms=m1[1], exact_vs_strict_ndiff=m1[2],
                     exact_vs_fast_max=m2[0], exact_vs_fast_ndiff=m2[2],
                     fastjs_vs_strict_max=m3[0], fastjs_vs_strict_rms=m3[1],
                     strict_vs_fastbuild_max=m4[0], strict_vs_fastbuild_ndiff=m4[2],
                     bit_identical=(m1[2] == 0),
                     ffm_mode_vs_fastbuild_max=(cmp(jm, rf)[0] if jm is not None else ''),
                     ffm_mode_vs_fastbuild_ndiff=(cmp(jm, rf)[2] if jm is not None else ''),
                     official_vs_fastbuild_ndiff=('' if off is None else cmp(off, offref[0] if offref else rf)[2]),
                     official_vs_strict_ndiff=('' if off is None or offref else cmp(off, rs)[2]),
                     jsfx_vs_official_max=('' if mo is None else mo[0]),
                     jsfx_vs_official_rms=('' if mo is None else mo[1]),
                     jsfx_vs_official_ndiff=('' if mo is None else mo[2]),
                     rt_exact=rt_exact, rt_fast=rt_fast, memtop=('' if memtop is None else memtop), note=c.get('note', '')))
    print('%-40s peak %.3f | exact: max %.3g ndiff %d | vs -ffast-math ref: max %.3g ndiff %d | fast JSFX: max %.3g | official: %s | %.1fx/%.1fx RT' %
          (c['name'], peak, m1[0], m1[2], m2[0], m2[2], m3[0], '-' if mo is None else '%.3g/%d' % (mo[0], mo[2]), rt_exact, rt_fast), flush=True)
    if '--keep' not in sys.argv:   # renders are ~350 KB each; pass --keep to inspect them
        for suf in ('_REFS.f32', '_REFF.f32', '_JS.f32', '_JSF.f32', '_JSM.f32', '_OFF.f32'):
            if os.path.exists(base + suf): os.remove(base + suf)

tag = '' if ONLY == ALLMODS else '_' + '_'.join(ONLY)
with open(os.path.join(T, 'results%s.csv' % tag), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def fmt(x): return '0' if x == 0 else '%.2e' % x
L = ['# SunVox port: numerical comparison', '',
     'All renders: 1 s (%d frames), host block %d, stereo float32; 44.1 kHz unless the case name says otherwise. References: the unmodified SunVox module source compiled by ref/build.sh (strict IEEE and -O3 -ffast-math) and the official prebuilt sunvox.so driven through its C API (ref/official).' % (FR, BLOCK),
     '"ndiff" = number of frames where L or R differ at all (float32 compare). Errors are absolute (full scale = 1.0). "RT" = realtime factor of the JSFX in the offline EEL2 runner (portable bytecode interpreter, exact / fast mode).', '']
summary = ['## Summary', '', '| module | cases | JSFX exact == ref strict | JSFX exact == ref fast-math | JSFX "official" render == official sunvox.so (compared) | max abs err vs strict (exact mode) | max abs err fast mode | RT exact (min / median) | RT fast (median) |', '|---|---|---|---|---|---|---|---|---|']
for mod in ALLMODS:
    m = [r for r in rows if r['module'] == mod]
    if not m: continue
    mo = [r for r in m if r['jsfx_vs_official_ndiff'] != '']
    rte = sorted(r['rt_exact'] for r in m); rtf = sorted(r['rt_fast'] for r in m)
    summary.append('| %s | %d | %d | %d | %d (%d) | %s | %s | %.1fx / %.1fx | %.1fx |' % (
        mod, len(m), sum(r['exact_vs_strict_ndiff'] == 0 for r in m), sum(r['exact_vs_fast_ndiff'] == 0 for r in m),
        sum(r['jsfx_vs_official_ndiff'] == 0 for r in mo), len(mo),
        fmt(max(r['exact_vs_strict_max'] for r in m)), fmt(max(r['fastjs_vs_strict_max'] for r in m)),
        rte[0], rte[len(rte) // 2], rtf[len(rtf) // 2]))
summary += ['', '"official" render = the JSFX precision mode meant to match the official binary: Filter "-ffast-math order" (API-mode renders, see NOTES.md); Distortion / Reverb / DrumSynth / SpectraVoice / FM / PitchShifter "official x86_64 build" (sv_prec 2, direct renders; the official SpectraVoice runs get a 1024-frame pre-roll and a 300 ms wait after controller events, because SunVox builds the wavetable in a worker thread); Generator: bit-exact mode. Times are from the offline runner (EEL2 portable bytecode interpreter, not the REAPER JIT).', '']
L += summary
for mod in ALLMODS:
    m = [r for r in rows if r['module'] == mod]
    if not m: continue
    ff = MOD[mod]['ffm']
    L += ['## ' + mod, '',
          '| case | peak | JSFX exact vs ref strict: max / RMS / ndiff | JSFX exact vs ref -ffast-math: max / ndiff | JSFX fast(double) vs ref strict: max / RMS | ref strict vs ref fast-math: max / ndiff |' + (' "-ffast-math order" mode vs ref fast-math: max / ndiff |' if ff else '') + ' official sunvox.so vs: ref strict ndiff / ref fast-math ndiff | JSFX vs official: max / RMS / ndiff | RT exact / fast | note |',
          '|---|---|---|---|---|---|' + ('---|' if ff else '') + '---|---|---|---|']
    for r in m:
        fcol = (' %s |' % ('' if r['ffm_mode_vs_fastbuild_ndiff'] == '' else '%s / %d' % (fmt(r['ffm_mode_vs_fastbuild_max']), r['ffm_mode_vs_fastbuild_ndiff']))) if ff else ''
        of = 'n/a' if r['official_vs_fastbuild_ndiff'] == '' else '%s / %d' % ('-' if r['official_vs_strict_ndiff'] == '' else r['official_vs_strict_ndiff'], r['official_vs_fastbuild_ndiff'])
        oj = 'n/a' if r['jsfx_vs_official_ndiff'] == '' else '%s / %s / %d' % (fmt(r['jsfx_vs_official_max']), fmt(r['jsfx_vs_official_rms']), r['jsfx_vs_official_ndiff'])
        L.append('| %s | %.3f | %s / %s / %d %s | %s / %d | %s / %s | %s / %d |%s %s | %s | %.1fx / %.1fx | %s |' % (
            r['case'], r['peak'], fmt(r['exact_vs_strict_max']), fmt(r['exact_vs_strict_rms']), r['exact_vs_strict_ndiff'],
            '**bit-identical**' if r['bit_identical'] else '', fmt(r['exact_vs_fast_max']), r['exact_vs_fast_ndiff'],
            fmt(r['fastjs_vs_strict_max']), fmt(r['fastjs_vs_strict_rms']), fmt(r['strict_vs_fastbuild_max']), r['strict_vs_fastbuild_ndiff'], fcol, of, oj,
            r['rt_exact'], r['rt_fast'], r['note']))
    L.append('')
open(os.path.join(T, 'results%s.md' % tag), 'w').write('\n'.join(L) + '\n')
print('\n'.join(summary))
