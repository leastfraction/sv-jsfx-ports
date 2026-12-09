SunVox JSFX ports (0.1.0-beta.1)
==================================

Unofficial REAPER ports of SunVox modules. Not affiliated with WarmPlace.
SunVox is a trademark of its owner.

Copy this whole folder into REAPER's Effects directory, so the result is:

  Effects/SunVox/*.jsfx
  Effects/SunVox/sunvox_lib/
  Effects/SunVox/FMXWaves/

Keep sunvox_lib next to the plugins. The .jsfx files import it by relative path.

Windows:  %APPDATA%\REAPER\Effects\SunVox
macOS:    ~/Library/Application Support/REAPER/Effects/SunVox
Linux:    ~/.config/REAPER/Effects/SunVox

Then restart REAPER, or reopen the FX browser so it rescans.

REAPER 6.74 or newer is required for FMX and SpectraVoice (more than 64 sliders).
REAPER 6.79 or newer is recommended.

FMX, Generator and Analog Generator load wave files from REAPER's Data/FMXWaves
folder, not from this Effects folder. See FMXWaves/README.txt.

The 5-operator FMX classic is not in this folder. It is variants/SunVox_FMX_5op.jsfx
in the source repository. Copy that one file in here if you want it beside the
6-operator FMX.

Full documentation: https://github.com/leastfraction/sv-jsfx-ports
