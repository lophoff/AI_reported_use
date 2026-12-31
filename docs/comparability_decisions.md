# Comparability decisions

Every call about which survey numbers go on the same line, and why. Row ids
(`pew_003`, `us_118`, ...) point to `data/estimates.csv`, which holds the exact
question wording, base, field dates, sample type and source link of each
number. Decisions marked **[check]** are judgment calls that could reasonably
go another way.

## General rules

**D-01. Published numbers, with two exceptions.** Values are copied from a
public report, topline, data file or press release. Two sources publish data
files instead of the percentages needed here, so
`code/00_compute_from_raw.py` computes them: Epoch AI / Ipsos (respondent-level
files for March, October and November 2026) and the Census Bureau's Household
Trends and Outlook Pulse Survey (weighted counts and their standard errors for
June 2025, September 2026 and November 2026).

**D-02. Derived values are marked.** Where a source prints mutually exclusive
response categories of one question but no net, the net is computed (for
example Pew 2026 weekly-or-more = 4 + 12 + 8 + 10 = 34%). Where a source prints
only the "never" or "no use" share, use is computed as 1 minus that share.
Every derived row has `derived = True` and the formula in `derivation`, and is
drawn as a hollow point.

**D-03. Status.** `verified` = value read from the source page or file.
`to_verify` = taken from a chart read by a tool, a secondary write-up, or
an earlier source list, and not yet matched to the source. Plotted as hollow
points. A share printed as a number on a chart counts as read from the source once
the label and the number have been matched on the page itself; a value estimated
from the length of an unlabeled bar does not. As of December 2026 every US row is
`verified`; the remaining `to_verify` rows are values for other countries and
multi-country averages.

**D-04. Plot date.** Field end date where printed. Where only a field window
start is known, start + 45 days (RPS quarters, Gallup workplace, Menlo, NY Fed
SCE, HTOPS). Where only a publication date is known, the publication date.

**D-05. Sample type.** `prob` = probability panel or probability-based sample;
`opt-in` = non-probability online panel with quotas and weights; `mixed` =
probability recruitment topped up with non-probability sample (Verasight,
NY Fed SCE). Opt-in points are triangles in figures (a) and (b); in figure (c)
the shape shows the survey. Rutgers NAIOM and CHIP50 (PureSpectrum panels) and
the University of South Carolina tracker (Qualtrics, then Dynata panels) are
coded opt-in. The first South Carolina reports call their sample
probability-based, but the respondents come from online panels. **[check]**

**D-06. "AI" versus "AI chatbots / genAI".** In figure (a), items that ask
about "AI" or "AI tools" in general (no chatbot examples, or AI products of any
kind) form their own any-use family, "Any AI at all (broad wording)", and are
never joined to the chatbot items (D-a2). Items that mix plans with use or
measure a household, not a person, are left out (D-a3). Gallup World Poll also
asks about AI in general; in figure (d) its panel says so.

**D-07. People who leave the whole question blank count as non-users.** Any use
is 1 minus "none" or "never" minus the no-answer share. It is applied wherever
the source prints the no-answer share (`no_answer` column): Epoch AI / Ipsos
(0.5% to 1.2%), Ipsos December 2026 (1%), Census (1.5% in June 2025, 6.1% in
September 2026, 5.8% in November 2026). Census is the case where it matters:
November 2026 is 60.5% this way and 64.3% among those who reported. Verasight
has no blanks, and Pew's printed categories add up to 100. PRL/YouGov does not
print its skipped share.

**D-08. Intervals.** `ci_lo` and `ci_hi` hold a 95% interval, written by
`code/06_add_intervals.py`; `ci_source` says where it comes from. In order of
preference: an interval printed by the source; the standard error of the figure
(share +/- 1.96 SE); the published margin of error, turned into an effective
sample size and then a Wilson interval; the sample size alone, as if the sample
were simple random. The last kind is too narrow for weighted and opt-in samples.
Published margins are used as printed: some include the design effect and some
do not (`moe_note`), so two surveys' intervals are not always comparable. A row
with no n, margin or standard error has no interval, and no n is estimated.
Subgroup rows use the subgroup's own n or margin. For Census sums of answers,
the standard errors are combined as if independent, because no covariance is
published. For opt-in samples an interval shows only the variation expected from
the sample size. It does not cover error from who chooses to join the panel.

