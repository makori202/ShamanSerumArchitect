"""Psytrance / goa bass for Serum 2.

The style numbers come from PsyRoll (the rolling-bass engine of the SHAMAN APE suite), whose values were tuned by ear
(cutoff in Hz, filter-envelope depth in octaves, decays in ms). They are translated here into Serum 2 parameters.
The musical shape is intentionally simple and proven for this genre:
  mono voice, one saw layer, a sine-ish sub one octave lower, 24 dB ladder low-pass, short pluck on the cutoff from a
  separate envelope, tight amp envelope, light saturation, optional glide for goa."""
import random
from .engine import Preset, hz_to_norm, oct_to_amount

# name -> dict(label, cutoff_hz, env_oct, fdecay_ms, adecay_ms, attack_ms, release_ms, sub, drive, reso, glide_ms, osc_oct)
STYLES = {
    "fullon":      dict(label="Full-on KBBB",  cutoff_hz=110, env_oct=6.5, fdecay_ms=45,  adecay_ms=400,  attack_ms=0.5, release_ms=4,  sub=0.00, drive=0.25, reso=0.05, glide_ms=0,  osc_oct=0),
    "prog":        dict(label="Prog / Offbeat",cutoff_hz=140, env_oct=5.0, fdecay_ms=70,  adecay_ms=500,  attack_ms=0.5, release_ms=12, sub=0.35, drive=0.20, reso=0.05, glide_ms=0,  osc_oct=0),
    "triplet":     dict(label="Triplet",       cutoff_hz=120, env_oct=5.5, fdecay_ms=55,  adecay_ms=450,  attack_ms=0.5, release_ms=10, sub=0.20, drive=0.25, reso=0.08, glide_ms=0,  osc_oct=0),
    "goa_roll":    dict(label="Goa Roll",      cutoff_hz=100, env_oct=3.8, fdecay_ms=110, adecay_ms=900,  attack_ms=4.0, release_ms=60, sub=0.25, drive=0.12, reso=0.05, glide_ms=35, osc_oct=0),
    "goa_octave":  dict(label="Goa Octave",    cutoff_hz=100, env_oct=3.6, fdecay_ms=100, adecay_ms=900,  attack_ms=4.0, release_ms=50, sub=0.20, drive=0.12, reso=0.05, glide_ms=25, osc_oct=0),
    "goa_sync":    dict(label="Goa Sync",      cutoff_hz=105, env_oct=3.8, fdecay_ms=130, adecay_ms=1000, attack_ms=4.0, release_ms=60, sub=0.25, drive=0.12, reso=0.05, glide_ms=40, osc_oct=0),
    "goa_melodic": dict(label="Goa Melodic",   cutoff_hz=105, env_oct=3.8, fdecay_ms=120, adecay_ms=900,  attack_ms=4.0, release_ms=60, sub=0.20, drive=0.12, reso=0.05, glide_ms=45, osc_oct=0),
    "goa_squelch": dict(label="Goa Squelch",   cutoff_hz=90,  env_oct=3.4, fdecay_ms=170, adecay_ms=900,  attack_ms=4.0, release_ms=60, sub=0.25, drive=0.10, reso=0.50, glide_ms=35, osc_oct=0),
    "dark_deep":   dict(label="Dark Deep",     cutoff_hz=80,  env_oct=5.5, fdecay_ms=35,  adecay_ms=400,  attack_ms=0.5, release_ms=6,  sub=0.40, drive=0.30, reso=0.05, glide_ms=0,  osc_oct=0),
}

def _jit(rng, v, rel):  return v * (1.0 + rng.uniform(-rel, rel))

