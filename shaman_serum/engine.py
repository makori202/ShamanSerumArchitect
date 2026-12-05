"""Preset builder on top of the neutral skeleton.

Everything here writes only parameters that were observed in real Serum 2.0.x presets
(see data/param_ranges.json). Anything that is a HYPOTHESIS about units is listed in HYPOTHESES
and is what the calibration pack (python -m shaman_serum calibrate) is for."""
import copy, json, math, os, random
from . import cbor, container

DATA = os.path.join(os.path.dirname(__file__), "data")

# Units we believe but have NOT yet confirmed against the Serum 2 display:
HYPOTHESES = {
    "VoiceFilter.kParamFreq": "0..1 knob position; Hz = 20 * 1000**x (20 Hz .. 20 kHz, log). Checked only for plausibility.",
    "ModSlot.kParamAmount": "percent of the destination's full range, so octaves = amount/100 * log2(1000).",
    "Oscillator.kParamVolume": "0..1; the real display curve (dB) is unknown.",
    "WTOsc.kParamTablePos": "default position of 'Default Shapes' is assumed to be a saw (238 of 312 presets leave it untouched).",
}
OCT_FULL = math.log2(1000.0)          # octaves spanned by the whole cutoff knob under the log hypothesis

MODSRC = {"env_filter": [3, 0], "macro1": [25, 0], "macro2": [26, 0]}      # source ids, inferred from real presets
DEST = {  # (typeString, name, moduleParamID) as written by Serum itself
    "cutoff": ("VoiceFilter", "kParamFreq", 3), "osc_vol": ("Oscillator", "kParamVolume", 1)}

def load_skeleton():
    with open(os.path.join(DATA, "skeleton.cbor"), "rb") as f:
        return cbor.loads(f.read())

def hz_to_norm(hz):  return min(1.0, max(0.0, math.log(max(hz, 20.0) / 20.0) / math.log(1000.0)))
def norm_to_hz(x):   return 20.0 * 1000.0 ** x
def oct_to_amount(o): return min(100.0, max(0.0, o / OCT_FULL * 100.0))

class Preset:
    """Thin editor over a skeleton tree."""
    def __init__(self, name, author="SHAMAN APE", tags=None, description=""):
        self.t = load_skeleton()
        self.name = name
        self.t["presetName"], self.t["presetAuthor"], self.t["presetDescription"] = name, author, description
        self.tags = tags or ["Mono", "Bass"]
        self._slot = 0

    # --- plain parameter writers (values are written exactly as Serum stores them: float64) ---
    def _pp(self, key):
        node = self.t[key]
        if not isinstance(node.get("plainParams"), dict): node["plainParams"] = {}
        return node["plainParams"]
    def set(self, module, **kv):
        pp = self._pp(module)
        for k, v in kv.items(): pp[k] = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
    def osc(self, i, **kv): self.set(f"Oscillator{i}", **kv)
    def wt(self, i, **kv):
        node = self.t[f"Oscillator{i}"][f"WTOsc{i}"]
        if not isinstance(node.get("plainParams"), dict): node["plainParams"] = {}
        for k, v in kv.items(): node["plainParams"][k] = float(v)
    def mod(self, source, dest, amount):
        tp, name, pid = DEST[dest[0]]
        self.t[f"ModSlot{self._slot}"] = {
            "destModuleID": dest[1], "destModuleParamID": pid, "destModuleParamName": name,
            "destModuleTypeString": tp, "plainParams": {"kParamAmount": float(amount)}, "source": list(MODSRC[source])}
        self._slot += 1
    def macro(self, i, name, value=0.0): self.t[f"Macro{i}"] = {"name": name, "plainParams": {"kParamValue": float(value)} if value else "default"}
    def fx_distortion(self, drive_pct, mode="kSoftClip"):   # Wet left at Serum's default (real presets never store 100)
        self.t["FXRack0"]["FX"].append({"FXDistortion": {"plainParams": {"kParamDrive": float(drive_pct), "kParamMode": mode}}, "flex": [{}, {}], "kUIParamMixOrGain": 0.0, "type": 0})

    def to_file(self, path):
        meta = {"fileType": "SerumPreset", "presetAuthor": self.t["presetAuthor"], "presetDescription": self.t["presetDescription"],
                "presetName": self.name, "product": "Serum2", "productVersion": "2.0.22", "tags": self.tags,
                "url": "https://xferrecords.com/", "vendor": "Xfer Records", "version": 8.0}
        container.write(path, meta, self.t)
