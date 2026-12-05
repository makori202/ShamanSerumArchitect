"""Build shaman_serum/data/skeleton.cbor: the *structure* of a Serum 2 mono-bass preset with every value reset.

usage: python tools/build_skeleton.py "<path to any simple mono bass .SerumPreset you own>"
The output holds module layout only (no sounds, no names, no modulation, no effects)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shaman_serum import container, cbor

ENV_CURVES = {"kParamCurve1": 50.0, "kParamCurve2": 66.60000000000001, "kParamCurve3": 66.60000000000001}

def neutral(x, path=""):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k == "plainParams" and isinstance(v, dict): out[k] = "default"
            else: out[k] = neutral(v, path + "/" + k)
        return out
    if isinstance(x, list): return [neutral(v, path) for v in x]
    return x

def main(src, dst):
    meta, tree, _ = container.read(src)
    t = neutral(tree)
    for i in range(4): t[f"Env{i}"] = {"plainParams": dict(ENV_CURVES)}
    for i in range(64): t[f"ModSlot{i}"] = {"plainParams": "default"}
    for i in range(8): t[f"Macro{i}"] = {"name": "", "plainParams": "default"}
    for r in range(3): t[f"FXRack{r}"] = {"FX": [], "displayName": "", "plainParams": "default"}
    for k in ("presetAuthor", "presetName", "presetDescription"): t[k] = ""
    for i in range(5):                                  # drop sample/noise file references that belong to the source preset
        o = t.get(f"Oscillator{i}", {})
        for kk in list(o):
            if isinstance(o[kk], dict) and "embedded_sfz" in o[kk]: o[kk] = {"plainParams": "default"}
    with open(dst, "wb") as f: f.write(cbor.dumps(t))
    print("skeleton written:", dst, len(cbor.dumps(t)), "bytes")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "shaman_serum", "data", "skeleton.cbor"))
