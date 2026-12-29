# Python >= 3.9
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 01_build_plot_data.py
# Purpose : Select and label the published survey estimates that go into
#           each figure, and compute the few clearly flagged derived values
# Author  : lophoff
# Usage   : python code/01_build_plot_data.py   (from the repo root)
# Notes   : Input  data/estimates.csv  (one row per published figure)
#           Output data/plot_a_trends.csv, data/plot_b_purposes.csv,
#                  data/plot_c_demographics.csv, data/plot_d_regions.csv,
#                  data/plot_e_use_by_group.csv
#           Row values that need computing from published data files come
#           from code/00_compute_from_raw.py and are already in
#           estimates.csv.
#           Every choice below (which rows, which family, solid vs dashed)
#           is explained in docs/comparability_decisions.md. Row ids
#           (e.g. pew_003) point back to estimates.csv, which holds the
#           exact wording, base and source URL of each number.
# -------------------------------------------------------------------------

from pathlib import Path

import pandas as pd

# -------------------------------------------------------------------------
# Paths
# -------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

EST = pd.read_csv(DATA / "estimates.csv", dtype=str)
EST["estimate"] = EST["estimate"].astype(float)
EST = EST.set_index("row_id", drop=False)

# -------------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------------


def pick(row_ids, **labels):
    """Copy rows of estimates.csv (no arithmetic) and attach plot labels.

    Rows that were computed when they were entered (estimates.csv has a
    formula in `derivation`) are flagged derived=True.
    """
    out = EST.loc[list(row_ids), ["row_id", "org", "series_id", "plot_date",
                                  "estimate", "sample_type", "status",
                                  "country", "subgroup_var",
                                  "subgroup_level", "base"]].copy()
    out["derived"] = EST.loc[out.index, "derivation"].notna()
    out["derivation"] = EST.loc[out.index, "derivation"].fillna("")
    for k, v in labels.items():
        out[k] = v
    return out


def derive(parts, sign, row_id, series_id=None, **labels):
    """Sum (sign=+1) or complement (sign=-1, 1 - x) published categories.

    Only used where the source prints mutually exclusive response
    categories of ONE question but no net. The result is flagged
    derived=True and the formula is written to `derivation`.
    """
    src = EST.loc[parts]
    if sign == 1:
        val = src["estimate"].sum()
        how = " + ".join(parts)
    else:
        assert len(parts) == 1
        val = 1.0 - src["estimate"].iloc[0]
        how = "1 - " + parts[0]
    first = src.iloc[0]
    out = pd.DataFrame([{
        "row_id": row_id, "org": first["org"],
        "series_id": series_id or first["series_id"],
        "plot_date": first["plot_date"], "estimate": round(val, 4),
        "sample_type": first["sample_type"],
        "status": "derived from " + ",".join(sorted(set(src["status"]))),
        "country": first["country"], "subgroup_var": first["subgroup_var"],
        "subgroup_level": first["subgroup_level"], "base": first["base"],
        "derived": True, "derivation": how,
    }])
    for k, v in labels.items():
        out[k] = v
    return out


def manual(row_id, parent, value, how, **labels):
    """A derived value whose parts are printed in a source's text but were
    not entered as separate rows (the parent row's notes quote them)."""
    first = EST.loc[parent]
    out = pd.DataFrame([{
        "row_id": row_id, "org": first["org"], "series_id": first["series_id"] + "_weekly",
        "plot_date": first["plot_date"], "estimate": value,
        "sample_type": first["sample_type"], "status": "derived from " + first["status"],
        "country": first["country"], "subgroup_var": first["subgroup_var"],
        "subgroup_level": first["subgroup_level"], "base": first["base"],
        "derived": True, "derivation": how,
    }])
    for k, v in labels.items():
        out[k] = v
    return out


# -------------------------------------------------------------------------
# Figure (a): US trends in any, weekly, politics and news use (all adults)
# -------------------------------------------------------------------------

#--- Columns used by the plot
# panel     : one of four measures
# family    : questions treated as comparable; points in one family are
#             joined by a DASHED line in date order (D-a1)
# series_id : exact repeats of one question by one org on one base; joined
#             by a SOLID line (D-a1)
# label     : short source label printed next to points
FAM_WK = "Weekly or past week (probability or mixed samples)"
a = []

