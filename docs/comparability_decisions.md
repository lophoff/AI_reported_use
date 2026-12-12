# Comparability decisions

Every call about which survey numbers go on the same line, and why. Row ids
(`pew_003`, `us_118`, ...) point to `data/estimates.csv`, which holds the exact
question wording, base, field dates, sample type and source link of each
number. Decisions marked **[check]** are judgment calls that could reasonably
go another way.

## General rules

**D-01. Only published numbers.** Every value is copied from a public report,
topline, data file or press release. No microdata is used.

**D-02. Derived values are marked.** Where a source prints mutually exclusive
response categories of one question but no net, the net is computed (for
example Pew 2026 weekly-or-more = 4 + 12 + 8 + 10 = 34%). Where a source prints
only the "never" or "no use" share, use is computed as 1 minus that share.
Every derived row has `derived = True` and the formula in `derivation`, and is
drawn as a hollow point.

**D-03. Status.** `verified` = value read from the source page or file.
`to_verify` = taken from a chart read by a tool, a secondary write-up, or
Lucas's source sheet, and not yet matched to the source. Plotted as hollow
points.

**D-04. Plot date.** Field end date where printed. Where only a field window
start is known, start + 45 days (RPS quarters, Gallup workplace, Menlo, NY Fed
SCE, HTOPS). Where only a publication date is known, the publication date.

**D-05. Sample type.** `prob` = probability panel or probability-based sample;
`opt-in` = non-probability online panel with quotas and weights; `mixed` =
probability recruitment topped up with non-probability sample (Verasight,
NY Fed SCE). Opt-in points are triangles.

**D-06. "AI" versus "AI chatbots / genAI".** In figure (a), items that ask
about "AI" or "AI tools" in general (no chatbot examples, or AI products of any
kind) form their own any-use family, "Any AI at all (broad wording)", and are
never joined to the chatbot items (D-a2). Items that mix plans with use or
measure a household, not a person, are left out (D-a3). Gallup World Poll also
asks about AI in general; in figure (d) its panel says so.

## Figure (a): US trends, all adults

**D-a1. Lines.** Solid line = the same question, by the same organization, on
the same base, asked again. Dashed line = a "family" of different but
comparable questions, joined in date order. Different families are never
joined. A dashed line that zigzags shows the gap between wordings, not a
change over time.

**D-a2. Any use: three families.**
- *ChatGPT, ever or past year:* Pew ChatGPT any purpose (Mar 2023), Pew "ever
  used ChatGPT" (2023, 2024, 2025, solid), Pew 2026 ChatGPT in its list of
  chatbots "do you ever use" (44%; Pew plots it as the continuation but the
  wording changed), PRL/YouGov ChatGPT in the past 12 months (42%, opt-in).
- *Any AI chatbot or genAI tool, ever / past year / current:* AP-NORC (Oct
  2023), NY Fed SCE genAI ever (Feb 2024, 31%, mixed sample), Elon (Apr 2024),
  Pew (Aug 2024), Elon (Jan 2025), Brookings/NORC "currently use genAI" for any
  personal purpose (Jun 2025, 57%), Google/Ipsos US (2023, 2024, 2025 genAI
  item), Pew (Feb 2026), PRL/YouGov any of nine listed chatbots and assistants
  in the past 12 months (66% = 1 - 34% "none of the above", derived; the 66%
  in `01_survey`). **[check]** Levels still differ by survey at the same date
  (Google/Ipsos 40% vs Brookings 57% vs PRL 66%), so this line still zigzags.
- *Any AI at all (broad wording):* Google/Ipsos 2025 "any AI tool or
  application" (54%), Menlo Ventures / Morning Consult "used AI in the past 6
  months" (2025 61%, 2026 64%, opt-in, solid; wording not printed), Gallup World
  Poll US 2026 ever used AI (68%, adults 15+, derived = daily + weekly +
  monthly or less). **[check]**

**D-a3. Left out of any-use.** SCSP/Gallup Jun 2026 (51%; a frequency
threshold, "at least sometimes", not any use); Quinnipiac 2025-26 ("never" is
volunteered and DK/NA is 4-11%, so 1 - never is not a clean any-use rate);
Census HTOPS Jun 2025 (household measure, secondary source, not checked);
Gallup/Telescope Dec 2024 (past 7 days, any AI-enabled product); AP-NORC Oct
2026 "used or plan to use" (mixes plans with use). PRL/YouGov field dates are
not printed on the report page; 2026-03-01 is the placeholder from Lucas's
source sheet. **[check]**

**D-a4. RPS (Real-Time Population Survey).** Opt-in, ages 18-64, includes work
use. Its own family, never joined to the probability family.

