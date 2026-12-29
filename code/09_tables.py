# Python >= 3.9
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 09_tables.py
# Purpose : Write the tables on trends by kind of use, on use by group, and
#           on the surveys behind both, as .tex and .csv
# Author  : lophoff
# Usage   : python code/09_tables.py   (from the repo root)
# Notes   : Input  data/estimates.csv, data/plot_e_use_by_group.csv
#           Output out/tables/tab_use_trends.{tex,csv}
#                  out/tables/tab_use_by_group.{tex,csv}
#                  out/tables/tab_survey_sources.{tex,csv}
#           The .tex files need array, booktabs, graphicx, hyperref,
#           longtable, makecell and pdflscape. Selection rules: D-t1 to D-t3
#           in docs/comparability_decisions.md.
# -------------------------------------------------------------------------

from math import sqrt
from pathlib import Path

import pandas as pd

# -------------------------------------------------------------------------
# Paths
# -------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

EST = pd.read_csv(ROOT / "data" / "estimates.csv", dtype=str,
                  keep_default_na=False).set_index("row_id", drop=False)
BY_GROUP = pd.read_csv(ROOT / "data" / "plot_e_use_by_group.csv", dtype=str,
                       keep_default_na=False)
Z = 1.959964

# -------------------------------------------------------------------------
# Formatting
# -------------------------------------------------------------------------

LATEX = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
         "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
         "~": r"\textasciitilde{}", "\u2026": r"\ldots{}", "\u2013": "--",
         "\u2014": "---", "\u2018": "`", "\u2019": "'", "\u201c": "``",
         "\u201d": "''"}


def tex(text):
    """Escape plain text for LaTeX."""
    out = "".join(LATEX.get(char, char) for char in text)
    if not out.isascii():
        raise ValueError(f"no LaTeX form for a character in: {text}")
    #--- Turn straight double quotes into paired ones
    parts = out.split('"')
    return parts[0] + "".join(("``" if i % 2 else "''") + part
                              for i, part in enumerate(parts[1:], start=1))


def percent(value):
    """0.6054 -> '61'; halves are rounded up."""
    return str(int(100 * float(value) + 0.5 + 1e-9))


def share(row):
    """'61 (58--63)', or '61' where there is no interval."""
    text = percent(row["estimate"])
    if row["ci_lo"]:
        text += f" ({percent(row['ci_lo'])}--{percent(row['ci_hi'])})"
    return text


def standard_error(row):
    """Half the width of the interval over 1.96; None without an interval."""
    if not row["ci_lo"]:
        return None
    return (float(row["ci_hi"]) - float(row["ci_lo"])) / 2 / Z


def difference(high, low):
    """Difference in points between two independent shares, with interval."""
    diff = 100 * (float(high["estimate"]) - float(low["estimate"]))
    errors = standard_error(high), standard_error(low)
    if None in errors:
        return diff, None, None
    half = 100 * Z * sqrt(errors[0] ** 2 + errors[1] ** 2)
    return diff, diff - half, diff + half


def signed(value):
    """12.4 -> '+12'; -0.3 -> '0'."""
    rounded = int(abs(value) + 0.5 + 1e-9)
    if rounded == 0:
        return "0"
    return ("+" if value > 0 else "$-$") + str(rounded)


def points(diff, lo, hi):
    """Difference as text, '+12 (+8, +16)'."""
    text = signed(diff)
    if lo is not None:
        text += f" ({signed(lo)}, {signed(hi)})"
    return text


def month(iso_date):
    """'2026-11-23' -> 'Nov 2026'."""
    return pd.Timestamp(iso_date).strftime("%b %Y")


def write(name, lines):
    path = OUT / f"{name}.tex"
    path.write_text("\n".join(lines) + "\n", encoding="ascii")
    print(f"{path.relative_to(ROOT)}: {len(lines)} lines")


HEADER = [
    "% Written by code/09_tables.py; do not edit by hand.",
    "% Needs array, booktabs, graphicx, hyperref, longtable, makecell, pdflscape.",
]
SAMPLE = {"prob": "Prob.", "opt-in": "Opt-in", "mixed": "Mixed"}

# -------------------------------------------------------------------------
# Table 1: the same question, first and latest wave (D-t1)
# -------------------------------------------------------------------------