**D-09. `category` and `value_type`.** `category` says what the use was for,
judged from the question wording: general use, work, personal, news, politics,
election, therapy or companionship, health, learning, entertainment, information
search, shopping, other. Elon's joint item on news and political information is
under news. NCHS's "AI chatbot or companion" item is under general use.
`value_type` says what the number is: `use`; `non-use` (share who did not);
`single category` (one answer option of a scale, not cumulative); `plans` (have
used or plan to use); `household use` (anyone in the household); `contact or
comparison` (noticing AI, or one tool against another); `superseded` (the source
later revised the figure for the same wave). Only `use` rows compare with each
other.

**D-10. Census wording.** June 2025 asks whether anyone in the household used an
AI tool, so it is not comparable with 2026. September and November 2026 ask about
personal use, outside work, in the past two months. September's questionnaire
says "AI"; the published tables relabel it "Super Intelligence". November's
questionnaire introduces the tools as "Super Intelligence, formerly referred to
as Artificial Intelligence or AI", with a new definition. The rise from 56.9% to
60.5% may therefore partly reflect wording. **[check]**

**D-11. Left out.** Two AP-NORC / USAFacts figures on "daily use of AI-powered
search results" (15% and 7%) were removed: the 2026 topline has no such use
question and prints 15% for trust in that source. Figures seen only in news
write-ups of someone else's poll, or with an unclear base, are not in the file.

