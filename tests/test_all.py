import json, os, sys, tempfile, unittest, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shaman_serum import bass, container, cbor, engine

RANGES = json.load(open(os.path.join(engine.DATA, "param_ranges.json")))

def plain_values(tree):
    """yield (family, param, value) for every explicit plainParams entry we can address"""
    import re
    for k, v in tree.items():
        if not isinstance(v, dict): continue
        fam = re.sub(r"\d+$", "", k)
        pp = v.get("plainParams")
        if isinstance(pp, dict):
            for a, b in pp.items(): yield fam, a, b
        for sub, sv in v.items():
            if isinstance(sv, dict) and isinstance(sv.get("plainParams"), dict) and fam == "Oscillator":
                for a, b in sv["plainParams"].items(): yield re.sub(r"\d+$", "", sub), a, b
        for fx in (v.get("FX") or []):
            for kk, vv in fx.items():
                if kk.startswith("FX") and isinstance(vv, dict) and isinstance(vv.get("plainParams"), dict):
                    for a, b in vv["plainParams"].items(): yield kk, a, b

class T(unittest.TestCase):
    def test_cbor_roundtrip_preserves_types(self):
        t = {"a": 1.5, "b": cbor.F32(0.25), "c": [1, 2, {"x": "y"}], "d": True, "e": None, "n": -7}
        self.assertEqual(cbor.dumps(cbor.loads(cbor.dumps(t))), cbor.dumps(t))

    def test_container_roundtrip(self):
        p = bass.build("goa_roll", "T", 1)
        meta = {"presetName": "T"}
        data = container.dumps(meta, p.t)
        m2, t2, flag = container.loads(data)
        self.assertEqual(flag, 2); self.assertEqual(cbor.dumps(t2), cbor.dumps(p.t))

    def test_real_presets_roundtrip_if_available(self):
        d = os.environ.get("SERUM_PRESETS_DIR")
        if not d: self.skipTest("set SERUM_PRESETS_DIR to a folder of your own .SerumPreset files")
        files = glob.glob(os.path.join(d, "**", "*.SerumPreset"), recursive=True)[:200]
        self.assertTrue(files)
        for f in files:
            m, t, _ = container.read(f)
            self.assertEqual(cbor.dumps(cbor.loads(cbor.dumps(t))), cbor.dumps(t))

    def test_all_styles_only_use_known_parameters_in_observed_ranges(self):
        for style in bass.STYLES:
            for seed in range(1, 9):
                p = bass.build(style, "t", seed, 0.15)
                for fam, a, v in plain_values(p.t):
                    key = f"{fam}.{a}"
                    if isinstance(v, str):
                        self.assertIn(v, RANGES["enums"].get(key, []), key)
                    else:
                        self.assertIn(key, RANGES["numeric"], f"unknown parameter {key}")
                        lo, hi = RANGES["numeric"][key]
                        self.assertTrue(lo - 1e-9 <= v <= hi + 1e-9 or key.startswith("Env.kParamCurve"), f"{style}/{seed} {key}={v} outside observed {lo}..{hi}")

    def test_modulation_slots_are_well_formed(self):
        p = bass.build("goa_roll", "t", 1)
        used = [p.t[f"ModSlot{i}"] for i in range(64) if p.t[f"ModSlot{i}"].get("destModuleTypeString")]
        self.assertEqual(len(used), 3)
        self.assertEqual(used[0]["source"], [3, 0]); self.assertEqual(used[0]["destModuleParamName"], "kParamFreq")
        self.assertTrue(0 < used[0]["plainParams"]["kParamAmount"] <= 100)

    def test_skeleton_has_no_foreign_content(self):
        s = json.dumps(cbor.loads(open(os.path.join(engine.DATA, "skeleton.cbor"), "rb").read()), default=str)
        for bad in ("Maunz", "Organica", "Deepcut", "Xfer Records Presets", "sfz"): self.assertNotIn(bad, s)

    def test_variation_zero_is_deterministic_and_seeds_differ(self):
        def body(x): t = dict(x.t); t["presetDescription"] = ""; return cbor.dumps(t)
        a = bass.build("fullon", "t", 1, 0.0); b = bass.build("fullon", "t", 2, 0.0); c = bass.build("fullon", "t", 1, 0.2); d = bass.build("fullon", "t", 2, 0.2)
        self.assertEqual(body(a), body(b)); self.assertNotEqual(body(c), body(d))

    def test_unit_helpers(self):
        self.assertAlmostEqual(engine.norm_to_hz(engine.hz_to_norm(100)), 100, places=6)
        self.assertAlmostEqual(engine.oct_to_amount(engine.OCT_FULL), 100.0)

    def test_calibration_pack_builds(self):
        pack = bass.calibration_pack(); self.assertEqual(len(pack), 12)
        with tempfile.TemporaryDirectory() as d:
            for p in pack: p.to_file(os.path.join(d, p.name + ".SerumPreset"))
            self.assertEqual(len(os.listdir(d)), 12)

if __name__ == "__main__": unittest.main()