#--- Any use (D-a2, D-a3, D-a8)
# ChatGPT-only items and broad "any AI" items do not share a dashed line with
# chatbot items. Chatbot items are split by sample type, as in the weekly
# panel: on one shared line, each step would mix a change over time with a
# change of sample type (D-a8).
FAM_GPT = "ChatGPT, ever or past year"
FAM_BOT = "Any AI chatbot or genAI tool (probability or mixed samples)"
FAM_BOT_OPT = "Any AI chatbot or genAI tool (opt-in samples)"
FAM_COMP = "Any AI chatbot or virtual companion, ever (NCHS)"
FAM_BROAD = "Any AI at all (broad wording)"
# ChatGPT: Pew 2023-25 repeats (solid), Pew 2026 list item, PRL past year
a.append(pick(["pew_026"], panel="Any use", family=FAM_GPT, label="Pew"))
a.append(pick(["pew_001", "pew_002", "pew_003"], panel="Any use", family=FAM_GPT, label="Pew"))
a.append(pick(["pew_111"], panel="Any use", family=FAM_GPT, label="Pew"))
a.append(pick(["sheet_004"], panel="Any use", family=FAM_GPT, label="PRL/YouGov"))
# Chatbots / genAI tools
a.append(pick(["us_060"], panel="Any use", family=FAM_BOT, label="AP-NORC"))
a.append(pick(["us_247"], panel="Any use", family=FAM_BOT, label="NY Fed"))
a.append(pick(["us_001"], panel="Any use", family=FAM_BOT, label="Elon"))
a.append(pick(["pew_069"], panel="Any use", family=FAM_BOT, label="Pew"))
a.append(pick(["us_003"], panel="Any use", family=FAM_BOT, label="Elon"))
a.append(pick(["us_268"], panel="Any use", family=FAM_BOT, label="Brookings"))
a.append(pick(["pew_073"], panel="Any use", family=FAM_BOT, label="Pew"))
a.append(pick(["xn_012", "xn_024", "xn_136"], panel="Any use", family=FAM_BOT,
              label="Google/Ipsos"))
# PRL prints the share who used NONE of the listed chatbots/assistants in
# the past 12 months: any use = 1 - none (derived; 66% in 01_survey)
a.append(derive(["sheet_005"], -1, "drv_prl_anytool_2026",
                series_id="prl_tools_past12m_any",
                panel="Any use", family=FAM_BOT_OPT, label="PRL/YouGov"))
# Academic surveys (D-a8). USC and NAIOM repeat one question (solid lines);
# NAIOM and CHIP50 are opt-in
a.append(pick(["uas_001", "uas_002"], panel="Any use", family=FAM_BOT, label="USC"))
a.append(pick(["naiom_001", "naiom_002", "naiom_003"], panel="Any use", family=FAM_BOT_OPT,
              label="Rutgers"))
a.append(pick(["chip_001"], panel="Any use", family=FAM_BOT_OPT, label="CHIP50"))
# NCHS asks about "an AI chatbot or companion": its own family, no line
a.append(pick(["nchs_001"], panel="Any use", family=FAM_COMP, label="NCHS"))
# Poynter/Minnesota prints the full frequency scale but no net: daily +
# weekly + monthly + once or twice (derived; "don't know" stays out)
a.append(derive(["umn_001", "umn_002", "umn_003", "umn_004"], 1, "drv_umn_any_2025",
                series_id="umn_any_use", panel="Any use", family=FAM_BOT, label="Poynter"))
# Broad "any AI" wording (no chatbot examples, or AI products in general)
a.append(pick(["xn_135"], panel="Any use", family=FAM_BROAD, label="Google/Ipsos"))
a.append(pick(["us_375", "us_383"], panel="Any use", family=FAM_BROAD,
              label="Menlo"))
# Ipsos Dec 2026: how often do you actively use AI, any frequency (derived)
a.append(pick(["us_1058"], panel="Any use", family=FAM_BROAD, label="Ipsos"))
# Gallup World Poll US 2026 prints exclusive frequency categories but no
# ever-used net: daily + weekly + monthly-or-less (derived). Adults 15+.
a.append(derive(["xn_282", "xn_283", "xn_284"], 1, "drv_gallup_us_any_2026",
                series_id="gallup_ai_freq_any",
                panel="Any use", family=FAM_BROAD, label="Gallup"))
