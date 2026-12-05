# SHAMAN SERUM ARCHITECT (v2 – native Serum 2)

Generates **real Serum 2 presets (`.SerumPreset`)** for psytrance / goa. This replaces the v14 approach (patching Serum 1 `.fxp` bytes).

## Status (honest)
| Part | State |
|---|---|
| Read/write `.SerumPreset` (XferJson + zstd + CBOR) | Done. Verified on 312 real presets: lossless round-trip. |
| Bass engine (9 psy/goa styles) | Done, **not yet heard in Serum 2**. Unit tests only. |
| Units (cutoff Hz, env depth) | Hypotheses, to be confirmed with `CALIBRATION.md`. |
| Lead / Pluck / Pad / FX / Acid | Not started. |
| Wavetable extractor, Sample-to-preset, MIDI, taste model | To be ported from v14 after the bass sounds right. |

## Use (Windows)
1. Install Python 3.10+ (python.org, tick "Add to PATH").
2. Double-click `Run_Bass.bat`, pick a style and a count.
3. Serum 2: refresh the preset browser, open `User / Shaman_Architect`.
Play the bass from your PsyBass / PsyRoll MIDI around E1–G2 (octave 0 = the pitch you play).

## Dev
`python -m unittest discover -s tests` (set `SERUM_PRESETS_DIR` to a folder of your own presets for the extra round-trip test).
The bundled skeleton (`shaman_serum/data/skeleton.cbor`) holds only module layout, no sounds. Rebuild with `tools/build_skeleton.py`.
Your own presets are never copied into this repo.