**D-12. Figures a source revised.** When a source reissues the same wave with new
values, the latest edition is used. Work use by group in the Real-Time Population
Survey (`us_156` to `us_164`, August and November 2024 pooled) follows Figure 3 of
the October 2025 revision of Bick, Blandin and Deming
([doi.org/10.20955/wp.2024.027](https://doi.org/10.20955/wp.2024.027)). The
authors reweighted the 2024 waves because asking about awareness first had
understated use, which raises the shares by 5 to 7 points over the February 2025
version (NBER w32966, Figure 5):

| Group | February 2025 | October 2025 |
|---|---|---|
| Men | 29.1 | 35.0 |
| Women | 21.6 | 29.0 |
| 18-29 | 28.7 | 34.6 |
| 30-39 | 31.0 | 36.9 |
| 40-49 | 30.5 | 35.7 |
| 50-64 | 17.5 | 22.6 |
| Less than college | 18.1 | 23.7 |
| Bachelor's | 36.2 | 41.1 |
| Graduate degree | 41.1 | 47.5 |

The February 2025 column was read from that file's text, not matched on the page, and
is shown only for reference. The revised values agree with the FRED series for the
same two waves (33.3% and 31.0% of workers overall), which already carry the
adjustment.

## Figure (a): US trends, all adults

**D-a1. Lines.** Solid line = the same question, by the same organization, on
the same base, asked again. Dashed line = a "family" of different but
comparable questions, joined in date order. Different families are never
joined. A dashed line that zigzags shows the gap between wordings, not a
change over time.

**D-a2. Any use: five families** (plus RPS, D-a4).
- *ChatGPT, ever or past year:* Pew ChatGPT any purpose (Mar 2023), Pew "ever
  used ChatGPT" (2023, 2024, 2025, solid), Pew 2026 ChatGPT in its list of
  chatbots "do you ever use" (44%; Pew plots it as the continuation but the
  wording changed), PRL/YouGov ChatGPT in the past 12 months (42%, opt-in).
- *Any AI chatbot or genAI tool, probability or mixed samples (ever / past year
  / current):* AP-NORC (Oct 2023), USC Understanding America Study (Sep-Oct
  2023 and Apr-Jul 2024, 17.8% then 23.6%, solid), NY Fed SCE genAI ever (Feb
  2024, 31%, mixed sample), Elon (Apr 2024), Pew (Aug 2024), Elon (Jan 2025),
  Poynter/Minnesota (Mar 2025, 44%, derived), Brookings/NORC "currently use
  genAI" for any personal purpose (Jun 2025, 57%), Google/Ipsos US (2023, 2024,
  2025 genAI item), Pew (Feb 2026). Levels still differ by survey at the same
  date (Google/Ipsos 40% vs Brookings 57%), so this line still zigzags.
- *Any AI chatbot or genAI tool, opt-in samples:* Rutgers NAIOM (Oct-Nov 2024,
  Jul-Aug 2025, Jul-Aug 2026; 50%, 62%, 72%, solid), CHIP50 (Apr-Jun 2025, 50%),
  PRL/YouGov any of nine listed chatbots and assistants in the past 12 months
  (66% = 1 - 34% "none of the above", derived; the 66% in `01_survey`).
- *Any AI chatbot or virtual companion:* NCHS (Feb-Mar 2026, 34.5%). See D-a8.
- *Any AI at all (broad wording):* Google/Ipsos 2025 "any AI tool or
  application" (54%), Menlo Ventures / Morning Consult "used AI in the past 6
  months" (2025 61%, 2026 64%, opt-in, solid; wording not printed), Gallup World
  Poll US 2026 ever used AI (68%, adults 15+, derived = daily + weekly +
  monthly or less), Ipsos Dec 2026 "actively use AI in your own daily life, for
  work or personal use" (68%, derived from the frequency categories).
  **[check]**

**D-a3. Left out of any-use.** SCSP/Gallup Jun 2026 (51%; a frequency
threshold, "at least sometimes", not any use); Quinnipiac 2025-26 ("never" is
volunteered and DK/NA is 4-11%, so 1 - never is not a clean any-use rate);
Census HTOPS Jun 2025 (household measure, secondary source, not checked);
Gallup/Telescope Dec 2024 (past 7 days, any AI-enabled product); AP-NORC Oct
2026 "used or plan to use" (mixes plans with use). PRL/YouGov field dates are
not printed on the report page; 2026-03-01 is a placeholder. **[check]**

**D-a4. RPS (Real-Time Population Survey).** Opt-in, ages 18-64, includes work
use. Its own family, never joined to the probability family.

**D-a5. Weekly family (probability or mixed samples).** NY Fed SCE Feb 2024 at
least once a week (13.7%, mixed sample, as reweighted to individuals by
Loschiavo et al.; the same survey as the 31% any-use point, which uses the NY
Fed's own weights), Elon Jan 2025 weekly-or-more (derived from the frequency
categories printed in its release), Poynter/Minnesota Mar 2025 daily or weekly
(19%, derived), Pew Feb 2026 weekly-or-more (derived), Ipsos/Epoch Mar 2026
past week (50%), Elon May 2026 past week (65%), Ipsos/Epoch Oct and Nov 2026
personal use in the past 7 days (59.1% and 61.2%, computed from the
respondent-level files; work-only use counts as no use here). Personal or work
use is 61.9% and 64.6%; it is in `data/estimates.csv` but not plotted, because it
combines two questions where March asked one. RISJ weekly genAI use (US, opt-in; 31%, 36%, 49%) and
RPS non-work use last week (opt-in, 18-64) are separate families. Gallup World
Poll US weekly-or-more (44.8%) is left out of the weekly panel: it asks about
AI in general, and the weekly panel has no broad-wording family yet (the
any-use panel does, D-a2); it appears in figure (d). **[check]** "Weekly or
more" and "in the past week" are treated as the same family.

**D-a6. Politics.** Four families and three single points. (1) "Use AI to learn
about politics, any frequency": Verasight Sep 2025 (47%, derived as 1 minus
"never"), Verasight Mar 2026 (44%, derived as 1 minus "never use chatbots for
this" in a reasons item; different wording), PRL/YouGov Mar 2026 (39%, opt-in,
at least rarely). Verasight Sep 2025 weekly-or-more (24%, derived) stands
alone. (2) "Election, candidate or ballot information": Pew Feb 2024 (2%,
ChatGPT for 2024 election information), Mernyk et al. (13.9%, ever used a
chatbot to learn about the ballot, opt-in), NCoC Oct 2026 (14% then 25%,
learning about candidates, two waves, solid), Pew Oct 2026 (8%, chatbots for
2026 election information), Epoch AI Nov 2026 (11%, AI chatbot as a source of
information about the midterms, opt-in, asked after the election). (3) "Politics, weekly or more (opt-in)": University
of South Carolina, Nov 2024 (35%) and Nov 2026 (36%). The question is the same,
but the panel provider changed from Qualtrics to Dynata and the report asks for
caution across that change, so the two waves are joined by a dashed line, not a
solid one. The item also covers "matters of public interest", which is broader
than Verasight's. (4) "Politics, picked from a topic list (opt-in)": Rutgers
NAIOM, any time (19% in 2025 and 2026, solid). Ticking politics in a list of
topics is a different format from a question about how often, so it is not
joined to family (1). Two prompted lists are broader than one election question
and stand alone: Epoch AI Nov 2026, used any AI to research at least one of eight
election topics (27%, opt-in; 16 points above the source item in the same
survey), and Verasight Sep 2026, used any of a list of named AI tools "to learn
about politics for the election" (37.9%). **[check]** Whether these families
should be fewer.