#--- RPS: opt-in, ages 18-64, its own family (D-a4)
a.append(pick([f"us_{i}" for i in range(118, 127)] + ["us_845"], panel="Any use",
              family="RPS: uses genAI, ages 18-64 (opt-in)", label="RPS"))

#--- Weekly use (D-a5)
# Pew 2026 prints frequency categories but no weekly net: sum the
# categories at or above "several times a week" (derived).
a.append(derive(["pew_101", "pew_103", "pew_105", "pew_107"], 1, "drv_pew_weekly_2026",
                panel="Weekly use", family=FAM_WK, label="Pew"))
# Elon Jan 2025 prints its frequency scale in the release text (us_003
# notes): almost constantly 5, several times a day 7, about once a day 5,
# several times a week 10 -> 27 (derived).
a.append(manual("drv_elon_weekly_2025", "us_003", 0.27,
                "us_003 notes: 0.05 + 0.07 + 0.05 + 0.10",
                panel="Weekly use", family=FAM_WK, label="Elon"))
a.append(pick(["us_165"], panel="Weekly use", family=FAM_WK, label="Ipsos/Epoch"))
a.append(pick(["us_033"], panel="Weekly use", family=FAM_WK, label="Elon"))
# Epoch/Ipsos Oct and Nov 2026: at least one service used for personal use in
# the past 7 days, from the respondent-level files (00_compute_from_raw.py)
a.append(pick(["us_848", "us_871"], panel="Weekly use", family=FAM_WK, label="Ipsos/Epoch"))
# NY Fed SCE Feb 2024, at least once a week (same survey as us_247)
a.append(pick(["losch_001"], panel="Weekly use", family=FAM_WK, label="NY Fed"))
# Poynter/Minnesota Mar 2025: daily + weekly (derived)
a.append(derive(["umn_001", "umn_002"], 1, "drv_umn_weekly_2025",
                series_id="umn_ai_weekly", panel="Weekly use", family=FAM_WK, label="Poynter"))
# Reuters Institute GenAI and News, US (opt-in, YouGov): same item each year
a.append(pick(["risj_061", "risj_062", "risj_100"], panel="Weekly use",
              family="RISJ: weekly genAI use (opt-in)", label="RISJ"))
# RPS: used genAI outside the job last week (opt-in, 18-64)
a.append(pick([f"us_{i}" for i in range(145, 154)] + ["us_846"], panel="Weekly use",
              family="RPS: outside work, last week, 18-64 (opt-in)", label="RPS"))

#--- Politics use (D-a6)
FAM_POL = "Politics, any frequency"
FAM_ELEC = "Election, candidate or ballot info"
a.append(derive(["us_390", "us_391", "us_392", "us_393"], 1, "drv_verasight_pol_any_2025",
                panel="Politics use", family=FAM_POL, label="Verasight"))
a.append(derive(["us_395"], -1, "drv_verasight_pol_any_2026",
                panel="Politics use", family=FAM_POL, label="Verasight"))
a.append(pick(["sheet_002"], panel="Politics use", family=FAM_POL, label="PRL/YouGov"))
a.append(derive(["us_390", "us_391"], 1, "drv_verasight_pol_weekly_2025",
                series_id="verasight_llm_politics_freq_weeklyplus",
                panel="Politics use", family="Politics, weekly or more",
                label="Verasight"))
# South Carolina: same question in 2024 and 2026, but the panel provider
# changed, so the two waves are separate series joined by a dashed line
a.append(pick(["sc_001", "sc_002"], panel="Politics use",
              family="Politics, weekly or more (opt-in)", label="S. Carolina"))
# NAIOM: politics picked from a list of topics, any time
a.append(pick(["naiom_046", "naiom_047"], panel="Politics use",
              family="Politics, picked from a topic list (opt-in)", label="Rutgers"))
a.append(pick(["pew_068"], panel="Politics use", family=FAM_ELEC, label="Pew"))
a.append(pick(["sheet_001"], panel="Politics use", family=FAM_ELEC, label="Mernyk et al."))
a.append(pick(["us_075", "us_076"], panel="Politics use", family=FAM_ELEC, label="NCoC"))
a.append(pick(["pew_253"], panel="Politics use", family=FAM_ELEC, label="Pew"))
a.append(pick(["us_1061"], panel="Politics use", family=FAM_ELEC, label="Epoch"))
# Two prompted lists that are broader than one election question: each stands
# alone (D-a6)
a.append(pick(["us_1062"], panel="Politics use",
              family="Election topics, any AI (prompted list, opt-in)", label="Epoch"))
