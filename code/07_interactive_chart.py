# Python >= 3.9
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 07_interactive_chart.py
# Purpose : Put every US survey figure on AI use on one time axis, in a
#           self-contained web page (color = kind of use, shape = sample
#           type, details on hover or tap)
# Author  : lophoff
# Usage   : python code/07_interactive_chart.py   (from the repo root)
#           python code/07_interactive_chart.py --estimates other.csv
# Notes   : Input  data/estimates.csv    published figures, one per row
#                  code/utils/interactive_chart.html   page template
#           Output interactive/index.html
#           Kind of use, type of number and intervals are read from the
#           columns category, value_type, ci_lo, ci_hi and ci_source. A row
#           without an interval is drawn without an error bar.
#           Lines join only waves of one question asked again of the same
#           people (docs/comparability_decisions.md, D-e1), and the page
#           draws one only when a reader picks that question.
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


def share_of(row):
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


#--- Who was asked
# Every population text in the estimates file, by group (D-e7). The page
# prints the full text next to the group. A text that is not listed here goes
# under "other" and is named in the coverage report, so that no group is
# guessed. Results for an age group within a survey of adults are subgroups
# (subgroup_var), not surveys of that group.
WHO = {
    "adults": [
        "US adults", "US adults 18+", "US adult residents",
        "US adult citizens 18+", "US adult citizens, YouGov opt-in panel",
        "US adult citizens, YouGov opt-in panel (random part of the sample)",
        "US adults (YouGov)",
        "US adults (YouGov, African American oversample)",
        "US adults 18+ (English-speaking)", "US adults 18+ (English-only)",
        "US adults 18+ (KnowledgePanel)", "US adults 18+ (online)",
        "US adults 18+ (online sample, MRP estimates)",
        "US adults 18+ (SCE respondents, reweighted to individuals)",
        "US adults 18+, asked about anyone in the household",
        "US adults 18-64", "US adults 18-49",
        "US adults online (YouGov quotas)",
        "US adults who use generative AI", "US internet adults",
        "US internet-using adults 18+", "online population 18+",
        "adults 15+", "SCE respondents (US household heads)",
        "adults (online research panels, quota-representative on gender, "
        "age, region)",
        "adults 18+ (US: probability KnowledgePanel; elsewhere Ipsos opt-in "
        "online panels/river sample, weighted; in lower-internet-penetration "
        "countries these reflect a more urban/online population)",
    ],
    "voters": [
        "US registered voters", "US registered voters, 2024 electorate",
        "US registered voters, likely electorate", "US likely voters",
        "likely voters 2026", "US voters (voted or planned to vote in 2026)",
        "US adults, weighted to registered voters",
    ],
    "workers": [
        "US workers", "US workers 18+", "Employed US adults",
        "employed US adults", "Employed US adults 18+",
        "US employed adults 18+", "Employed US adults 18-64",
        "employed US adults 18-64", "employed US adults 18-75",
        "Employed US adults (one job or a primary job)",
        "US adult citizens 18+, employed full or part time",
        "employed US adult citizens (full-time or part-time), YouGov opt-in "
        "panel",
        "US employees 18+ (full- or part-time)",
        "US employees, predominantly office workers",
        "US likely voters who are employed", "US consumers, employed",
    ],
    "teens": [
        "US teens 13-17", "US children 9-17",
        "US middle and high school students",
    ],
    "youth": [
        "US youths 12-21", "US youths 13-24", "US ages 14-22",
        "US youths 12-21 (English-speaking, with internet access)",
        "US Gen Z ages 13-28", "US Gen Z ages 14-29",
    ],
    "young": ["US young adults 18-24", "US adults 18-30"],
    "older": ["US adults 50+", "US adults 50+ (50-97)"],
    "other": [
        #--- Children or teens and adults in one figure
        "US ages 13+", "US population 12+",
        #--- Limited by something other than age, work or voting
        "US Black adults", "US LGBTQ+ young people 13-24",
        "US college students 18+ at 107 participating colleges and "
        "universities",
        "US chatbot users on Prolific (not nationally representative)",
        #--- Not clear who the text covers
        "US consumers", "US consumers (panel)", "Americans (YouGov online)",
        "Americans, national online survey",
        "US adults (note in the topline says weights are for registered "
        "voters)",
    ],
}
WHO_OF = {text: group for group, texts in WHO.items() for text in texts}


def who_was_asked(row):
    """Group a survey's population; questions put to workers are workers."""
    if row["base"] == "workers":
        return "workers"
    return WHO_OF.get(row["population"], "other")


# -------------------------------------------------------------------------
# The same question asked again
# -------------------------------------------------------------------------

#--- Edits that leave a question the same: lead-ins, word order, "AI"
# Applied to the lower-case wording before two waves are compared.
MINOR_EDITS = [
    (r"artificial intelligence \(ai\)", "ai"),
    (r"at all the past month", "at all in the past month"),
    (r"(have you used) for personal use (in the past 7 days)",
     r"\1 \2 for personal use"),
    (r"you said you have used a generative ai chatbot \(e\.g\. chatgpt\) or "
     r"tool for getting information or social interaction in the last "
     r"week\.\.\. ", ""),
    (r"^\[please indicate whether that applies or does not apply to you "
     r"personally:\] ", ""),
    (r"^now, for each of the following, please \(tell me/indicate\) whether "
     r"that applies or does not apply to you personally\. ", ""),
]