**D-a7. News.** Pew news-platform item, any frequency (25% Aug 2025, 35% Aug
2026, derived as 1 minus "never"; the stricter often/sometimes net is 9% and
15%). This matches the 25% used in `01_survey` fig_chatbot_use_trends. Pew 2026
purpose list "ever used a chatbot to get news" (13%) is a different question
and stands alone. RISJ genAI for news in the past week (US, 8%, 9%, 12%; checked
against the interactive charts and sample tables in the 2025 and 2026 reports; no
public respondent-level data were found) and the DNR US (6.8% in 2025, 6.4% in 2026)
form an opt-in past-week family, with the University of South Carolina
item on chatbots for news in the past week (Nov 2026, 14%). PRL/YouGov "AI for
news in a typical week" (46%, any frequency including less than once a week)
stands alone. **[check]** The RISJ 2024 report prints 10% for the US for a
different item, getting the latest news with no time frame; the 2025 report
gives 8% for 2024 on the past-week item. The past-week value is used.

**D-a8. Sample type and the chatbot family.** The chatbot family is split into
probability or mixed samples and opt-in samples, as the weekly panel already
is. On one shared line, each step would mix a change over time with a change of
sample type. The gap between the two is not constant: in early 2025 they
overlap (opt-in 50%, probability 44% to 57%), and in 2026 the opt-in surveys
are higher (66% and 72%, against 49% for Pew). PRL/YouGov is in the opt-in
family. NCHS asks "have you ever used an AI chatbot or companion" after
describing tools that "talk to people", with Wysa and Replika next to ChatGPT
as examples. That is a different idea from the other items, so it stands alone.
It is 14 points below Pew's chatbot item from about the same time (49%); the
wording may explain part of that, but no source tests it. **[check]** Rutgers'
any-use share counts the same five tools in every wave; its earlier reports
print 53% (2024) and 68% (2025) on wider tool lists.

## Figure (b): purposes among users

**D-b1. Base.** Every point is a share of AI users, not of all adults. Color
shows the base: ever users, past-week users (Elon 2026) or ChatGPT users only
(Rutgers NAIOM 2024: politics 29%, entertainment 42%, opt-in). Pew 2026 and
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
then Pew AI chatbots 2026 (dashed). Rutgers NAIOM 2024-26 and USC 2023-24 repeat
one question each (solid). No survey is joined to another, because their levels
differ too much by wording and sample.

