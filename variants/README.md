# Variants

`SunVox_FMX_5op.jsfx` is the earlier FMX port: five operators, matching the SunVox FMX module (`psynths_fm2.cpp`). The file in `SunVox/SunVox_FMX.jsfx` is the later 6-operator build (DX-style algorithm picker and De-click).

The FX browser name of this file is **SunVox FMX 5-op classic (port)**, so it can sit next to **SunVox FMX (port)** without a name clash. The title drawn in the panel uses the same words. The Custom wave button sits further right than on the 6-operator panel, so the longer title is not covered. No DSP was changed.

To use it, copy `SunVox_FMX_5op.jsfx` into the same Effects folder as the other plugins, next to `sunvox_lib/`. It imports `sunvox_lib/sv_common.jsfx-inc`, `sv_tables.jsfx-inc` and `sv_synth.jsfx-inc` by relative path. The file does nothing useful on its own in this `variants/` directory.

It has 123 sliders, so it needs REAPER 6.74 or newer. 6.79 or newer is recommended. See the repository README.
