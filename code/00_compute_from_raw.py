# Python >= 3.9
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 00_compute_from_raw.py
# Purpose : Compute shares and standard errors from the two sources that
#           publish data files instead of finished percentages: Epoch AI /
#           Ipsos (respondent-level) and Census HTOPS (weighted counts)
# Author  : lophoff
# Usage   : python code/00_compute_from_raw.py   (from the repo root)
# Notes   : Input  data/raw/epoch_ipsos/, data/raw/census_htops/
#           Output data/from_raw.csv
#           People who leave a whole question blank count as non-users
#           (D-07 in docs/comparability_decisions.md).
# -------------------------------------------------------------------------

from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

# -------------------------------------------------------------------------
# Paths
# -------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
EPOCH = ROOT / "data" / "raw" / "epoch_ipsos"
HTOPS = ROOT / "data" / "raw" / "census_htops"
OUT = ROOT / "data" / "from_raw.csv"

ROWS = []


def add(wave, series_id, group, level, share, se, n="", no_answer=""):
    """Store one estimate as a rounded output row."""
    ROWS.append({"wave": wave, "series_id": series_id, "subgroup_var": group,
                 "subgroup_level": level, "estimate": round(share, 4),
                 "se": round(se, 5), "n": n,
                 "no_answer": "" if no_answer == "" else round(no_answer, 4)})


# -------------------------------------------------------------------------
# Epoch AI / Ipsos: respondent-level files
# -------------------------------------------------------------------------

GENDER = {"1": "Male", "2": "Female"}
EDUCATION = {"1": "Less than HS", "2": "High school", "3": "Some college",
             "4": "Bachelor+"}
AGE4 = {"1": "18-29", "2": "30-44", "3": "45-59", "4": "60+"}


def read_epoch(wave):
    """Read one wave as text and strip the trailing '.0' some files carry."""
    df = pd.read_csv(EPOCH / f"polling_on_ai_usage_{wave}_2026_microdata.csv",
                     dtype=str, keep_default_na=False)
    return df.apply(lambda s: s.str.strip().str.replace(r"\.0$", "",
                                                        regex=True))


def weighted_share(used, weight):
    """Weighted share and its linearized standard error."""
    y, w = used.astype(float), weight.astype(float)
    share = (w * y).sum() / w.sum()
    se = np.sqrt((w ** 2 * (y - share) ** 2).sum()) / w.sum()
    return share, se


def add_epoch(wave, series_id, used, weight, groups, no_answer=""):
    """Add the overall share and one row per subgroup level."""
    share, se = weighted_share(used, weight)
    add(wave, series_id, "overall", "all", share, se, len(used), no_answer)
    for name, (codes, labels) in groups.items():
        for code, label in labels.items():
            keep = codes == code
            share, se = weighted_share(used[keep], weight[keep])
            add(wave, series_id, name, label, share, se, int(keep.sum()))


#--- March 2026: one question on any use in the past week
mar = read_epoch("mar")
mar_weight = mar["Weights"].astype(float)
tools = mar[[f"BZS1_{i}" for i in range(1, 12)]]
mar_used = (tools == "1").any(axis=1)
mar_blank = mar["BZS1_12"] == "-1"
mar_age = pd.cut(mar["ppage"].astype(int), [17, 29, 44, 59, 200],
                 labels=list("1234")).astype(str)
add_epoch("epoch_2026-03", "epoch_ipsos_pastweek_any", mar_used, mar_weight,
          {"age": (mar_age, AGE4), "gender": (mar["ppgender"], GENDER),
           "education": (mar["ppeducat"], EDUCATION)},
          mar_weight[mar_blank].sum() / mar_weight.sum())

#--- October and November 2026: separate questions on personal and work use
ITEMS = [1, 2, 3, 4, 5, 6, 7, 9]
for month, label, weight_col in (("oct", "epoch_2026-10",
                                  "weight_PID_Vote_CDG"),
                                 ("nov", "epoch_2026-11",
                                  "weight_PID_Vote")):
    df = read_epoch(month)
    weight = df[weight_col].astype(float)
    personal = (df[[f"CDG2_{i}" for i in ITEMS]] == "1").any(axis=1)
    work = (df[[f"CDG4_{i}" for i in ITEMS]] == "1").any(axis=1)
    blank = df["CDG2_10"] == "-1"
    groups = {"age": (df["ppagect4"], AGE4),
              "gender": (df["ppgender"], GENDER),
              "education": (df["ppeducat"], EDUCATION)}
    add_epoch(label, "epoch_ipsos_personal_7d", personal, weight, groups,
              weight[blank].sum() / weight.sum())
    add_epoch(label, "epoch_ipsos_personal_or_work_7d", personal | work,
              weight, groups)
    add_epoch(label, "epoch_ipsos_work_7d", work, weight, {})