**D-c2. Group harmonization.** Age 18-29, 30-49, 50-64, 65+; Ipsos/Epoch's
30-44, 45-59 and 60+ are plotted with the nearest band (noted on the figure).
Education: high school or less, some college, college+; Pew 2025's bachelor's
only (51%) stands for college+, and its postgraduate value (52%) is dropped;
Ipsos/Epoch's "high school" stands for high school or less and its "less than
high school" is dropped. The same rules apply to the academic surveys: Rutgers'
18-24, 25-44 and 45-64 and Poynter's 30-44, 45-59 and 60+ go with the nearest
band; their "high school graduate" stands for high school or less, and their
bachelor's-level group for college+ (less than high school and postgraduate are
dropped). USC's age groups are not plotted, because it prints 30-39 and 40-49
apart; they are in `data/estimates.csv`. **[check]** Party: Pew and USC count
leaners, Elon does not, Rutgers does not say; independents dropped.

**D-c3. Weekly row.** Three surveys exist (Poynter/Minnesota Mar 2025;
Elon May 2026; Ipsos/Epoch Oct and Nov 2026).
Only Ipsos/Epoch repeats a weekly item by group, five weeks apart.

## Figure (d): US vs regions

**D-d1. One source per panel; sources are never pooled.** Google/Ipsos
(2023-2025 trend, past-12-month use), Gallup World Poll 2026 (weekly or more,
derived as daily + weekly), Reuters Institute DNR 2026 (AI chatbots for news in
the last week, D-d6), Eurostat 2025 and 2026 (Europe only, D-d5).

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