#--- kind of use, survey, question in short, series, what else changed
TRENDS = [
    ("Any use", "Pew", "ever used ChatGPT", ["pew_chatgpt_ever"], ""),
    ("Any use", "USC", "ever used generative AI", ["uas_llm_ever"], ""),
    ("Any use", "Consumer Reports", "used a chatbot, past 3 months",
     ["cr_chatbot_3mo"], ""),
    ("Any use", "NORC", "use AI for personal activities",
     ["norc_ai_personal_any"], ""),
    ("Any use", "Verasight", "used AI tools, past month",
     ["verasight_ai_past_month"], ""),
    ("Any use", "YouGov", "use AI tools", ["yougov_ai_tools_any"], ""),
    ("Any use", "Rutgers", "ever used any of five chatbots",
     ["naiom_any5_ever"], ""),
    ("Any use", "Ipsos", "use generative AI", ["ipsos_ct_genai_any"], "a"),
    ("Any use", "Echelon", "used an AI tool, past 12 months",
     ["echelon_adults_ai_past12m"], "a"),
    ("Any use", "CCIA", "used AI services, past 12 months",
     ["ccia_mc_ai_services_any"], ""),
    ("Any use", "RPS", "use generative AI, ages 18-64", ["rps_genai_any"], ""),
    ("Weekly use", "NORC", "use AI for personal activities",
     ["norc_ai_personal_weekly"], ""),
    ("Weekly use", "YouGov", "use AI tools", ["yougov_ai_tools_weekly"], ""),
    ("Weekly use", "CCIA", "use AI services", ["ccia_mc_ai_services_weekly"],
     ""),
    ("Weekly use", "Reuters", "use generative AI", ["risj_genai_any_weekly"],
     "b"),
    ("Weekly use", "RPS", "used generative AI last week, ages 18-64",
     ["rps_genai_last_week_overall"], ""),
    ("Information", "Quinnipiac", "ever used AI to research topics",
     ["quinnipiac_ai_research_topics"], ""),
    ("Information", "YouGov", "ever used AI to look up an answer",
     ["yougov_ever_ai_lookup_answer"], "a"),
    ("Information", "AP-NORC",
     "information about the government from a chatbot, daily",
     ["apnorc_usafacts_govinfo_chatbot_daily"], "a"),
    ("News", "Pew", "news from chatbots, at least rarely",
     ["pew_news_aichatbot_any"], ""),
    ("News", "Pew", "news from chatbots, often or sometimes",
     ["pew_news_aichatbot"], ""),
    ("News", "Reuters", "tried generative AI for news, last week",
     ["risj_genai_outputs_news_lastweek"], "b"),
    ("News", "Reuters DNR", "chatbots as a source of news, last week",
     ["risj_dnr_chatbot_news_lastweek"], ""),
    ("News", "YouGov", "news from AI chatbots, past month",
     ["yougov_news_source_ai_chatbots_month"], ""),
    ("News", "YouGov", "news from ChatGPT, last month",
     ["yougov_news_source_chatgpt_month"], ""),
    ("Politics and elections", "Rutgers", "ever asked chatbots about politics",
     ["naiom_politics_topic"], ""),
    ("Politics and elections", "S. Carolina",
     "AI to understand politics, weekly or more",
     ["sc_politics_weekly_qualtrics", "sc_politics_weekly_dynata"], "a"),
    ("Politics and elections", "NCoC", "AI chat for any of four election tasks",
     ["ncoc_ai_any_election_task"], ""),
    ("Politics and elections", "NCoC", "AI chat to learn about candidates",
     ["ncoc_ai_candidates"], ""),
]


def overall_waves(series):
    """All waves of a question among all US adults, in date order."""
    rows = EST[EST["series_id"].isin(series) & (EST["country"] == "USA")
               & (EST["subgroup_var"] == "overall") & (EST["base"] == "all")
               & (EST["value_type"] == "use")]
    return rows.sort_values("plot_date").to_dict("records")