a.append(pick(["us_1063"], panel="Politics use",
              family="Politics for the election, named AI tools (prompted list)",
              label="Verasight"))

#--- News use (D-a7)
# Pew prints "never" for its news-platform item; any frequency = 1 - never
# (derived), matching the 25% used in 01_survey fig_chatbot_use_trends.
# The often/sometimes net (pew_228, pew_229: 9% -> 15%) is the stricter
# reading and is listed in the README, not plotted.
a.append(pd.concat([
    derive(["pew_234"], -1, "drv_pew_news_any_2025", panel="News use",
           family="News from chatbots, any frequency (probability)", label="Pew"),
    derive(["pew_235"], -1, "drv_pew_news_any_2026", panel="News use",
           family="News from chatbots, any frequency (probability)", label="Pew"),
]))
# Pew 2026 purpose list (ever used a chatbot to get news): a different
# question from the news-platform item, so its own family (no line)
a.append(pick(["pew_144"], panel="News use",
              family="Ever used chatbot for news, purpose list (Pew)", label="Pew"))
a.append(pick(["risj_091", "risj_092", "risj_110"], panel="News use",
              family="News, past week (opt-in)", label="RISJ"))
a.append(pick(["risj_147", "risj_028"], panel="News use",
              family="News, past week (opt-in)", label="DNR"))
a.append(pick(["sc_003"], panel="News use",
              family="News, past week (opt-in)", label="S. Carolina"))
a.append(pick(["sheet_003"], panel="News use",
              family="News, typical week, any frequency (opt-in)", label="PRL/YouGov"))

fig_a = pd.concat(a, ignore_index=True)

# -------------------------------------------------------------------------
# Figure (b): purposes among AI users (US) (D-b1 to D-b3)
# -------------------------------------------------------------------------

b = []
b.append(pick(["pew_254"], panel="Politics / elections", user_base="Ever users",
              label="Pew: 2026 election info"))
b.append(pick(["us_031"], panel="Politics / elections", user_base="Ever users",
              label="Elon: news + politics"))
b.append(pick(["us_058"], panel="Politics / elections", user_base="Past-week users",
              label="Elon: news + politics"))
b.append(pick(["naiom_048"], panel="Politics / elections", user_base="ChatGPT users",
              label="Rutgers"))
b.append(pick(["pew_145"], panel="News", user_base="Ever users", label="Pew"))
b.append(pick(["us_031"], panel="News", user_base="Ever users",
              label="Elon: news + politics"))
b.append(pick(["us_058"], panel="News", user_base="Past-week users",
              label="Elon: news + politics"))
b.append(pick(["pew_217"], panel="Work", user_base="Ever users", label="Pew (employed)"))
b.append(pick(["us_030"], panel="Work", user_base="Ever users", label="Elon"))
b.append(pick(["us_250"], panel="Work", user_base="Ever users", label="NY Fed SCE"))
b.append(pick(["xn_112"], panel="Work", user_base="Ever users", label="Google/Ipsos (employed)"))
b.append(pick(["pew_133"], panel="Entertainment", user_base="Ever users", label="Pew"))
b.append(pick(["us_029"], panel="Entertainment", user_base="Ever users", label="Elon"))
b.append(pick(["us_057"], panel="Entertainment", user_base="Past-week users", label="Elon"))
b.append(pick(["us_249"], panel="Entertainment", user_base="Ever users", label="NY Fed SCE"))
b.append(pick(["xn_046"], panel="Entertainment", user_base="Ever users", label="Google/Ipsos"))
b.append(pick(["naiom_049"], panel="Entertainment", user_base="ChatGPT users",
              label="Rutgers"))
fig_b = pd.concat(b, ignore_index=True)

# -------------------------------------------------------------------------
# Figure (c): use by demographic group over time (US, all adults) (D-c1)
# -------------------------------------------------------------------------