#--- Texts that name the same people
SAME_PEOPLE = {
    "US adults 18+": "US adults",
    "US adult citizens, YouGov opt-in panel": "US adult citizens 18+",
    "US adult citizens, YouGov opt-in panel (random part of the sample)":
        "US adult citizens 18+",
    "employed US adult citizens (full-time or part-time), YouGov opt-in "
    "panel": "US adult citizens 18+, employed full or part time",
    #--- The same birth years, one year later
    "US Gen Z ages 14-29": "US Gen Z ages 13-28",
}

#--- Changes that the wording column does not show, from the notes column
CHANGED = {
    "us_169": "use counted per service instead of overall",
    "us_758": "each person saw 15 of 23 items",
    "us_839": "each person saw 15 of 23 items",
}

#--- Printed wording that is assumed, not confirmed, for this wave
ASSUMED = {"us_068"}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def question_key(row):
    """Name of one repeated figure, stable enough to use in a link.

    One series, base, frequency, period, type of number and subgroup.
    """
    parts = [row["series_id"], frequency(row)]
    if row["base"] != "all":
        parts.append(slug(row["base"]))
    parts.append(slug(re.sub(r"\(.*?\)", "", row["recall"])))
    if row["value_type"] != "use":
        parts.append(slug(row["value_type"]))
    if row["subgroup_var"] != "overall":
        parts.append(f"{row['subgroup_var']}-{slug(row['subgroup_level'])}")
    return ".".join(part for part in parts if part)


def wording(row):
    """Comparable wording, and whether the source prints it for this wave.

    A wave whose wording is not printed returns "".
    """
    text = " ".join(row["question_wording"].lower().split())
    printed = not (text.startswith("[paraphrase]") or "not checked]" in text
                   or row["row_id"] in ASSUMED)
    text = re.sub(r" ?\[[^\]]*not checked\]", "", text)
    if text in ("", "not printed"):
        return "", False
    for pattern, replacement in MINOR_EDITS:
        text = re.sub(pattern, replacement, text)
    return text, printed


def repeated_questions(rows):
    """Find the figures that were asked again, and which waves may be joined.

    Returns a list of questions. "lines" holds one list of row ids per
    version of the question, in date order; waves in different versions are
    never joined. "changed" says what differs between versions.
    """
    waves = {}
    for r in rows:
        if r["plot_date"] and r["series_id"]:
            waves.setdefault(question_key(r), []).append(r)

    out = []
    for key, asked in sorted(waves.items()):
        if len({r["plot_date"] for r in asked}) < 2:
            continue
        asked.sort(key=lambda r: (r["plot_date"], r["field_start"],
                                  r["row_id"]))
        texts = {wording(r)[0] for r in asked} - {""}
        aspects = {
            #--- An unprinted wording is matched only to a single known one
            "wording": lambda r: wording(r)[0] or (
                min(texts) if len(texts) == 1 else ""),
            "people asked": lambda r: SAME_PEOPLE.get(r["population"],
                                                      r["population"]),
            "type of sample": lambda r: r["sample_type"],
            "way of asking": lambda r: CHANGED.get(r["row_id"], ""),
        }
        versions = {}
        for r in asked:
            version = tuple(value(r) for value in aspects.values())
            versions.setdefault(version, []).append(r)
        out.append({
            "key": key,
            "waves": asked,
            "lines": [group for group in versions.values()
                      if len({r["plot_date"] for r in group}) > 1],
            "changed": [name for i, name in enumerate(aspects)
                        if len({version[i] for version in versions}) > 1],
        })
    return out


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

    questions = repeated_questions(rows)
    question_of = {r["row_id"]: i for i, question in enumerate(questions)
                   for r in question["waves"]}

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
            "a": share_of(r), "m": who_was_asked(r),
            "rq": question_of.get(r["row_id"]),
            "wp": int(wording(r)[1]),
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
    repeated = [{"key": q["key"], "changed": q["changed"],
                 "waves": [r["row_id"] for r in q["waves"]],
                 "lines": [[r["row_id"] for r in line] for line in q["lines"]]}
                for q in questions]
    return {"kinds": KINDS, "texts": texts, "rows": out, "repeated": repeated}


def main():
    ap = argparse.ArgumentParser(
        description="Build the interactive chart of all US survey figures.")
    ap.add_argument("--estimates", type=Path,
                    default=ROOT / "data" / "estimates.csv")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "interactive" / "index.html")
    args = ap.parse_args()

    data = build(load(args.estimates))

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
                      ("share of", "a"), ("who was asked", "m"),
                      ("sample", "s")]:
        tally = Counter(KINDS[r[key]] if key == "k" else r[key] for r in rows)
        print(f"  {name}: {dict(tally.most_common())}")

    #--- Lines
    overall = {r["id"] for r in rows if not r["g"]}
    for name, some in [("overall", True), ("subgroup", False)]:
        asked = [q for q in data["repeated"]
                 if (q["waves"][0] in overall) == some]
        lines = [q for q in asked if q["lines"]]
        print(f"  {name} figures asked again: {len(asked)}, with a line: "
              f"{len(lines)}, with three or more dates on it: "
              f"{sum(any(len(x) > 2 for x in q['lines']) for q in lines)}")

    #--- Populations to add to WHO
    unknown = sorted({data["texts"][r["pop"]] for r in rows}
                     - {" ".join(text.split()) for text in WHO_OF})
    for text in unknown:
        print(f"  no group for population, shown under other: {text}")


if __name__ == "__main__":
    main()