trend_rows, body, last_use = [], [], None
for use, survey, question, series, flag in TRENDS:
    waves = overall_waves(series)
    assert len(waves) > 1, series
    first, latest = waves[0], waves[-1]
    diff, lo, hi = difference(latest, first)
    for wave in waves:
        trend_rows.append({
            "use": use, "survey": survey, "question": question,
            "row_id": wave["row_id"], "org": wave["org"],
            "field_start": wave["field_start"], "field_end": wave["field_end"],
            "plot_date": wave["plot_date"], "estimate": wave["estimate"],
            "ci_lo": wave["ci_lo"], "ci_hi": wave["ci_hi"], "n": wave["n"],
            "sample_type": wave["sample_type"], "status": wave["status"],
            "population": wave["population"],
            "question_wording": wave["question_wording"],
            "source_url": wave["source_url"]})
    if use != last_use:
        if last_use:
            body.append(r"\addlinespace")
        body.append(rf"\multicolumn{{10}}{{@{{}}l}}{{\textit{{{use}}}}} \\")
        last_use = use
    note = rf"\textsuperscript{{{flag}}}" if flag else ""
    cells = [rf"{tex(survey)}: {tex(question)}{note}",
             SAMPLE[latest["sample_type"]], str(len(waves))]
    for wave in (first, latest):
        size = f"{int(wave['n']):,}" if wave["n"] else "--"
        cells += [month(wave["plot_date"]), size, share(wave)]
    cells.append(points(diff, lo, hi))
    body.append(" & ".join(cells) + r" \\")

pd.DataFrame(trend_rows).to_csv(OUT / "tab_use_trends.csv", index=False)
write("tab_use_trends", HEADER + [
    r"\begin{landscape}",
    r"\begin{table}[p]",
    r"\centering",
    r"\scriptsize",
    r"\setlength{\tabcolsep}{4pt}",
    r"\caption{AI use over time: the same question, first and latest wave.}",
    r"\label{tab:use_trends}",
    r"\begin{tabular}{@{}l l r l r l l r l l@{}}",
    r"\toprule",
    r"& & & \multicolumn{3}{c}{First wave} & \multicolumn{3}{c}{Latest wave}"
    r" & \\",
    r"\cmidrule(lr){4-6} \cmidrule(lr){7-9}",
    r"Survey and question & Sample & Waves & Date & $n$ & \% (95\% CI)"
    r" & Date & $n$ & \% (95\% CI) & Change, points \\",
    r"\midrule",
] + body + [
    r"\bottomrule",
    r"\end{tabular}",
    r"",
    r"\vspace{3pt}",
    r"\begin{minipage}{\linewidth}\scriptsize",
    r"\textit{Notes.} Share of US adults (RPS: ages 18--64; Reuters: online"
    r" adults; YouGov: adult citizens). Rows are questions with printed"
    r" wording that one organization asked at least twice, six months or more"
    r" apart; the two NCoC waves are two weeks apart, just before the 2026"
    r" election. Levels are not comparable between rows. Dates are the end of"
    r" fieldwork or the closest date the source prints. Intervals use the"
    r" published standard error or margin of error where there is one and the"
    r" sample size otherwise, which is too narrow for weighted samples; for"
    r" opt-in samples they describe sampling noise only. Changes treat waves"
    r" as independent samples. ``--'': not printed."
    r" \textsuperscript{a}Something besides the date also changed: the"
    r" examples or list shown (Ipsos, Echelon, YouGov) or the panel provider"
    r" (South Carolina); the 2024 wording of the AP-NORC item was not"
    r" checked."
    r" \textsuperscript{b}One or more waves not yet checked against the"
    r" source.",
    r"\end{minipage}",
    r"\end{table}",
    r"\end{landscape}",
])

# -------------------------------------------------------------------------
# Table 2: use by group (D-t2)
# -------------------------------------------------------------------------

#--- Columns in the order of figure (e)
columns = list(dict.fromkeys(zip(BY_GROUP["use"], BY_GROUP["survey"])))
ASKS = {(r["use"], r["survey"]): r["asks"] for r in BY_GROUP.to_dict("records")}