# -------------------------------------------------------------------------
# Census HTOPS: tables of weighted counts and their standard errors
# -------------------------------------------------------------------------

LEVELS = {
    "Age": "age", "Sex": "gender", "Race and ethnicity": "race",
    "Education": "education", "Family income": "income",
    "Household income": "income",
}


def read_htops(wave, table):
    """Return {(group, level): [counts]} for one published table."""
    sheet = openpyxl.load_workbook(HTOPS / wave / f"{table}.xlsx",
                                   data_only=True).worksheets[0]
    cells, group = {}, "overall"
    for row in sheet.iter_rows(min_row=8, values_only=True):
        if row[0] is None or row[1] is None:
            group = str(row[0] or group).strip()
            continue
        level = str(row[0]).strip().replace("\u2019", "'")
        key = ("overall", "all") if level == "Total" else (
            LEVELS.get(group), level)
        if key[0] and level != "Did not report":
            cells[key] = [float(x) if isinstance(x, (int, float)) else 0.0
                          for x in row[1:]]
    return cells


def add_htops(wave, series_id, count, error, cols, sign=1, overall_only=False,
              no_answer_col=None):
    """Add shares of all adults for one column or a sum of columns.

    sign=-1 returns 1 minus the summed columns. Errors of summed columns
    are combined as if independent, because no covariance is published.
    The error of a subgroup share also reflects the error of its total.
    """
    for (group, level), values in count.items():
        if overall_only and group != "overall":
            continue
        total, errors = values[0], error[(group, level)]
        part = sum(values[c] for c in cols) / total
        var = sum(errors[c] ** 2 for c in cols) - (part * errors[0]) ** 2
        if var <= 0:
            var = sum(errors[c] ** 2 for c in cols)
        blank = values[no_answer_col] / total if no_answer_col else ""
        add(wave, series_id, group, level, part if sign == 1 else 1 - part,
            np.sqrt(var) / total, "", blank if group == "overall" else "")


PURPOSES = {
    1: "facts", 2: "ideas", 3: "writing", 4: "schoolwork", 5: "creative",
    6: "jobs", 7: "housing", 8: "benefits", 9: "health", 10: "emotional",
    11: "financial",
}

#--- September and November 2026: personal use in the past two months
for wave in ("2609", "2611"):
    use, use_se = read_htops(wave, "si1"), read_htops(wave, "si1_se")
    freq, freq_se = read_htops(wave, "si2"), read_htops(wave, "si2_se")
    name = f"htops_{wave}"
    add_htops(name, "htops_personal_ai_2mo_any", use, use_se, [13, 14],
              sign=-1, no_answer_col=14)
    add_htops(name, "htops_personal_ai_2mo_weekly", freq, freq_se, [1, 2])
    add_htops(name, "htops_personal_ai_2mo_daily", freq, freq_se, [1])
    #--- Finding factual information is the one purpose needed by group
    #    (figure e); the others are kept as overall shares
    for col, purpose in PURPOSES.items():
        add_htops(name, f"htops_personal_ai_2mo_{purpose}", use, use_se,
                  [col], overall_only=purpose != "facts")

#--- June 2025: use by anyone in the household in the past two months
use, use_se = read_htops("2506", "ai1"), read_htops("2506", "ai1_se")
users, users_se = read_htops("2506", "ai2"), read_htops("2506", "ai2_se")
for key, values in use.items():
    total = values[0]
    share = users[key][0] / total
    var = users_se[key][0] ** 2 - (share * use_se[key][0]) ** 2
    var = var if var > 0 else users_se[key][0] ** 2
    add("htops_2506", "htops_household_ai_2mo", *key, share,
        np.sqrt(var) / total, "",
        values[10] / total if key[0] == "overall" else "")
for col, purpose in {1: "search", 2: "schoolwork", 3: "work", 5: "creative",
                     6: "ideas"}.items():
    add_htops("htops_2506", f"htops_household_ai_2mo_{purpose}", use, use_se,
              [col], overall_only=True)

# -------------------------------------------------------------------------
# Write
# -------------------------------------------------------------------------

pd.DataFrame(ROWS).to_csv(OUT, index=False)
print(f"{OUT.name}: {len(ROWS)} rows")
