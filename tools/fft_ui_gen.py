# exec()'d by build_fft.py: generates the @gfx metadata and the slider-number dispatch functions, inserts tools/fft_ui.eel
SHORT = {PREC.split(',')[0]: 'bit-exact (strict)', PREC.split(',')[1]: 'fast (double)', PREC.split(',')[2]: 'bit-exact (official)'}
HLAB = {1: 'Sample rate', 2: 'Channels', 3: 'Buffer (samples)', 4: 'Overlap', 5: 'Feedback', 6: 'Noise reduction', 7: 'Phase gain',
        8: 'All-pass', 9: 'Random freq spread', 10: 'Random phase', 11: 'Random phase (lite)', 12: 'Freq shift', 13: 'Deform 1',
        14: 'Deform 2', 15: 'HP cutoff', 16: 'LP cutoff', 17: 'Volume', 18: 'Precision', 19: 'Random seed', 20: 'Report latency'}
DESC = {1: 'Module sample rate (SunVox default 44100); other rates are resampled to the host rate',
        2: 'Mono processes the left input only (click = next, right-click = menu)',
        3: 'FFT frame size in samples: bigger = finer frequency resolution, more latency',
        4: 'Overlapping frames: off / 2x / 4x (Hann window)',
        5: 'Feedback of the previous frame into the next one (0-32768)',
        6: 'Noise reduction: attenuates bins below the frame average (0-32768)',
        7: 'Phase gain: 16384 = unchanged, 0 = zero phase, more = phase multiplied',
        8: 'All-pass: phase rotation of every bin (0-32768 = 0..360 degrees)',
        9: 'Random frequency spread: bins moved randomly',
        10: 'Random phase: every bin gets a random phase offset',
        11: 'Random phase (lite): one random rotation for the whole frame',
        12: 'Frequency shift in bins, -4096..+4096 (shifts the spectrum, not a pitch shifter)',
        13: 'Deform 1: phase multiplied by bin number',
        14: 'Deform 2: soft spectral compressor',
        15: 'High-pass cutoff (linear in frequency); also draggable in the spectrum',
        16: 'Low-pass cutoff (linear in frequency); also draggable in the spectrum',
        17: 'Output volume (32768 = 100%)',
        18: 'Precision: bit-exact strict / fast (low CPU) / bit-exact official x86_64 (high CPU)',
        19: 'Seed for the random controls: 0 = from the clock, any other value repeats',
        20: 'Tell REAPER the total delay for plugin delay compensation'}
SL = re.findall(r'^slider(\d+):(\w+)=(-?\d+)<(-?\d+),(-?\d+),(\d+)(?:\{([^}]*)\})?(?::[^>]*)?>(.*)$', T, re.M)
assert len(SL) == 20, len(SL)
sets = {}; meta = []; wr = []; nt = []; chg = []
for num, var, dflt, mn, mx, st, labs, name in SL:
    num, dflt, mn, mx = int(num), int(dflt), int(mn), int(mx)
    ls = 0
    if labs:
        labs = tuple(SHORT.get(x, x) for x in labs.split(','))
        assert len(labs) == mx - mn + 1, (num, labs)
        ls = sets.setdefault(labs, len(sets) + 1)
    step = 1 if num == 19 else max(1, round((mx - mn) / 64))
    if num == 12: step = 32
    meta.append('UMIN[%d]=%d;UMAX[%d]=%d;UDEF[%d]=%d;UST[%d]=%d;UL[%d]=%d;' % (num, mn, num, mx, num, dflt, num, step, num, ls))
    wr.append('id === %d ? ( %s = v );' % (num, var))
    nt.append('id === %d ? ( e ? slider_automate(%s, 1) : slider_automate(%s) );' % (num, var, var))
    chg.append('id === %d ? sliderchange(%s);' % (num, var))
rd = ['UV[%d] = %s;' % (int(n_), v_) for n_, v_, *_ in SL]
lbl = []
for labs, k in sets.items():
    for i, l in enumerate(labs): lbl.append('set === %d && v === %d ? strcpy(s, "%s");' % (k, i, l))
hl = ['k === %d ? strcpy(s, "%s");' % (i, l) for i, l in HLAB.items()]
ds = ['id === %d ? strcpy(s, "%s") :' % (i, v) for i, v in DESC.items()] + ['strcpy(s, "");']
funcs = ('function ui_read() ( ' + ' '.join(rd) + ' );\n'
         'function ui_write(id, v) ( ' + '\n  '.join(wr) + ' );\n'
         'function ui_notify(id, e) ( ' + '\n  '.join(nt) + ' );   // slider_automate(var) = touch / change, (var, 1) = end touch\n'
         'function ui_chg(id) ( ' + '\n  '.join(chg) + ' );\n'
         'function ui_lbl(set, v, s) ( ' + '\n  '.join(lbl) + ' );\n'
         'function ui_hlabel(k, s) ( ' + ' '.join(hl) + ' );\n'
         'function ui_desc(id, s) (\n  ' + '\n  '.join(ds) + '\n);\n')
T = T.replace('//@@UIMETA@@', '\n'.join(meta))
T = T.replace('//@@UIFUNCS@@', funcs)
T = T.replace('//@@UICODE@@', open(uip).read())
