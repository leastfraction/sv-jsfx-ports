#!/usr/bin/env python3
"""Writes a few single-cycle example waveforms (16-bit mono PCM WAV, 256 frames = exactly one cycle) for the FMX "Custom wave file"
slider: copy them to REAPER\\Data\\FMXWaves. usage: python3 tools/make_fmx_waves.py [outdir]  (default SunVox/FMXWaves)"""
import os, sys, wave, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'SunVox/FMXWaves'); os.makedirs(out, exist_ok=True)
k = np.arange(256) / 256.0
def harm(w, ph=None):
    y = sum(a * np.sin(2 * np.pi * (n + 1) * k + (0 if ph is None else ph[n])) for n, a in enumerate(w)); return y / np.abs(y).max()
W = {
 'epiano_tine': harm([1.0, 0.0, 0.55, 0.0, 0.0, 0.0, 0.18, 0.0, 0.0, 0.0, 0.0, 0.07], [0, 0, 0.4, 0, 0, 0, 1.1, 0, 0, 0, 0, 2.0]),
 'organ_drawbars': harm([1.0, 0.8, 0.6, 0.45, 0, 0.3, 0, 0.25]),
 'soft_saw': harm([1 / n for n in range(1, 17)]),
 'hollow_square': harm([1 / n if n % 2 else 0 for n in range(1, 18)]),
 'pulse_25': (np.where(k < 0.25, 1.0, -1.0) * 0.9),
 'vocal_ah': harm([1.0, 0.7, 0.9, 0.5, 0.25, 0.4, 0.3, 0.12, 0.08, 0.1, 0.05]),
 'half_wave': np.maximum(np.sin(2 * np.pi * k), 0) * 1.8 - 0.55,
 'bell_inharmonic': harm([1.0, 0, 0, 0.5, 0, 0, 0.35, 0, 0, 0, 0.2, 0, 0, 0, 0, 0.12], [0, 0, 0, 1.0, 0, 0, 2.2, 0, 0, 0, 0.5, 0, 0, 0, 0, 1.7]),
}
for name, y in W.items():
    y = np.clip(y, -1, 1); pcm = np.round(y * 32767).astype('<i2')
    with wave.open(os.path.join(out, name + '.wav'), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(44100); f.writeframes(pcm.tobytes())
open(os.path.join(out, 'README.txt'), 'w').write("""FMX custom waveforms (REAPER\\Data\\FMXWaves)
Pick one in the "Custom wave file" slider of SunVox FMX (port): the WHOLE file becomes one cycle of the custom waveform
(resampled to 256 points; peaks above 1 are scaled down). Use it with an operator whose waveform is "custom".
Own files: .wav (first channel), .txt (one number per line, -1..1; end the file with a newline) or .raw (experimental), any length up to
32768 samples. The loaded wave is then saved with the project / presets, so the file is not needed afterwards.
""")
print('wrote', len(W), 'waves to', out)