#--- Harmonized group labels; cut points that differ are flagged in
#    `level_note` and drawn as hollow points (D-c2)
LEVEL = {
    "age": {"18-29": "18-29", "30-49": "30-49", "50-64": "50-64", "65+": "65+",
            "30-44": "30-49", "45-59": "50-64", "60+": "65+",
            "18-24": "18-29", "25-44": "30-49", "45-64": "50-64"},
    "education": {"High school or less": "HS or less", "HS or less": "HS or less",
                  "High school": "HS or less", "High school graduate": "HS or less",
                  "HS graduate or equivalent": "HS or less", "Some college": "Some college",
                  "College degree": "College+", "College +": "College+",
                  "College+": "College+", "Bachelor+": "College+",
                  "Bachelor's degree only": "College+"},
    "gender": {"Men": "Men", "Male": "Men", "Women": "Women", "Female": "Women"},
    "party": {"Republican": "Rep", "Rep/Lean Rep": "Rep", "Democrat": "Dem",
              "Dem/Lean Dem": "Dem"},
}
NOTE = {("epoch_ipsos_personal_7d", "30-44"): "age band 30-44",
        ("epoch_ipsos_personal_7d", "45-59"): "age band 45-59",
        ("epoch_ipsos_personal_7d", "60+"): "age band 60+",
        ("epoch_ipsos_personal_7d", "High school"):
            "high school only (less than HS shown apart by source, dropped)",
        ("pew_chatgpt_ever", "Bachelor's degree only"):
            "bachelor's only (postgraduate 52% shown apart by source, dropped)"}
for band in ("18-24", "25-44", "45-64"):
    NOTE[("naiom_any5_ever", band)] = f"age band {band}"
NOTE[("naiom_any5_ever", "High school graduate")] = \
    "high school only (less than HS shown apart by source, dropped)"
NOTE[("naiom_any5_ever", "College degree")] = \
    "college degree only (graduate degree shown apart by source, dropped)"
for ser in ("umn_any_use", "umn_ai_weekly"):
    for band in ("30-44", "45-59", "60+"):
        NOTE[(ser, band)] = f"age band {band}"
    NOTE[(ser, "HS graduate or equivalent")] = \
        "high school only (less than HS shown apart by source, dropped)"
    NOTE[(ser, "Bachelor's degree only")] = \
        "bachelor's only (postgraduate shown apart by source, dropped)"

ANY_SERIES = ["pew_chatgpt_ever", "pew_chatbot_ever_2024", "elon_llm_use_2025",
              "pew_chatbot_use_2026", "naiom_any5_ever", "uas_llm_ever"]
WK_SERIES = ["elon_llm_pastweek_2026", "umn_ai_weekly", "epoch_ipsos_personal_7d"]
c_rows = EST[(EST["country"] == "USA") & (EST["base"] == "all")
             & (EST["series_id"].isin(ANY_SERIES + WK_SERIES))
             & (EST["subgroup_var"].isin(LEVEL.keys()))]
#--- USC prints 30-39 and 40-49 apart, so its age groups do not fit the four
#    bands and stay out of the figure (D-c2)
c_rows = c_rows[~((c_rows["series_id"] == "uas_llm_ever") & (c_rows["subgroup_var"] == "age"))]
c = pick(c_rows.index)
c["use"] = c["series_id"].map(lambda x: "Weekly use" if x in WK_SERIES else "Any use")
#--- Poynter/Minnesota prints a weekly net and an occasional-use share per
#    group; any use is their sum (derived)
um_wk = EST[EST["series_id"] == "umn_ai_weekly"]
um_oc = EST[EST["series_id"] == "umn_ai_occasional"].set_index(["subgroup_var", "subgroup_level"])
c_um = pd.concat([
    derive([x["row_id"], um_oc.loc[(x["subgroup_var"], x["subgroup_level"]), "row_id"]], 1,
           "drv_any_" + x["row_id"], series_id="umn_any_use", use="Any use")
    for _, x in um_wk.iterrows()], ignore_index=True)
fig_c = pd.concat([c, c_um], ignore_index=True)
fig_c["level"] = [LEVEL[v].get(l) for v, l in zip(fig_c["subgroup_var"], fig_c["subgroup_level"])]
fig_c["level_note"] = [NOTE.get((s, l), "") for s, l in
                       zip(fig_c["series_id"], fig_c["subgroup_level"])]
dropped = fig_c[fig_c["level"].isna()][["row_id", "subgroup_var", "subgroup_level"]]
print("fig c levels not harmonized (dropped):\n", dropped.to_string(index=False))
fig_c = fig_c[fig_c["level"].notna()]
fig_c["label"] = fig_c["org"].str.split().str[0]
fig_c["family"] = fig_c["use"]

# -------------------------------------------------------------------------
# Figure (d): US vs regions, and Europe by country (D-d1 to D-d5)
# -------------------------------------------------------------------------

