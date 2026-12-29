"""Main output of BIS Bulletin 86 ('almost half' used gen AI tools in the past 12 months, Graph 1.A) and the four
averages of its Graph 2.A (job prospects).

Our code, written from the bulletin and from the questionnaire in the appendix of WP 1197; never run on the authors' data
(the answers to the gen AI module of the February 2024 Survey of Consumer Expectations are not public).
Adapted from our code for study 3551 (github.com/fhoces/improve-3551-genai-gender-gap-code).
Inputs:
  module.csv  gen AI module: userid, date, Q0, Q1 (use, coded 1 to 5), Q2_1, Q2_2, Q3_1, Q3_2 (chances 0 to 100), ...
  core.csv    SCE core panel (public column names): date, userid, weight; used only when weighted is true.
"""
import json, math
import pandas as pd
from scipy import stats

MODULE_ITEMS = ["Q0", "Q1", "Q2_1", "Q2_2", "Q3_1", "Q3_2", "Q4_1", "Q4_2"]
JOB_ITEMS = {"productivity": "Q2_1", "new_job": "Q2_2", "job_loss": "Q3_1", "lower_salary": "Q3_2"}


def load_settings(path):
    with open(path) as f:
        return {k: v["value"] for k, v in json.load(f).items()}


def sample(module, core, s):
    m = module[module["date"] == s["survey_month"]].copy()
    if m["userid"].duplicated().any():
        raise SystemExit("module file has a respondent twice")
    if s["sample_rule"] == "q1_answered":
        m = m[m["Q1"].notna()]
    elif s["sample_rule"] == "started_module":
        items = [c for c in MODULE_ITEMS if c in m.columns]
        m = m[m[items].notna().any(axis=1)]
        m["Q1"] = m["Q1"].fillna(s["q1_never_code"])
    else:
        raise SystemExit(f"unknown sample_rule {s['sample_rule']}")
    if s["weighted"]:
        w = core.loc[core["date"] == s["survey_month"], ["userid", "weight"]]
        m = m.merge(w, on="userid", how="left", validate="one_to_one")
        if m["weight"].isna().any():
            raise SystemExit(f"{int(m['weight'].isna().sum())} module respondents have no core weight")
    else:
        m["weight"] = 1.0
    return m


def mean_sd(x, w, s):
    n = len(x)
    mean = float((x * w).sum() / w.sum())
    var = float((w * (x - mean) ** 2).sum() / w.sum()) * n / (n - s["sd_ddof"])
    return n, mean, math.sqrt(var)


def interval(n, mean, sd, s):
    if s["ci_method"] == "t":
        h = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
        return mean - h, mean + h
    if s["ci_method"] == "normal":
        h = 1.959963984540054 * sd / math.sqrt(n)
        return mean - h, mean + h
    if s["ci_method"] == "wilson":
        z = 1.959963984540054
        c = (mean + z * z / (2 * n)) / (1 + z * z / n)
        h = z / (1 + z * z / n) * math.sqrt(mean * (1 - mean) / n + z * z / (4 * n * n))
        return c - h, c + h
    raise SystemExit(f"unknown ci_method {s['ci_method']}")


def results(module, core, s):
    m = sample(module, core, s)
    q1 = m["Q1"]
    bad = ~q1.isin([1, 2, 3, 4, 5])
    if bad.any():
        raise SystemExit(f"Q1 has codes other than 1 to 5 in {int(bad.sum())} rows")
    out = {}
    for name, dummy in [("used_12m", q1 != s["q1_never_code"]),
                        ("monthly_or_more", q1 >= s["q1_never_code"] + 2),
                        ("weekly_or_more", q1 >= s["q1_never_code"] + 3)]:
        n, mean, sd = mean_sd(dummy.astype(float), m["weight"], s)
        lo, hi = interval(n, mean, sd, s)
        out[name] = {"n": n, "share": mean, "sd": sd, "ci95": [lo, hi]}
    for name, col in JOB_ITEMS.items():
        x = m[col].astype(float)
        if s["job_items_blank"] == "drop":
            keep = x.notna()
        elif s["job_items_blank"] == "zero":
            keep, x = pd.Series(True, index=x.index), x.fillna(0.0)
        else:
            raise SystemExit(f"unknown job_items_blank {s['job_items_blank']}")
        if ((x[keep] < 0) | (x[keep] > 100)).any():
            raise SystemExit(f"{col} outside 0 to 100")
        n, mean, sd = mean_sd(x[keep], m.loc[keep, "weight"], s)
        lo, hi = interval(n, mean, sd, s)
        out[name] = {"n": n, "mean": mean, "sd": sd, "ci95": [lo, hi]}
    return out
