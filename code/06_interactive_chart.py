# Python >= 3.9
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 06_interactive_chart.py
# Purpose : Put every US survey figure on AI use on one time axis, in a
#           self-contained web page (color = kind of use, shape = sample
#           type, details on hover or tap)
# Author  : lophoff
# Usage   : python code/06_interactive_chart.py   (from the repo root)
#           python code/06_interactive_chart.py --estimates other.csv
# Notes   : Input  data/estimates.csv    published figures, one per row
#                  code/utils/interactive_chart.html   page template
#           Output interactive/index.html
#           Kind of use, type of number and intervals are read from the
#           columns category, value_type, ci_lo, ci_hi and ci_source. A row
#           without an interval is drawn without an error bar.
#           No points are joined by lines: neighbors are usually different
#           questions (docs/comparability_decisions.md, D-a1).
# -------------------------------------------------------------------------

import argparse
import calendar
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "code" / "utils" / "interactive_chart.html"

# -------------------------------------------------------------------------
# Kind of use
# -------------------------------------------------------------------------

KINDS = ["general use", "work", "personal", "news", "politics", "election",
         "therapy or companionship", "health", "learning", "entertainment",
         "information search", "shopping", "other"]

#--- Type of number
# Most figures are the share who use AI (for something). The other types
# would mislead if read that way, so the page marks and filters them.
TYPES = {"use": "use", "non-use": "never", "single category": "single",
         "contact or comparison": "contact", "plans": "plans",
         "household use": "household", "superseded": "old"}

# -------------------------------------------------------------------------
# How often, and who was asked
# -------------------------------------------------------------------------

#--- Frequency threshold
# "any" pools ever, past-year and any-frequency items; the page prints each
# item's own reference period next to its value.
def frequency(row):
    recall, measure = row["recall"].lower(), row["measure"]
    if measure == "daily_use":
        return "daily"
    if measure == "weekly_use":
        return "weekly"
    if row["value_type"] == "single category":
        return "other"
    if re.match(r"(any|ever|currently|current|uses|frequency)\b", recall):
        return "any"
    if re.search(r"daily|every day|once a day|several times a day|constantly|"
                 r"most days|6-7 days", recall):
        if "every day or a few" not in recall:
            return "daily"
    if re.search(r"week(?!s after)|7 days", recall):
        return "weekly"
    if re.search(r"past month|last month|28 days|30 days|times a month",
                 recall):
        return "monthly"
    if re.search(r"often|sometimes|regular|not printed|at least some|"
                 r"every few months|monthly|once or twice", recall):
        return "other"
    return "any"


def asked_of(row):
    base = row["base"].lower()
    who = f"{base} {row['population'].lower()}"
    if "users" in base or "who use generative ai" in who:
        return "users"
    if base.startswith("other") and "heard" in base:
        return "other"
    if base == "workers" or re.search(r"\bemploy|\bworkers\b", who):
        return "workers"
    if base == "all":
        return "all"
    return "other"


# -------------------------------------------------------------------------
# Uncertainty, dates, links
# -------------------------------------------------------------------------


def interval(row):
    """Published or computed 95% interval; None when none is recorded."""
    if not (row["ci_lo"] and row["ci_hi"]):
        return None
    lo, hi = float(row["ci_lo"]), float(row["ci_hi"])
    if not 0 <= lo <= row["p"] <= hi <= 1:
        raise ValueError(f"{row['row_id']}: interval {lo}-{hi} does not "
                         f"contain {row['p']}")
    return lo, hi


def interval_source(row):
    """Where the interval comes from, with the pollster's note on its margin."""
    source = row["ci_source"]
    if row["moe_note"] and "margin of error" in source:
        source += f". On the margin: {row['moe_note']}"
    return source


def pretty_date(text):
    """'2026-10-09' -> '9 Oct 2026'; month- and year-only dates are kept."""
    parts = text.split("-")
    if len(parts) == 1:
        return text
    month = calendar.month_abbr[int(parts[1])]
    if len(parts) == 2:
        return f"{month} {parts[0]}"
    return f"{int(parts[2])} {month} {parts[0]}"


def when(row):
    start, end = row["field_start"], row["field_end"]
    if start and end and start != end:
        return f"{pretty_date(start)} to {pretty_date(end)}"
    if start or end:
        return pretty_date(end or start) + ("" if end else " (start)")
    if row["pub_date"]:
        return f"Not printed; published {pretty_date(row['pub_date'])}"
    return "Not printed"