def build(style, name, seed=1, variation=0.10):
    """variation: random spread (0 = exactly the style numbers)."""
    s = STYLES[style]; rng = random.Random(seed)
    cutoff = _jit(rng, s["cutoff_hz"], variation); env_oct = _jit(rng, s["env_oct"], variation)
    fdec = _jit(rng, s["fdecay_ms"], variation * 1.5); adec = _jit(rng, s["adecay_ms"], variation)
    drive = min(1.0, max(0.0, _jit(rng, s["drive"], variation * 2))); sub = min(1.0, max(0.0, _jit(rng, s["sub"], variation * 1.5)))
    reso = min(1.0, max(0.0, _jit(rng, s["reso"], variation))) if s["reso"] > 0 else 0.0

    p = Preset(name, tags=["Mono", "Bass", "Psytrance"], description=f"SHAMAN APE {s['label']} (generated, seed {seed})")
    # Oscillator A: saw (Default Shapes at its default position), one voice, at the pitch of the MIDI note (psy bass is played at E1-G2)
    p.osc(0, kParamEnable=1.0, kParamOctave=s["osc_oct"], kParamVolume=0.75)
    # Osc B/C, noise: off. Sub: oscillator slot 4
    for i in (1, 2, 3): p.osc(i, kParamEnable=0.0)
    p.osc(4, kParamEnable=1.0 if sub > 0.01 else 0.0, kParamOctave=-1.0, kParamVolume=0.05 + 0.40 * sub)
    p.t["Oscillator4"]["SubOsc4"]["plainParams"] = {"kParamShape": "kRoundRect"} if sub > 0.01 else "default"
    # Filter: 24 dB ladder low-pass, moved by the pluck envelope (Env 2 = module Env1, source id 3)
    p.set("VoiceFilter0", kParamEnable=1.0, kParamType="MgL24", kParamFreq=hz_to_norm(cutoff), kParamReso=100.0 * reso,
          kParamDrive=100.0 * (0.10 + 0.5 * drive))
    p.set("Env0", kParamAttack=s["attack_ms"] / 1000.0, kParamDecay=adec / 1000.0, kParamSustain=0.0, kParamRelease=s["release_ms"] / 1000.0)
    p.set("Env1", kParamAttack=0.0, kParamDecay=fdec / 1000.0, kParamSustain=0.0, kParamRelease=0.05)
    p.mod("env_filter", ("cutoff", 0), oct_to_amount(env_oct))
    # Macros: 1 = cutoff, 2 = sub level
    p.macro(0, "CUTOFF"); p.mod("macro1", ("cutoff", 0), 40.0)
    p.macro(1, "SUB");    p.mod("macro2", ("osc_vol", 4), 60.0)
    # Voice: mono, portamento only for goa styles
    g = {"kParamMasterVolume": 0.5, "kParamMonoToggle": 1.0}
    if s["glide_ms"] > 0: g.update(kParamPortaAlways=1.0, kParamPortaScaled=1.0, kParamPortamentoTime=s["glide_ms"] / 1000.0)
    p.set("Global0", **g)
    if drive > 0.02: p.fx_distortion(drive_pct=100.0 * drive)
    return p

def calibration_pack():
    """Presets that isolate one unit each so the real Serum display can confirm the hypotheses."""
    out = []
    for x in (0.2, 0.4, 0.6, 0.8):
        p = build("goa_roll", f"CAL cutoff x={x}", variation=0.0)
        p.set("VoiceFilter0", kParamFreq=x, kParamReso=0.0, kParamDrive=0.0); p.set("Env1", kParamDecay=0.05)
        for k in range(64): p.t[f"ModSlot{k}"] = {"plainParams": "default"}
        p.t["FXRack0"]["FX"] = []; out.append(p)
    for pos in (1, 64, 128, 192, 256):
        p = build("goa_roll", f"CAL table-pos {pos}", variation=0.0); p.wt(0, kParamTablePos=pos); out.append(p)
    for amt in (25.0, 50.0, 100.0):
        p = build("goa_roll", f"CAL env-amount {int(amt)}", variation=0.0)
        p.t["ModSlot0"]["plainParams"]["kParamAmount"] = amt; p.set("Env1", kParamDecay=1.5); out.append(p)
    return out