#--- Region coding (D-d2)
REGION = {
    "USA": "United States",
    "CAN": "Canada & Oceania", "AUS": "Canada & Oceania", "NZL": "Canada & Oceania",
    "BRA": "Latin America", "MEX": "Latin America", "CHL": "Latin America",
    "ARG": "Latin America", "COL": "Latin America", "ECU": "Latin America",
    "PER": "Latin America",
    "IND": "Asia", "JPN": "Asia", "KOR": "Asia", "SGP": "Asia", "CHN": "Asia",
    "HKG": "Asia", "PHL": "Asia", "THA": "Asia",
    "IDN": "Asia", "VNM": "Asia", "BGD": "Asia", "KAZ": "Asia", "KGZ": "Asia",
    "AFG": "Asia", "MYS": "Asia", "TWN": "Asia",
    "ARE": "Middle East & N. Africa", "ISR": "Middle East & N. Africa",
    "BHR": "Middle East & N. Africa", "PSE": "Middle East & N. Africa",
    "MAR": "Middle East & N. Africa", "EGY": "Middle East & N. Africa",
    "ZAF": "Sub-Saharan Africa", "NGA": "Sub-Saharan Africa", "KEN": "Sub-Saharan Africa",
    "GHA": "Sub-Saharan Africa", "GAB": "Sub-Saharan Africa", "COM": "Sub-Saharan Africa",
    "MWI": "Sub-Saharan Africa",
}
EUROPE = {"AUT", "BEL", "BGR", "HRV", "CYP", "CZE", "DNK", "EST", "FIN", "FRA",
          "DEU", "GRC", "HUN", "IRL", "ITA", "LVA", "LTU", "LUX", "MLT", "NLD",
          "POL", "PRT", "ROU", "SVK", "SVN", "ESP", "SWE", "GBR", "NOR", "CHE",
          "RUS", "UKR", "BIH", "SRB", "MKD", "TUR", "MNE"}
for iso in EUROPE:
    REGION[iso] = "Europe"
REGION["MULTI"] = "Europe"  # EU average, panel 4 only

#--- Country names shown in the Europe panel
EURO_NAME = {
    "AUT": "Austria", "BEL": "Belgium", "BGR": "Bulgaria", "CYP": "Cyprus",
    "CZE": "Czechia", "DEU": "Germany", "DNK": "Denmark", "ESP": "Spain",
    "EST": "Estonia", "FIN": "Finland", "FRA": "France", "GRC": "Greece",
    "HRV": "Croatia", "HUN": "Hungary", "IRL": "Ireland", "ITA": "Italy",
    "LTU": "Lithuania", "LUX": "Luxembourg", "LVA": "Latvia", "MLT": "Malta",
    "MNE": "Montenegro", "NLD": "Netherlands", "NOR": "Norway",
    "POL": "Poland", "PRT": "Portugal", "ROU": "Romania", "SRB": "Serbia",
    "SVK": "Slovakia", "SVN": "Slovenia", "SWE": "Sweden", "TUR": "Turkey",
    "MULTI": "EU average", "GBR": "UK (DSIT)",
}

GI = ["googleipsos_ai_app_chatgpt_bard", "googleipsos_ai_app_chatgpt_gemini_claude",
      "googleipsos_genai_tools_or_media"]
d = []
#--- Panel 1: Google/Ipsos past-12-month use, three waves, per country
gi = EST[EST["series_id"].isin(GI) & (EST["country"] != "MULTI")
         & (EST["subgroup_var"] == "overall")]
d.append(pick(gi.index, panel="1"))
#--- Panel 2: Gallup World Poll 2026, weekly or more (derived per country)
gd = EST[(EST["series_id"] == "gallup_ai_freq_daily") & (EST["country"] != "MULTI")]
gw = EST[(EST["series_id"] == "gallup_ai_freq_weekly_excl_daily") & (EST["country"] != "MULTI")]
for iso in sorted(set(gd["country"]) & set(gw["country"])):
    d.append(derive([gd.index[gd["country"] == iso][0], gw.index[gw["country"] == iso][0]],
                    1, "drv_gallup_weekly_" + iso, panel="2"))
#--- Panel 3: Reuters Digital News Report, chatbot for news last week; samples
#    by language (subgroup_var "language") are not country values (D-d6)
dn = EST[(EST["series_id"] == "risj_dnr_chatbot_news_lastweek") & (EST["country"] != "MULTI")
         & (EST["subgroup_var"] == "overall")]