def as_share(text):
    """'0.0087' -> '0.87%'; anything that is not a number is kept."""
    try:
        return f"{100 * float(text):.3g}%"
    except ValueError:
        return text


def https_only(url):
    """Return the address if it is a plain https link, else ''."""
    parts = urlsplit(url.strip())
    ok = parts.scheme == "https" and parts.hostname and "@" not in parts.netloc
    return url.strip() if ok else ""


# -------------------------------------------------------------------------
# Load
# -------------------------------------------------------------------------


def load(path):
    est = pd.read_csv(path, dtype=str, keep_default_na=False)
    est = est[est["country"] == "USA"].copy()
    if est["row_id"].duplicated().any():
        raise ValueError("duplicate row_id in the estimates file")
    est["p"] = est["estimate"].astype(float)
    if not est["p"].between(0, 1).all():
        raise ValueError("estimates must be shares between 0 and 1")
    for column, allowed in [("category", KINDS), ("value_type", TYPES)]:
        unknown = est[~est[column].isin(allowed)]
        if len(unknown):
            raise ValueError(f"unknown {column}: "
                             f"{dict(zip(unknown['row_id'], unknown[column]))}")
    return est.to_dict("records")


# -------------------------------------------------------------------------
# Build
# -------------------------------------------------------------------------


def build(rows):
    #--- Long strings repeat across rows, so each is stored once
    texts, index = [], {}

    def intern(text):
        text = " ".join(text.split())
        if text not in index:
            index[text] = len(texts)
            texts.append(text)
        return index[text]

    out = []
    for r in sorted(rows, key=lambda r: (r["plot_date"], r["row_id"])):
        ci = interval(r)
        overall = r["subgroup_var"] == "overall"
        out.append({
            "id": r["row_id"], "d": r["plot_date"], "ds": r["plot_date_source"],
            "p": round(r["p"], 5),
            "lo": round(ci[0], 5) if ci else None,
            "hi": round(ci[1], 5) if ci else None,
            "cs": intern(interval_source(r)),
            "n": int(r["n"]) if r["n"] else None,
            "k": KINDS.index(r["category"]), "f": frequency(r), "t": TYPES[r["value_type"]],
            "a": asked_of(r),
            "s": {"prob": "prob", "opt-in": "optin",
                  "mixed": "mixed"}.get(r["sample_type"], "none"),
            "g": "" if overall else r["subgroup_var"],
            "gl": "" if overall else intern(r["subgroup_level"]),
            "o": intern(r["org"]), "sv": intern(r["survey"]),
            "q": intern(r["question_wording"]), "r": intern(r["recall"]),
            "tl": intern(r["tool_scope"]), "pop": intern(r["population"]),
            "b": intern(r["base"]), "w": intern(when(r)),
            "u": intern(https_only(r["source_url"])),
            "nt": intern(r["notes"]), "h": intern(r["derivation"]),
            "na": intern(as_share(r["no_answer"])),
            "v": int("to_verify" not in r["status"]),
        })
    return {"kinds": KINDS, "texts": texts, "rows": out}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--estimates", type=Path,
                    default=ROOT / "data" / "estimates.csv")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "interactive" / "index.html")
    ap.add_argument("--draft-note", default="",
                    help="one line shown at the top of a draft page")
    args = ap.parse_args()

    data = build(load(args.estimates))
    data["draft"] = args.draft_note

    #--- "<" is escaped so that no text can close the script element
    blob = json.dumps(data, ensure_ascii=True, separators=(",", ":"))
    blob = blob.replace("<", "\\u003c").replace(">", "\\u003e")
    page = TEMPLATE.read_text(encoding="utf-8")
    if page.count("__DATA__") != 1:
        raise ValueError("the template must hold __DATA__ exactly once")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(page.replace("__DATA__", blob), encoding="utf-8")

    #--- Coverage report
    rows = data["rows"]
    print(f"{len(rows)} US rows -> "
          f"{args.out} ({args.out.stat().st_size / 1e3:.0f} kB)")
    print(f"  with an interval: {sum(r['lo'] is not None for r in rows)}")
    print(f"  without a date (table only): {sum(not r['d'] for r in rows)}")
    for name, key in [("kind", "k"), ("frequency", "f"), ("type", "t"),
                      ("asked of", "a"), ("sample", "s")]:
        tally = Counter(KINDS[r[key]] if key == "k" else r[key] for r in rows)
        print(f"  {name}: {dict(tally.most_common())}")


if __name__ == "__main__":
    main()