#--- Row of the table for each printed band; the band is shown in the cell
#    when it is not the row's own
AGE_ROW = {
    "18-29": ["18-29", "18 - 34", "18-24", "Gen Z"],
    "30-49": ["30-49", "35 - 49", "25-34", "35-44", "Millennials"],
    "50-64": ["50-64", "50 - 64", "45-54", "55-64", "Gen X"],
    "65+": ["65+", "65 and above", "Baby Boomers", "Silent Generation"],
}
INCOME_ROW = {
    "Under $50K": ["Less than $35,000", "under $50K", "Under $25K",
                   "$25K-$50K", "Lower income"],
    "$50K-$100K": ["$35,000 to $74,999", "$75,000 to $99,999", "$50K-$100K",
                   "$50K-$75K", "$75K-$100K", "Middle income"],
    "$100K or more": ["$100,000 to $149,999", "$150,000 and over",
                      "$100K-$200K", "over $200K", "$100K+", "Upper income"],
}
SHORT = {
    **{band: band for band in ("18-24", "25-34", "35-44", "45-54", "55-64")},
    "18 - 34": "18-34", "35 - 49": "35-49", "50 - 64": "", "65 and above": "",
    "Gen Z": "18-29", "Millennials": "30-45", "Gen X": "46-61",
    "Baby Boomers": "62-80", "Silent Generation": "81+",
    "Less than $35,000": "<35", "$35,000 to $74,999": "35-75",
    "$75,000 to $99,999": "75-100", "$100,000 to $149,999": "100-150",
    "$150,000 and over": "150+", "Under $25K": "<25", "$25K-$50K": "25-50",
    "$50K-$75K": "50-75", "$75K-$100K": "75-100", "$100K-$200K": "100-200",
    "over $200K": "200+", "Lower income": "lower", "Middle income": "middle",
    "Upper income": "upper", "under $50K": "", "$50K-$100K": "", "$100K+": "",
}
#--- The two groups compared in the last row of a block: first minus second
GAPS = {
    "age": ("Youngest minus 65+",
            ["18-29", "18 - 34", "18-24", "Gen Z"],
            ["65+", "65 and above", "Baby Boomers"]),
    "income": ("Highest minus lowest",
               ["$150,000 and over", "over $200K", "$100K+", "Upper income"],
               ["Less than $35,000", "under $50K", "Under $25K",
                "Lower income"]),
    "education": ("College minus lowest", ["College degree"],
                  ["HS or less", "No 4-year degree"]),
    "gender": ("Men minus women", ["Men"], ["Women"]),
    "race": ("Black minus White", ["Black"], ["White"]),
    "party": ("Rep. minus Dem.", ["Republican"], ["Democrat"]),
}
BLOCKS = [
    ("age", "Age", AGE_ROW),
    ("income", "Household income", INCOME_ROW),
    ("education", "Education",
     {"High school or less": ["HS or less"],
      "No 4-year degree": ["No 4-year degree"],
      "Some college": ["Some college"], "College degree": ["College degree"]}),
    ("gender", "Gender", {"Men": ["Men"], "Women": ["Women"]}),
    ("race", "Race and ethnicity",
     {k: [k] for k in ("White", "Black", "Hispanic", "Asian")}),
    ("party", "Party",
     {"Republican": ["Republican"], "Democrat": ["Democrat"]}),
]


def find(column, block, levels):
    """Rows of one survey question for the given levels, in their order."""
    use, survey = column
    rows = BY_GROUP[(BY_GROUP["use"] == use) & (BY_GROUP["survey"] == survey)
                    & (BY_GROUP["block"] == block)]
    records = {r["level"]: r for r in rows.to_dict("records")}
    return [records[level] for level in levels if level in records]


def cell(rows):
    """One table cell; several bands of a survey are stacked."""
    parts = []
    for row in rows:
        band = SHORT.get(row["level"], "")
        text = share(row)
        if band:
            text = rf"{{\tiny {tex(band).replace('<', '$<$')}:}} {text}"
        parts.append(text)
    if len(parts) > 1:
        return r"\makecell[tl]{" + r" \\ ".join(parts) + "}"
    return parts[0] if parts else ""


def table_row(label, cells):
    return " & ".join([label] + cells) + r" \\"


gap_rows, body = [], [table_row(
    "All adults", [cell(find(c, "all", ["All adults"])) for c in columns])]
