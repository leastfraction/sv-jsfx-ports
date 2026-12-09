# Roadmap

These are plans, not promises. Nothing here is scheduled, and any of it may change or be dropped.

The ports in this repository are the place the designs get tried. The long-term plan is to take the extended JSFX designs back to C as new modules for an eventual custom build of the SunVox developer library. The rest of that library would stay as it is.

The official SunVox application and the official players will not load project files that use these custom modules. They are meant for use through the library API, for example in LÖVE projects via love_sunvox bindings.

## Back to C

1. **Reverb+.** Port the extended reverb back to C as a new module: shimmer, modulation, and possibly ducking. The faithful Reverb port stays the reference for the original SunVox module.
2. **Flanger, then Chorus.** First a faithful JSFX port of SunVox's Flanger. That port is then meant to grow into a fuller multi-voice Chorus module, and that Chorus design is what would be ported back to C.

## JSFX ideas under discussion

These are possible improvements to the existing ports. They are not agreed features.

- SpectraVoice pitch bend.
- Interval locking for harmonics.
- Typed frequency entry.

Discussion of any of these belongs in the development notes and in issues. A line in this file does not mean the work has started.
