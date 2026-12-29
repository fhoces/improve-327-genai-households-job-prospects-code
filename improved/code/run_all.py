"""One command: python3 code/run_all.py <inputs folder> [--out <folder>] [--settings <file>]
The inputs folder must hold module.csv (and core.csv when weighted is true); see genai_use.py."""
import argparse, json, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genai_use import load_settings, results

here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("inputs")
ap.add_argument("--out", default=os.path.join(here, "..", "out"))
ap.add_argument("--settings", default=os.path.join(here, "settings.json"))
a = ap.parse_args()
s = load_settings(a.settings)
need = ["module.csv"] + (["core.csv"] if s["weighted"] else [])
for f in need:
    if not os.path.exists(os.path.join(a.inputs, f)):
        sys.exit(f"STOP: input {f} is missing in the inputs folder")
module = pd.read_csv(os.path.join(a.inputs, "module.csv"))
core = pd.read_csv(os.path.join(a.inputs, "core.csv")) if s["weighted"] else None
r = results(module, core, s)
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "results.json"), "w") as f:
    json.dump(r, f, indent=1)
u = r["used_12m"]
print(f"used gen AI in the past 12 months: n={u['n']}  share={100*u['share']:.2f}%  95% CI {100*u['ci95'][0]:.2f} to {100*u['ci95'][1]:.2f}")
print(f"at least monthly {100*r['monthly_or_more']['share']:.2f}%   at least weekly {100*r['weekly_or_more']['share']:.2f}%")
for k in ["productivity", "new_job", "job_loss", "lower_salary"]:
    print(f"Graph 2.A {k:13s} n={r[k]['n']}  mean={r[k]['mean']:.2f}")
