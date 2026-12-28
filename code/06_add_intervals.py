# Python >= 3.9
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 06_add_intervals.py
# Purpose : Fill ci_lo, ci_hi and ci_source in data/estimates.csv from the
#           standard error, margin of error or sample size of each row
# Author  : lophoff
# Usage   : python code/06_add_intervals.py   (from the repo root)
# Notes   : Input and output: data/estimates.csv
#           Rows whose ci_source starts with "printed" hold an interval
#           copied from the source and are left alone.
#           Order of preference: standard error, margin of error, n.
#           Rows with none of the three get no interval. See D-08 in
#           docs/comparability_decisions.md.
# -------------------------------------------------------------------------

from math import sqrt
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "data" / "estimates.csv"
Z = 1.959964


def wilson(p, n):
    """95% Wilson score interval for a share p from n independent answers."""
    denom = 1 + Z ** 2 / n
    center = (p + Z ** 2 / (2 * n)) / denom
    half = Z * sqrt(p * (1 - p) / n + Z ** 2 / (4 * n ** 2)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def interval(row):
    """Return (ci_lo, ci_hi, ci_source) as text for one row."""
    if row["ci_source"].startswith("printed"):
        return row["ci_lo"], row["ci_hi"], row["ci_source"]
    p = float(row["estimate"])
    n = float(row["n"]) if row["n"] else None
    if row["se"]:
        se = float(row["se"])
        lo, hi = max(0.0, p - Z * se), min(1.0, p + Z * se)
        source = "95% interval from the standard error"
        if row["se_note"]:
            source += f" ({row['se_note']})"
    elif row["moe"]:
        #--- The margin is for a share of 50%; turn it into an effective n
        n_eff = 0.25 * (Z / (float(row["moe"]) / 100)) ** 2
        n_eff = min(n_eff, n) if n else n_eff
        lo, hi = wilson(p, n_eff)
        source = ("95% interval from the published margin of error, +/-"
                  f"{row['moe']} points at 50%")
    elif n:
        lo, hi = wilson(p, n)
        source = ("95% interval from the sample size, as if a simple random "
                  "sample; too narrow for weighted or opt-in samples")
    else:
        return "", "", ""
    return f"{lo:.4f}", f"{hi:.4f}", source


est = pd.read_csv(PATH, dtype=str, keep_default_na=False)
est[["ci_lo", "ci_hi", "ci_source"]] = [interval(r)
                                        for r in est.to_dict("records")]
est.to_csv(PATH, index=False)
print(f"{(est['ci_lo'] != '').sum()} of {len(est)} rows have an interval")
