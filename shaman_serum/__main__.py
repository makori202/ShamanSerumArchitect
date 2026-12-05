import argparse, os, sys, json
from . import bass, container

def default_out():
    home = os.path.expanduser("~")
    root = os.path.join(home, "Documents", "Xfer", "Serum 2 Presets", "Presets")
    return os.path.join(root, "User", "Shaman_Architect") if os.path.isdir(root) else os.path.join(os.getcwd(), "Shaman_Architect_Presets")

def safe(n): return "".join(c for c in n if c.isalnum() or c in " -_=.").strip()

def main(argv=None):
    ap = argparse.ArgumentParser(prog="shaman_serum", description="SHAMAN SERUM ARCHITECT - native Serum 2 preset generator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bass"); b.add_argument("--style", default="goa_roll", choices=sorted(bass.STYLES)); b.add_argument("--count", type=int, default=4)
    b.add_argument("--seed", type=int, default=1); b.add_argument("--variation", type=float, default=0.10); b.add_argument("--out", default=None)
    sub.add_parser("list")
    c = sub.add_parser("calibrate"); c.add_argument("--out", default=None)
    i = sub.add_parser("inspect"); i.add_argument("file")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        for k, v in bass.STYLES.items(): print(f"{k:12s} {v['label']}")
    elif a.cmd == "bass":
        out = a.out or default_out(); os.makedirs(out, exist_ok=True)
        for n in range(a.count):
            name = f"BASS {bass.STYLES[a.style]['label']} {a.seed + n}"
            path = os.path.join(out, safe(name) + ".SerumPreset"); bass.build(a.style, name, a.seed + n, a.variation).to_file(path); print(path)
    elif a.cmd == "calibrate":
        out = a.out or os.path.join(default_out(), "_calibration"); os.makedirs(out, exist_ok=True)
        for p in bass.calibration_pack(): path = os.path.join(out, safe(p.name) + ".SerumPreset"); p.to_file(path); print(path)
    elif a.cmd == "inspect":
        meta, tree, _ = container.read(a.file); print(json.dumps(meta, indent=1))
        for k in ("Oscillator0", "Oscillator4", "VoiceFilter0", "Env0", "Env1", "Global0"):
            print(k, json.dumps(tree[k].get("plainParams"), default=str))
if __name__ == "__main__": main()