**D-d5. Europe by country.** Eurostat's yearly survey on ICT use asks people
aged 16-74 whether they used a generative AI tool in the past three months:
32.7% in the EU in 2025 and 47.9% in 2026. The two years share a panel because
the published definition, reference period and age range are the same, and
because Eurostat flags a break in 2026 for the reasons for not using AI but not
for use. The 2025 model questionnaire is public; the 2026 one was not found, so
identical wording is not confirmed. **[check]** Shown are the countries with a
2026 value (Montenegro has no 2025 value). The values are in the middle of their
reference year in `data/estimates.csv`, because field dates differ by country.
Country values come from the open copy of table isoc_ai_iaiu at
[datasets/generative-ai-use-europe](https://github.com/datasets/generative-ai-use-europe).

The UK is not in the Eurostat survey. Its point (59%) is from the government's
Public Engagement Survey, November 2025 to March 2026: also the past three
months, but ages 16 and over and other wording. It has its own marker, stands
apart from the ranking and is not joined to anything.

**D-d6. Reuters country values.** The Digital News Report prints AI chatbot use
for news for selected countries only, in whole percentages. Shen, Ko, Cho and
Fletcher (2026, [arXiv 2612.00847](https://arxiv.org/abs/2612.00847)) use the
same survey and print every country for 2025 and 2026 with one decimal. Their
design-weighted shares before age standardization are used here, because they
match what the report prints: all 24 values that were already in
`data/estimates.csv` agree within rounding. They replace those values, so each
survey and country has one row per year. The question is the same in the 2025
and 2026 questionnaires: used in the last week as a source of news, "Generative
AI chatbots to get news such as ChatGPT, Gemini, or Perplexity".

- *English-speaking samples.* India, Kenya, Nigeria and South Africa stand for
  younger English speakers online, not the national population, and Kenya and
  Nigeria only cover ages 18 to 50. They are drawn as crosses and left out of
  the region means, so Sub-Saharan Africa has no mean in this panel.
- *Two languages.* Belgium, Canada, Malaysia, the Philippines and Switzerland
  are printed by language, without sample sizes, so no country value is
  computed. The language samples are in the data (`subgroup_var` "language") but
  not in the figure. Belgium, Malaysia and Switzerland keep the rounded 2026
  value from the report's chart (hollow, not yet checked); Canada and the
  Philippines have none.
- *Left out.* Kenya in Swahili (53 people) and India in Hindi (227 people).
- *Sample sizes* come from the report's
  [methodology page](https://reutersinstitute.politics.ox.ac.uk/digital-news-report/2026/methodology).
  India and Kenya have none, because the page counts both languages together.

## Figure (e): use by kind of use and group

**D-f1. Surveys.** Four kinds of use: any use, information, news, politics and
elections. For the last three, the latest wave of every question asked of all US
adults that prints at least two kinds of group; for any use, Pew and Census. Ten
questions from seven surveys:
- *Any use:* Pew Feb 2026 (ever use a chatbot), Census Nov 2026 (personal use,
  past two months).
- *Information:* Pew Feb 2026 (ever, to search for information), Census Nov 2026
  (finding factual information, past two months), Quinnipiac Mar 2026 (ever,
  researching topics).
- *News:* Pew Feb 2026 (ever, to get news), Pew Aug 2026 (often or sometimes;
  Pew prints groups for this net, not for "at least rarely").
- *Politics and elections:* NCoC Oct 15-18, 2026 (any of four election tasks),
  Epoch Nov 2026 (source of information about the midterms), Weidenbaum Center
  Oct 2025 (political information in the past week; only two age groups and
  party printed).

More surveys print any use by group (Elon, Epoch/Ipsos, Rutgers and others);
figure (c) has them. Pew and Census are used here because both also ask about
information in the same wave. **[check]** Pew's October 2026 election item (11%
under 50, 4% at 50 or older) prints age only and is left out.

**D-f2. Age and income are placed, not regrouped.** Every survey prints other
bands. Each mark sits at the middle of its own band (years, thousand dollars), so
no band is forced into another survey's. Open-ended bands are drawn as if they
ended at age 80, or 50 thousand dollars above their lower bound. Quinnipiac's
generations are placed by birth year. Pew's income tiers have no dollar bounds
and appear in the table only. This differs from figure (c), which assigns the
nearest band (D-c2).

**D-f3. Other groups.** Education: Epoch's "high school" stands for high school
or less, as in D-c2; Quinnipiac prints only with and without a four-year degree.
Party: Pew and NCoC count leaners, Quinnipiac and Weidenbaum do not say so.
Epoch prints no party identification, so its 2024 vote (Trump, Harris) is shown
in its place. That compares voters, not adults. Independents, other
races and people with less than high school are not drawn.

**D-f4. Small groups and intervals.** Groups of fewer than 100 people are left out
(Epoch's Asian adults, n = 67). A group has an interval only if the source prints
its sample size, margin or standard error (D-08). NCoC, Quinnipiac and Pew's
August fact sheet do not. NCoC states that its margin is about 5 points for a
group of 500 and 10 for one of 120, so its smaller gaps should not be read as
differences.

**D-f5. Two sources computed or read from data files.** Census prints weighted
counts by group; `code/00_compute_from_raw.py` turns "finding factual
information" into shares, as it already did for any use. Epoch's results by
group come from the results file on its polling page, with the published
standard errors; its own intervals are 90%. The overall value stays the rounded
11% printed in the report (11.35% in the file).

**D-f6. Where surveys disagree.** For information, Pew falls from 54% at ages
18-29 to 20% at 65 and over, while Census is almost flat (36% to 34%). Census also
has Black and Hispanic adults below White adults, and Pew does not. The questions
differ ("search for information" against "finding factual information", ever
against the past two months, chatbots against AI tools), and the data here cannot
say which difference matters.

## Tables

**D-t1. Trends (`tab_use_trends`).** One row per question that one organization
asked at least twice, six months or more apart, of US adults, with the wording
printed. All such questions in `data/estimates.csv` on any use, weekly use,
information, news, politics and elections are in, apart from these: a second
version of the same question (for example ChatGPT alone, or daily use, beside any
use), samples of voters or of one generation, thresholds other than any, weekly or
the only one printed, and wording that is not printed or known only as a paraphrase
(Deloitte, SurveyMonkey, Menlo, Center for Campaign Innovation). RPS (ages 18-64)
and Reuters (online adults) are kept and labeled. The
two NCoC waves are two weeks apart and are kept as the only repeated election
item from a probability sample. Census and Epoch/Ipsos personal use, repeated
within six weeks in fall 2026, are out. The change is the latest wave minus the
first; waves are treated as independent samples. A mark shows where something
other than the date changed. **[check]**

**D-t2. Use by group (`tab_use_by_group`).** The rows of figure (e). A survey's own
band is printed in the cell where it differs from the row. Gaps between two groups
treat them as independent samples. The age gap uses the youngest band and 65 and
over (Quinnipiac: Gen Z and Baby Boomers); the income gap the highest and lowest
band.

**D-t3. Sources (`tab_survey_sources`).** One entry per organization, kind of use and
wording, for every survey in the other two tables.

## Interactive chart: every US figure

**D-e1. Lines, one question at a time.** The chart shows every US row, so
neighboring marks usually come from different questions, and the page opens
without lines. A reader can follow one question that was asked more than once.
Its line is drawn and the other marks fade, also while the pointer is on one of
its marks. `code/07_interactive_chart.py` finds these questions and prints how
many there are.
- *What counts as one question:* the same `series_id`, base, frequency, reference
  period, type of number and subgroup. "Any use" and "daily" from one item are two
  lines, and each age group has its own.
- *What a line may join:* neighboring waves with the same wording, the same people
  and the same type of sample. Where one of these changed, the waves stay
  highlighted but are not joined, and the page says what changed. A question can
  therefore have two separate lines, or none (all Census items, D-10). This is
  stricter than the dashed lines of figure (a), which join comparable questions,
  and than `tab_use_trends`, which keeps such changes and marks them.
- *Same wording:* lead-ins, word order and "AI" for "artificial intelligence (AI)"
  do not count as a change (`MINOR_EDITS`). A change in the examples or tools
  named, or in the answer scale, does (Ipsos 2026, Echelon August 2026, Navigator
  August 2026, YouGov December 2023).
- *Same people:* US adults and US adult citizens are kept apart, as are adults and
  registered voters. Gallup's Gen Z ages 13-28 in 2025 and 14-29 in 2026 are the
  same birth years and are joined. **[check]**
- *Changes known only from the notes:* Epoch AI / Ipsos counted days of use per
  service in August 2026, and YouGov showed each person 15 of 23 items in April
  2026. Neither is joined to the earlier waves (`CHANGED`).
- *Dashed line:* one organization repeats the figure, but the wording of at least
  one wave is not printed, is known only as a paraphrase or was not confirmed
  (Gallup's work item, SurveyMonkey, Menlo, Deloitte and others). A solid line has
  printed wording for every wave.
- *Not found by the rule:* repeats kept under two `series_id` values because the
  survey provider changed, such as the University of South Carolina politics item
  (D-a6).

**D-e2. Three things must not be confused, so each has its own mark.** Filled =
share of everyone surveyed; hollow = share of workers or another subset; hollow
with a dot = share of AI users only. A slash marks a number that is not a share
who use AI (`value_type` other than `use`): never-use shares, single answer
options, contact or comparison items, plans, use by anyone in the household
(never shown as personal use), and figures the source later revised. A dashed
ring marks figures with `status = to_verify`, not yet checked against the source.

**D-e3. Starting view.** Overall results, asked of everyone or of workers,
`value_type = use`. Everything else is one click away, and the page says how
many figures are showing. **[check]**

**D-e4. Colors.** Thirteen categories are more than a reader can tell apart, so
learning, entertainment, information search, shopping and other share one color
and keep their own names in the details and a filter. The nine colors were
chosen so that every pair stays apart (OKLab distance x 100 of at least 15 in
normal vision and at least 8 under simulated protanopia and deuteranopia), on
the light and the dark page.

**D-e5. How often.** "Any use" pools ever, past-year, past-3-month and
any-frequency items; the details show each item's own period. Thresholds such as
"often or sometimes", and items with no printed period, are "Other or not
stated". **[check]**

**D-e6. Error bars.** Read from `ci_lo` and `ci_hi`; a row without them is
drawn without a bar and says so. The details show `ci_source` and the
pollster's note on its margin. Some bars assume simple random sampling, which
is too narrow for a weighted sample. Opt-in samples are not random draws, so
their bars show only the variation expected from the sample size and leave out
error from who chooses to join the panel. The page says both.

**D-e7. Who was asked.** `population` is free text, so
`code/07_interactive_chart.py` sorts each text into one of eight groups (`WHO`).
The page filters on the group and prints the full text beside it. A question put
only to workers (`base` = `workers`) counts as workers, whatever the survey's
population. An age group within a survey of adults is a subgroup, not a survey of
that group: it stays under adults and has its own filter ("Results for"). A text
that is not in the list goes under other, and the script prints it.

| Group | Population texts |
|---|---|
| Adults | US adults (18+, 18-64, 18-49, 15+), adult residents and citizens, online adults, household heads (NY Fed), adults who use generative AI |
| Voters | Registered voters, likely voters, 2026 voters, and US adults weighted to registered voters (Epoch AI / Blue Rose) |
| Workers | Workers, employees and employed adults, voters or consumers |
| Teens and children | Ages 13-17, ages 9-17, middle and high school students |
| Teens and young adults | One figure for both: ages 12-21, 13-24, 14-22, and Gen Z (13-28, 14-29) |
| Young adults | Ages 18-24 and 18-30 |
| Adults 50 and over | Ages 50+ and 50-97 |
| Other | Ages 12+ or 13+ in one figure; Black adults, LGBTQ+ young people, college students and Prolific users, who are limited by something other than age, work or voting; and texts that do not say clearly who was covered ("US consumers", "Americans") |

**[check]** Gallup World Poll's adults start at 15, and a survey of ages 18-49 or
18-64 leaves out older adults; both are under adults, with the ages in the details.

**D-e8. Links and downloads.** The part of the page's address after `#` holds
whatever differs from the opening view, in words, so a link still works after
figures are added. The download holds the figures shown, one per row, with the
question, dates, population, sample, interval and its basis, notes and source
link, and the name of the repeated question where there is one.

## Therapy, mental health, emotional support and companionship

**D-s1. What the category holds.** `therapy or companionship` covers use of AI for
one's own mental health or emotional wellbeing, for therapy, and for friendship or
romance. Asking for advice on a personal matter or a relationship, and casual
conversation, is `personal`. An item that pools physical and mental health
(West Health-Gallup) stays under `health`.

**D-s2. These items are not one series.** The questions differ in what they name
(information, support, therapy, confiding, a friend, a romantic partner), in the
period (ever, past year, past 30 days) and in the tool (any AI, chatbots, apps made
for companionship). In one YouGov poll 6% have used AI for therapy and 14% for
companionship. Each wording keeps its own `series_id` and no two are joined.
Verasight repeated its question word for word in September 2025 and December
2025, so both waves share a `series_id`. RAND asked again in November 2025, but the wording could not be
confirmed as identical, so it has a separate `series_id`.

**D-s3. Main figures or full view.** The starting view (D-e3) follows from `base`,
so a survey is kept out of it by stating who was asked:
- Asked of AI users only: American Psychological Association (four items), Iowa,
  Elon January 2025 and May 2026, Stanford, Common Sense Media 2026.
- Base not printed: Google/Ipsos, for the reason in D-b3.
- A narrower group than the population named: Secret Soulmates (people dating,
  engaged or married), Surgo/JED (youths who report mental health struggles).
- Not nationally representative by the source's own account, or recruited through
  social media: Ueda et al., Word In Black, Trevor Project, JED Student Survey.

Quota and opt-in samples meant to represent the population stay in the starting view, as
elsewhere in the chart. So does the Healthy Minds Study, whose colleges take part
by choice; its population is given as students at participating colleges.
**[check]**

**D-s4. Not a share who use AI.** Elon January 2025 asks for the main purpose
(`single category`). Elon May 2026 asks weekly users whether their chatbot gives
them the emotional support they need (`contact or comparison`). Neither is a share
who use AI for support.

**D-s5. Sample type of Common Sense Media 2025.** Coded `mixed`: 719 teens from a
probability panel and 341 from an opt-in panel.

**D-s6. Sample size of the Trevor Project item.** The brief prints n = 316 beside
40%, which is the number who had used AI this way; `n` holds the 788 respondents.

**D-s7. Left out.** Stade et al. (2024) and YouGov July 2025, whose figures could
not be confirmed at the source, and the Center for Democracy and Technology item,
which asks whether the student or a friend has done so.