d.append(pick(dn.index, panel="3"))
#--- Panel 4: Eurostat past-3-month use, 2025 and 2026, countries with a 2026
#    value; the UK comes from another survey and is marked apart (D-d5)
eu = EST[(EST["series_id"] == "eurostat_genai_3m") & (EST["subgroup_var"] == "overall")]
in_2026 = set(eu.loc[eu["plot_date"].str[:4] == "2026", "country"])
d.append(pick(eu.index[eu["country"].isin(in_2026)], panel="4"))
d.append(pick(EST.index[EST["series_id"] == "dsit_genai_3m"], panel="4"))
fig_d = pd.concat(d, ignore_index=True)
fig_d["region"] = fig_d["country"].map(REGION)
missing = sorted(set(fig_d.loc[fig_d["region"].isna(), "country"]))
assert not missing, f"countries without a region: {missing}"
fig_d["wave_year"] = fig_d["plot_date"].str[:4]
#--- Google/Ipsos: flag the balanced panel (countries in all three waves)
n_waves = fig_d[fig_d["panel"] == "1"].groupby("country")["wave_year"].nunique()
fig_d["balanced"] = fig_d["country"].map(lambda x: n_waves.get(x, 0) == 3)
fig_d["family"] = fig_d["panel"]
fig_d["label"] = fig_d["country"].where(fig_d["panel"] != "4",
                                          fig_d["country"].map(EURO_NAME))
assert fig_d["label"].notna().all()

# -------------------------------------------------------------------------
# Figure (e): use for information, news and politics by group (D-f1 to D-f6)
# -------------------------------------------------------------------------

#--- One wave of one question per entry: the latest that prints groups
# use, key (short name), series_id, field_end, what it asks
BY_GROUP = [
    ("Any use", "Pew, Feb 2026", "pew_chatbot_use_2026", "2026-02-23",
     "ever use a chatbot"),
    ("Any use", "Census, Nov 2026", "htops_personal_ai_2mo_any", "2026-11-23",
     "personal use, past 2 months"),
    ("Information", "Pew, Feb 2026", "pew_chatbot_purpose_search_2026",
     "2026-02-23", "ever, to search for information"),
    ("Information", "Census, Nov 2026", "htops_personal_ai_2mo_facts",
     "2026-11-23", "to find facts, past 2 months"),
    ("Information", "Quinnipiac, Mar 2026", "quinnipiac_ai_research_topics",
     "2026-03-23", "ever, to research topics"),
    ("News", "Pew, Feb 2026", "pew_chatbot_purpose_news_2026", "2026-02-23",
     "ever, to get news"),
    ("News", "Pew, Aug 2026", "pew_news_aichatbot", "2026-08-30",
     "news often or sometimes"),
    ("Politics and elections", "NCoC, Oct 2026", "ncoc_ai_any_election_task",
     "2026-10-18", "any of 4 election tasks"),
    ("Politics and elections", "Epoch, Nov 2026",
     "epoch_midterm_source_chatbot", "2026-11-27", "midterm information"),
    ("Politics and elections", "Weidenbaum, Oct 2025",
     "wcs_polinfo_pastweek_chatbot", "2025-10-27",
     "political information, past week"),
    #--- Same item; the overall share is stored under its own series
    ("Politics and elections", "Weidenbaum, Oct 2025",
     "weidenbaum_chatbots_political_info", "2025-10-27",
     "political information, past week"),
]

