FMX custom waveforms (REAPER\Data\FMXWaves)
Pick one in the "Custom wave file" slider of SunVox FMX (port): the WHOLE file becomes one cycle of the custom waveform
(resampled to 256 points; peaks above 1 are scaled down). Use it with an operator whose waveform is "custom".
Own files: .wav (first channel), .txt (one number per line, -1..1; end the file with a newline) or .raw (experimental), any length up to
32768 samples. The loaded wave is then saved with the project / presets, so the file is not needed afterwards.

These examples sit next to the plugins in the repository. The file slider reads REAPER's Data/FMXWaves directory, not the Effects folder, so copy the files there before loading them. Generator and Analog Generator use the same folder; those two reduce a cycle to 32 steps.
