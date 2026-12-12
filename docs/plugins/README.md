# Plugins

Parameters below are the JSFX sliders. Where a module has a SunVox controller, slider n is that controller's index plus one. Ranges are SunVox units unless noted. Defaults are the values in the plugin file.

Hidden sliders (a `-` at the start of the name) do not appear in REAPER's stock slider panel. They are still saved, automated and edited from the `@gfx` panel.

| Plugin | Page |
|---|---|
| Analog Generator | [Analog-Generator.md](Analog-Generator.md) |
| Chorus (original) | [Chorus.md](Chorus.md) |
| Distortion | [Distortion.md](Distortion.md) |
| DrumSynth | [DrumSynth.md](DrumSynth.md) |
| FFT | [FFT.md](FFT.md) |
| Filter | [Filter.md](Filter.md) |
| Flanger | [Flanger.md](Flanger.md) |
| FM | [FM.md](FM.md) |
| FMX (6-op) | [FMX.md](FMX.md) |
| FMX 5-op classic | [FMX-5op.md](FMX-5op.md) |
| Generator | [Generator.md](Generator.md) |
| Pitch Shifter | [Pitch-Shifter.md](Pitch-Shifter.md) |
| Reverb | [Reverb.md](Reverb.md) |
| Reverb+ | [Reverb-Plus.md](Reverb-Plus.md) |
| SpectraVoice | [SpectraVoice.md](SpectraVoice.md) |
| Vocal Filter | [Vocal-Filter.md](Vocal-Filter.md) |
| WaveShaper | [WaveShaper.md](WaveShaper.md) |

Panel gestures, where a plugin has a drawn panel, are the same family: drag to change (Shift or Ctrl is fine, both together is finer), wheel, double-click restores the default, click steps an enum, right-click opens a menu. A gesture calls `slider_automate` while it runs and ends as one undo point. Details that differ are on the plugin's page.