#--- Position of every printed group (D-f2). Age and income sit at the middle
# of their band (years; thousand dollars), so surveys with different bands
# share one axis without being forced into common groups. Open-ended bands are
# closed at age 80 and at 50 thousand dollars above their lower bound.
AGE_MID = {
    "18-24": 21, "18-29": 23.5, "18 - 34": 26, "25-34": 29.5, "30-49": 39.5,
    "35-44": 39.5, "35 - 49": 42, "45-54": 49.5, "50-64": 57, "50 - 64": 57,
    "55-64": 59.5, "65+": 72.5, "65 and above": 72.5,
    "Gen Z": 23.5, "Millennials": 37.5, "Gen X": 53.5, "Baby Boomers": 71,
    "Silent Generation": 84,
}
INCOME_MID = {
    "Under $25K": 12.5, "$25K-$50K": 37.5, "$50K-$75K": 62.5,
    "$75K-$100K": 87.5, "$100K+": 125,
    "Less than $35,000": 17.5, "$35,000 to $74,999": 55,
    "$75,000 to $99,999": 87.5, "$100,000 to $149,999": 125,
    "$150,000 and over": 175,
    "under $50K": 25, "$50K-$100K": 75, "$100K-$200K": 150, "over $200K": 225,
}
#--- Other groups: harmonized label, or None where a group is left out
GROUP = {
    "education": {
        "High school graduate or less": "HS or less",
        "High school or less": "HS or less", "High school": "HS or less",
        "Some college/associate's degree": "Some college",
        "Some college": "Some college", "Less than HS": None,
        "No 4-year college degree": "No 4-year degree",
        "Bachelor's degree or higher": "College degree",
        "4-year college degree": "College degree",
        "College graduate": "College degree", "College+": "College degree",
        "Bachelor+": "College degree"},
    "gender": {"Men": "Men", "Male": "Men", "Women": "Women",
               "Female": "Women"},
    "race": {
        "White": "White", "White alone, not Hispanic": "White",
        "Black": "Black", "Black alone, not Hispanic": "Black",
        "Hispanic": "Hispanic",
        "Hispanic or Latino (may be of any race)": "Hispanic",
        "Asian": "Asian", "Asian alone, not Hispanic": "Asian",
        "Asian (English speakers)": "Asian", "Other": None,
        "Two or more races + Other races, not Hispanic": None},
    "party": {
        "Republican": "Republican", "Rep/Lean Rep": "Republican",
        "Republican/lean Rep.": "Republican", "Democrat": "Democrat",
        "Dem/Lean Dem": "Democrat", "Democrat/lean Dem.": "Democrat",
        "Independent": None},
    #--- Epoch prints the 2024 vote, not party identification (D-f3)
    "other": {"2024 vote: Trump": "Republican",
              "2024 vote: Harris": "Democrat"},
}
MIN_GROUP_N = 100

e = []
for use, survey, series, wave, asks in BY_GROUP:
    rows = EST[(EST["series_id"] == series) & (EST["field_end"] == wave)
               & (EST["base"] == "all") & (EST["value_type"] == "use")
               & (EST["country"] == "USA")]
    part = pick(rows.index, use=use, survey=survey, asks=asks)
    part[["n", "ci_lo", "ci_hi", "ci_source", "question_wording"]] = rows[
        ["n", "ci_lo", "ci_hi", "ci_source", "question_wording"]]
    e.append(part)
fig_e = pd.concat(e, ignore_index=True)


def place(row):
    """Return (block, level, position) of one group; level None = left out."""
    var, printed = row["subgroup_var"], row["subgroup_level"]
    if var == "overall":
        return "all", "All adults", None
    if var == "age":
        #--- "Under 50" repeats two of the four bands
        return "age", printed if printed in AGE_MID else None, AGE_MID.get(printed)
    if var == "income":
        #--- Pew's income tiers have no dollar bounds; they are in the table
        return "income", printed, INCOME_MID.get(printed)
    block = "party" if var == "other" else var
    return block, GROUP[var].get(printed), None


fig_e[["block", "level", "position"]] = [place(r) for r in fig_e.to_dict("records")]
fig_e["party_is_vote"] = fig_e["subgroup_level"].str.startswith("2024 vote")
small = fig_e["n"].astype(float) < MIN_GROUP_N
left_out = fig_e[fig_e["level"].isna() | small]
print("fig e groups left out:\n",
      left_out[["row_id", "survey", "subgroup_level", "n"]].to_string(index=False))
fig_e = fig_e[fig_e["level"].notna() & ~small]
fig_e = fig_e.drop(columns=["country", "base"])

# -------------------------------------------------------------------------
# Save
# -------------------------------------------------------------------------

for name, df in [("plot_a_trends", fig_a), ("plot_b_purposes", fig_b),
                 ("plot_c_demographics", fig_c), ("plot_d_regions", fig_d),
                 ("plot_e_use_by_group", fig_e)]:
    assert df["plot_date"].notna().all(), name
    assert not df.duplicated(["row_id", "panel"] if "panel" in df else ["row_id"]).any(), name
    df.to_csv(DATA / f"{name}.csv", index=False)
    print(f"{name}: {len(df)} rows, {int(df['derived'].sum())} derived")