**D-a5. Weekly family (probability samples).** Elon Jan 2025 weekly-or-more
(derived from the frequency categories printed in its release), Pew Feb 2026
weekly-or-more (derived), Ipsos/Epoch Mar 2026 past week (50%), Elon May 2026
past week (65%), Ipsos/Epoch Oct 2026 personal use in the past 7 days (derived
as 1 minus "no personal use"; work-only use counts as no use here). RISJ
weekly genAI use (US, opt-in; 31%, 36%, 49%) and RPS non-work use last week
(opt-in, 18-64) are separate families. Gallup World Poll US weekly-or-more
(44.8%) is left out of the weekly panel: it asks about AI in general, and the
weekly panel has no broad-wording family yet (the any-use panel does, D-a2);
it appears in figure (d). **[check]** "Weekly or more" and "in the past week"
are treated as the same family.

**D-a6. Politics.** Two families. (1) "Use AI to learn about politics, any
frequency": Verasight Sep 2025 (47%, derived as 1 minus "never"), Verasight
Mar 2026 (44%, derived as 1 minus "never use chatbots for this" in a reasons
item; different wording), PRL/YouGov Mar 2026 (39%, opt-in, at least rarely).
Verasight Sep 2025 weekly-or-more (24%, derived) stands alone. (2) "Election,
candidate or ballot information": Pew Feb 2024 (2%, ChatGPT for 2024 election
information), Mernyk et al. (13.9%, ever used a chatbot to learn about the
ballot, opt-in), NCoC Oct 2026 (14% then 25%, learning about candidates, two
waves, solid), Pew Oct 2026 (8%, chatbots for 2026 election information).
**[check]** Whether the two families should be one.

**D-a7. News.** Pew news-platform item, any frequency (25% Aug 2025, 35% Aug
2026, derived as 1 minus "never"; the stricter often/sometimes net is 9% and
15%). This matches the 25% used in `01_survey` fig_chatbot_use_trends. Pew 2026
purpose list "ever used a chatbot to get news" (13%) is a different question
and stands alone. RISJ genAI for news in the past week (US, 8%, 9%, 12%; the
2024-25 values re-stated in the 2025 report and not yet checked) and DNR 2026
US (6%) form an opt-in past-week family. PRL/YouGov "AI for news in a typical
week" (46%, any frequency including less than once a week) stands alone.
**[check]** The RISJ 2024 report printed 10% for the US under its own coding;
the 2025 report re-states 2024 as 8%. The re-stated value is used.

## Figure (b): purposes among users

**D-b1. Base.** Every point is a share of AI users, not of all adults. Color
shows the base: ever users or past-week users (Elon 2026). Pew 2026 and
Google/Ipsos 2024 work items are asked of employed users only (marked in the
label).

**D-b2. Elon pools news and political information** in one item. It is shown
in both the politics and news panels, labeled as such.

**D-b3. Left out.** Google/Ipsos 2025 purpose items (base not printed; the
values exceed the any-use share, so the base cannot be all adults). Learning
and search items (not asked for). Weekly use for a purpose among weekly users:
no source prints it.

## Figure (c): demographics

**D-c1. Lines join only within one organization.** Pew ChatGPT 2023-25 (solid)
then Pew AI chatbots 2026 (dashed). Elon and Ipsos/Epoch are not joined to Pew,
because their levels differ too much by wording.

**D-c2. Group harmonization.** Age 18-29, 30-49, 50-64, 65+; Ipsos/Epoch's
30-44, 45-59 and 60+ are plotted with the nearest band (noted on the figure).
Education: high school or less, some college, college+; Pew 2025's bachelor's
only (51%) stands for college+, and its postgraduate value (52%) is dropped;
Ipsos/Epoch's "high school" stands for high school or less and its "less than
high school" is dropped. **[check]** Party: Pew counts leaners, Elon does not;
independents dropped.

**D-c3. Weekly row.** Only 2026 cross-sections exist (Elon May 2026, its
breakdowns not yet checked; Ipsos/Epoch Oct 2026, derived). No weekly trend by
group can be drawn yet.

## Figure (d): US vs regions

**D-d1. One source per panel; sources are never pooled.** Google/Ipsos
(2023-2025 trend, past-12-month use), Gallup World Poll 2026 (weekly or more,
derived as daily + weekly), Reuters Institute DNR 2026 (AI chatbots for news in
the last week).

**D-d2. Regions.** United States; Canada & Oceania; Europe (incl. UK, Russia,
Ukraine, the Balkans and Turkey); Asia (incl. Central Asia and Afghanistan);
Latin America; Middle East & North Africa (incl. Israel and Palestine);
Sub-Saharan Africa. **[check]** Turkey and Russia are coded Europe.

**D-d3. Google/Ipsos sample caveat.** The US sample is a probability panel;
every other country is an online panel, and the 2023 report says the Brazil,
India, Mexico, South Africa and UAE samples cover only the online population
(hollow points). Online panels likely overstate use, so the US sitting lowest
in this panel may partly reflect the sample, not the country. Gallup, which is
probability-based everywhere, puts the US (45%) near the top. **[check]**

**D-d4. Region value.** Unweighted mean of the countries each source covers;
the Google/Ipsos trend uses only the 15 countries in all three waves. Regions
with one or two countries are labeled with the count.
