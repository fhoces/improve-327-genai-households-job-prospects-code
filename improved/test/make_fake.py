"""Made-up gen AI module file and SCE core extract of February 2024, shaped as the bulletin, WP 1197 and the SCE describe them.
Made-up data: never a result. python3 test/make_fake.py <out folder> <seed> <n1> <n2> <n3> <n4> <n5>
n1..n5: planted numbers of completers who gave Q1 answers 1 to 5 (sum 890). Writes core.csv, module.csv and truth.json
(truth computed from the planted counts and the generator's own arrays, not by our code).
The three files in test/ were made with:
  python3 test/make_fake.py test/fake-11 11 519 98 90 61 122
  python3 test/make_fake.py test/fake-22 22 445 120 110 80 135
  python3 test/make_fake.py test/fake-33 33 600 90 70 50 80
No planted count is set to a number the authors printed."""
import json, math, os, sys
import numpy as np, pandas as pd
from scipy import stats

out, seed = sys.argv[1], int(sys.argv[2])
counts = [int(x) for x in sys.argv[3:8]]
N_FEB, N_FIELDED, N_DONE, N_Q0_ONLY = 1129, 1024, 890, 12        # public core Feb 2024; WP 1197 p.4 note 1; made-up quitters
assert sum(counts) == N_DONE
rng = np.random.default_rng(seed)
ids = np.sort(rng.choice(np.arange(75000000, 76000000), N_FEB, replace=False))
core = pd.DataFrame({"date": 202402, "userid": ids, "tenure": rng.integers(1, 13, N_FEB),
                     "weight": np.round(rng.lognormal(-0.25, 0.6, N_FEB), 6)})
fielded = np.sort(rng.choice(ids, N_FIELDED, replace=False))
done = rng.choice(fielded, N_DONE, replace=False)
q1 = rng.permutation(np.repeat([1, 2, 3, 4, 5], counts))
q1_of = dict(zip(done, q1))
status = dict(zip(done, rng.choice(["working", "looking", "neither"], N_DONE, p=[.74, .05, .21])))
q0_only = set(rng.choice(np.setdiff1d(fielded, done), N_Q0_ONLY, replace=False))
rows, vals = [], {k: [] for k in ["Q2_1", "Q2_2", "Q3_1", "Q3_2"]}
for uid in fielded:
    r = {"userid": uid, "date": 202402, "Q0": None, "Q1": None, "Q2_1": None, "Q2_2": None,
         "Q3_1": None, "Q3_2": None, "Q4_1": None, "Q4_2": None}
    if uid in q1_of:
        r["Q0"], r["Q1"] = int(rng.integers(1, 8)), int(q1_of[uid])
        st = status[uid]
        if st == "working":
            r["Q2_1"], r["Q3_1"], r["Q3_2"] = (int(rng.choice([0, 5, 10, 20, 30, 50, 75, 100])) for _ in range(3))
        if st in ("working", "looking"):
            r["Q2_2"] = int(rng.choice([0, 5, 10, 25, 40, 60, 80, 100]))
        for k in vals:
            if r[k] is not None: vals[k].append(r[k])
        r["Q4_1"], r["Q4_2"] = int(rng.integers(1, 8)), int(rng.integers(1, 8))
    elif uid in q0_only:
        r["Q0"] = int(rng.integers(1, 8))
    rows.append(r)
module = pd.DataFrame(rows)
for c in module.columns: module[c] = module[c].astype("Int64")
# core weight of February 2024 differs with use, so a weighted share cannot hide
users = {u for u, a in q1_of.items() if a != 1}
core["weight"] = np.where(core.userid.isin(users), core.weight * 0.6, core.weight * 1.3)
os.makedirs(out, exist_ok=True)
core.to_csv(os.path.join(out, "core.csv"), index=False)
module.to_csv(os.path.join(out, "module.csv"), index=False)

def share(k, n):
    p = k / n; sd = math.sqrt(p * (1 - p) * n / (n - 1)); h = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    return {"n": n, "share": p, "sd": sd, "ci95": [p - h, p + h]}
def avg(v):
    a = np.array(v, float); n = len(a); m = a.sum() / n; sd = math.sqrt(((a - m) ** 2).sum() / (n - 1))
    h = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": m, "sd": sd, "ci95": [m - h, m + h]}
truth = {"used_12m": share(sum(counts[1:]), N_DONE), "monthly_or_more": share(sum(counts[2:]), N_DONE),
         "weekly_or_more": share(sum(counts[3:]), N_DONE)}
for name, col in [("productivity", "Q2_1"), ("new_job", "Q2_2"), ("job_loss", "Q3_1"), ("lower_salary", "Q3_2")]:
    truth[name] = avg(vals[col])
json.dump(truth, open(os.path.join(out, "truth.json"), "w"), indent=1)
print(out, "module rows", len(module), "Q1 blank", int(module.Q1.isna().sum()), "Q0 only", N_Q0_ONLY,
      "Q2_1 answered", len(vals["Q2_1"]), "Q2_2 answered", len(vals["Q2_2"]))