for block, title, groups in BLOCKS:
    body.append(r"\addlinespace")
    body.append(rf"\multicolumn{{{len(columns) + 1}}}{{@{{}}l}}"
                rf"{{\textbf{{{title}}}}} \\")
    for label, levels in groups.items():
        body.append(table_row(r"\quad " + tex(label), [
            cell(find(c, block, levels)) for c in columns]))
    label, high, low = GAPS[block]
    cells = []
    for column in columns:
        pair = find(column, block, high), find(column, block, low)
        if not all(pair):
            cells.append("")
            continue
        first, second = pair[0][-1], pair[1][0]
        diff, lo, hi = difference(first, second)
        cells.append(points(diff, lo, hi))
        gap_rows.append({
            "use": column[0], "survey": column[1], "block": block,
            "comparison": label, "first": first["subgroup_level"],
            "second": second["subgroup_level"], "difference": round(diff, 1),
            "ci_lo": "" if lo is None else round(lo, 1),
            "ci_hi": "" if hi is None else round(hi, 1)})
    body.append(table_row(rf"\quad \textit{{{label}}}", cells))

BY_GROUP.drop(columns=["position", "series_id"]).to_csv(
    OUT / "tab_use_by_group.csv", index=False)
pd.DataFrame(gap_rows).to_csv(OUT / "tab_use_by_group_gaps.csv", index=False)

spans, start = [], 2
for use in dict.fromkeys(u for u, _ in columns):
    width = sum(u == use for u, _ in columns)
    spans.append((use, start, start + width - 1))
    start += width


def head_cell(column):
    survey, date = column[1].split(", ")
    asks = ASKS[column].replace("political information, past week",
                                "political info, past week")
    words, lines = asks.split(" "), [""]
    for word in words:
        if len(lines[-1]) + len(word) > 15 and lines[-1]:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return r"\makecell[bl]{" + r" \\ ".join(
        [tex(survey), tex(date)] + [rf"{{\tiny {tex(x)}}}" for x in lines]) + "}"


sample_of = {(r["use"], r["survey"]): r["sample_type"]
             for r in BY_GROUP.to_dict("records")}
write("tab_use_by_group", HEADER + [
    r"\begin{landscape}",
    r"\begin{table}[p]",
    r"\centering",
    r"\scriptsize",
    r"\setlength{\tabcolsep}{3pt}",
    r"\renewcommand{\arraystretch}{0.92}",
    r"\caption{Who uses AI, and for what: share of US adults in each group, "
    r"in percent.}",
    r"\label{tab:use_by_group}",
    r"\resizebox{\linewidth}{!}{%",
    r"\begin{tabular}{@{}l" + "l" * len(columns) + r"@{}}",
    r"\toprule",
    " & ".join([""] + [rf"\multicolumn{{{b - a + 1}}}{{c}}{{{use}}}"
                       for use, a, b in spans]) + r" \\",
    " ".join(rf"\cmidrule(lr){{{a}-{b}}}" for _, a, b in spans),
    table_row("", [head_cell(c) for c in columns]),
    table_row("Sample", [SAMPLE[sample_of[c]] for c in columns]),
    r"\midrule",
] + body + [
    r"\bottomrule",
    r"\end{tabular}}",
    r"",
    r"\vspace{3pt}",
    r"\begin{minipage}{\linewidth}\scriptsize",
    r"\textit{Notes.} 95\% intervals in parentheses; none where the source"
    r" prints no sample size or error for groups. Small labels give the"
    r" survey's own band where it differs from the row (income in thousand"
    r" dollars; Pew prints income tiers). Differences are in percentage"
    r" points and treat groups as independent samples. Compare groups within"
    r" a column, not levels between columns. These are published shares for"
    r" one characteristic at a time, so a gap by education, say, also"
    r" reflects age and income. Party: Pew and NCoC count leaners; Epoch is"
    r" the 2024 presidential vote (Trump, Harris). Pew's Asian adults are"
    r" English speakers only; groups under 100 people are left out. Epoch's"
    r" lowest education group is high school graduates.",
    r"\end{minipage}",
    r"\end{table}",
    r"\end{landscape}",
])

# -------------------------------------------------------------------------
# Table 3: surveys and wording behind both tables (D-t3)
# -------------------------------------------------------------------------


