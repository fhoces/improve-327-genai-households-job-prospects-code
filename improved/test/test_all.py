"""All checks: python3 test/test_all.py   (writes out/checks.txt). Made-up files only; printed values only in the last checks."""
import copy, json, math, os, subprocess, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "code"))
import genai_use as G

S0 = G.load_settings(os.path.join(ROOT, "code", "settings.json"))
lines = []
def check(ok, label, ours, target):
    lines.append(f"{'PASSED' if ok else 'FAILED'}\t{label}\tours={ours}\ttarget={target}")

def flat(r):
    d = {}
    for k, v in r.items():
        for kk, vv in v.items():
            if kk == "ci95": d[k + ".lo"], d[k + ".hi"] = vv
            else: d[k + "." + kk] = vv
    return d
def diff(r, t):
    a, b = flat(r), flat(t)
    return [k for k in b if not (abs(a[k] - b[k]) <= 1e-12 * max(1, abs(b[k])))]

def planted(name, s, mod):
    """Planted errors: each returns (settings, module, patch) so that the wrong step runs inside our code."""
    s = copy.deepcopy(s); mod = mod.copy(); undo = []
    if name == "P1 wrong filter (non-completers kept as non-users)":
        mod["Q1"] = mod["Q1"].fillna(s["q1_never_code"])
    elif name == "P2 wrong classification (used = monthly or more)":
        s["q1_never_code"] = s["q1_never_code"] + 1  # answer 2 then counts as not used
        mod["Q1"] = mod["Q1"].where(mod["Q1"] != 1, 2)
    elif name == "P3 wrong weight (core weight of Feb 2024)":
        s["weighted"] = True
    elif name == "P4 wrong filter (started the module = sample)":
        s["sample_rule"] = "started_module"
    elif name == "P5 wrong aggregation (Graph 2.A blanks as zero)":
        s["job_items_blank"] = "zero"
    elif name == "P6 wrong item filter (Q2.2 over working only)":
        mod.loc[mod["Q2_1"].isna(), "Q2_2"] = pd.NA
    return s, mod

PLANTS = ["P1 wrong filter (non-completers kept as non-users)", "P2 wrong classification (used = monthly or more)",
          "P3 wrong weight (core weight of Feb 2024)", "P4 wrong filter (started the module = sample)",
          "P5 wrong aggregation (Graph 2.A blanks as zero)", "P6 wrong item filter (Q2.2 over working only)"]
# planted counts of Q1 answers 1 to 5 for each seed (none is a number the authors printed); missing files are made again
FAKES = {11: [519, 98, 90, 61, 122], 22: [445, 120, 110, 80, 135], 33: [600, 90, 70, 50, 80]}
for seed, counts in FAKES.items():
    d = os.path.join(HERE, f"fake-{seed}")
    if not os.path.exists(os.path.join(d, "truth.json")):
        subprocess.run([sys.executable, os.path.join(HERE, "make_fake.py"), d, str(seed)] + [str(c) for c in counts], check=True, capture_output=True)
    mod, core = pd.read_csv(os.path.join(d, "module.csv")), pd.read_csv(os.path.join(d, "core.csv"))
    t = json.load(open(os.path.join(d, "truth.json")))
    r = G.results(mod, core, S0)
    bad = diff(r, t)
    check(not bad, f"seed {seed}: all shares, means, ns, sds and intervals equal the planted ones",
          f"used {r['used_12m']['share']:.6f} n {r['used_12m']['n']}; job means {r['productivity']['mean']:.4f}/{r['new_job']['mean']:.4f}/{r['job_loss']['mean']:.4f}/{r['lower_salary']['mean']:.4f}" + (f" differ: {bad}" if bad else ""),
          f"used {t['used_12m']['share']:.6f} n {t['used_12m']['n']}; job means {t['productivity']['mean']:.4f}/{t['new_job']['mean']:.4f}/{t['job_loss']['mean']:.4f}/{t['lower_salary']['mean']:.4f}")
    for p in PLANTS:
        s, m2 = planted(p, S0, mod)
        bad = diff(G.results(m2, core, s), t)
        check(bool(bad), f"seed {seed} {p} must differ", ",".join(bad[:6]) or "no difference", "a difference")

# the command stops on a missing input
pr = subprocess.run([sys.executable, os.path.join(ROOT, "code", "run_all.py"), os.path.join(HERE, "no-such-folder")], capture_output=True, text=True)
check(pr.returncode != 0 and "STOP: input module.csv is missing" in pr.stderr, "missing input stops with a message", pr.stderr.strip(), "STOP: input module.csv is missing ...")

# printed values only (WP 1197 Table A1): the printed sd fits a 0/1 mean of .437 on 890
for p_, sd_ in [(0.437, 0.496), (0.154, 0.361)]:
    lo = math.sqrt((p_ - .0005) * (1 - p_ + .0005) * 890 / 889); hi = math.sqrt((p_ + .0005) * (1 - p_ - .0005) * 890 / 889)
    a, b = sorted([lo, hi])
    check(round(a, 3) <= sd_ <= round(b, 3) + 0.0005, f"printed sd {sd_} fits sqrt(p(1-p)) of printed share {p_} on 890 (a 0/1 mean; this does not tell weighted from unweighted)", f"{a:.4f} to {b:.4f}", sd_)
open(os.path.join(ROOT, "out", "checks.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
print("FAILED" if any(l.startswith("FAILED") for l in lines) else "ALL PASSED")