def span(first, last):
    """Field dates of one wave as text."""
    if not last:
        return "not printed"
    if not first or len(first) < 10 or len(last) < 10:
        return pd.Timestamp(last[:10]).strftime("%b %Y")
    a, b = pd.Timestamp(first), pd.Timestamp(last)
    if a == b:
        return f"{a:%b} {a.day}, {a.year}"
    if (a.year, a.month) == (b.year, b.month):
        return f"{a:%b} {a.day}-{b.day}, {b.year}"
    if a.year == b.year:
        return f"{a:%b} {a.day}-{b:%b} {b.day}, {b.year}"
    return f"{a:%b} {a.day}, {a.year}-{b:%b} {b.day}, {b.year}"


sources = {}


def add_source(row, use, table):
    """Collect one entry per organization, kind of use and wording."""
    key = (row["org"], use, row["question_wording"])
    entry = sources.setdefault(key, {
        "org": row["org"], "use": use, "sample_type": row["sample_type"],
        "waves": {}, "question_wording": row["question_wording"],
        "tables": set()})
    dates = span(row["field_start"], row["field_end"])
    if dates == "not printed":
        dates = month(row["plot_date"])
    entry["waves"][dates] = (row["plot_date"], row["n"], row["source_url"])
    entry["tables"].add(table)


for row in trend_rows:
    use = "Any use" if row["use"] == "Weekly use" else row["use"]
    add_source(EST.loc[row["row_id"]], use, "trends")
for row in BY_GROUP.to_dict("records"):
    if row["block"] == "all":
        add_source(EST.loc[row["row_id"]], row["use"], "groups")

USES = ["Any use", "Information", "News", "Politics and elections"]
entries = sorted(sources.values(),
                 key=lambda s: (USES.index(s["use"]), s["org"].lower(),
                                min(w[0] for w in s["waves"].values())))
for s in entries:
    s["waves"] = dict(sorted(s["waves"].items(), key=lambda w: w[1][0]))
pd.DataFrame([{
    "use": s["use"], "org": s["org"], "sample_type": s["sample_type"],
    "field_dates": dates, "n": n, "question_wording": s["question_wording"],
    "source_url": url, "tables": ", ".join(sorted(s["tables"])),
} for s in entries for dates, (_, n, url) in s["waves"].items()]).to_csv(
    OUT / "tab_survey_sources.csv", index=False)

#--- Questions with more waves than this show the first and latest only
MAX_WAVES = 5


def wave_text(dates, wave):
    """Field dates linked to the source, with the sample size."""
    _, n, url = wave
    url = url.replace("%", r"\%").replace("#", r"\#")
    text = rf"\href{{{url}}}{{{tex(dates).replace('-', '--')}}}"
    return text + (f" ($n$~=~{int(n):,})" if n else "")


body, last_use = [], None
for s in entries:
    if s["use"] != last_use:
        if last_use:
            body.append(r"\addlinespace")
        body.append(rf"\multicolumn{{4}}{{@{{}}l}}{{\textit{{{s['use']}}}}} \\*")
        last_use = s["use"]
    waves = [wave_text(d, w) for d, w in s["waves"].items()]
    if len(waves) > MAX_WAVES:
        text = f"{len(waves)} waves, {waves[0]} to {waves[-1]}"
    else:
        text = "; ".join(waves)
    body.append(" & ".join([
        tex(s["org"]), SAMPLE[s["sample_type"]], text,
        tex(s["question_wording"])]) + r" \\")
write("tab_survey_sources", HEADER + [
    r"\begin{landscape}",
    r"\begingroup",
    r"\scriptsize",
    r"\setlength{\tabcolsep}{4pt}",
    r"\setlength{\LTcapwidth}{\linewidth}",
    r"\begin{longtable}{@{}>{\raggedright\arraybackslash}p{4.4cm} l "
    r">{\raggedright\arraybackslash}p{5.2cm} "
    r">{\raggedright\arraybackslash}p{11.2cm}@{}}",
    r"\caption{Surveys and question wording behind the tables on AI use. "
    r"Dates link to the source of each wave.}",
    r"\label{tab:survey_sources} \\",
    r"\toprule",
    r"Organization & Sample & Field dates & Question wording \\",
    r"\midrule",
    r"\endfirsthead",
    r"\toprule",
    r"Organization & Sample & Field dates & Question wording \\",
    r"\midrule",
    r"\endhead",
    r"\bottomrule",
    r"\endfoot",
] + body + [r"\end{longtable}", r"\endgroup", r"\end{landscape}"])
