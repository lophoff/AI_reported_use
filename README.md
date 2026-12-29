# AI use trends: what published surveys say

Five figures and three tables on how adults use AI chatbots and generative AI,
built only from published survey data, with a link to each source, the code for
each plot and table, and a written record of which questions are treated as comparable.

**[Open the interactive chart](https://lophoff.github.io/AI_reported_use/)**:
all US figures on one time axis, with the question, source, sample size and
uncertainty behind each.

## Figures

| Figure | What it shows | Code |
|---|---|---|
| ![a](out/figures/fig_a_trends.png) (a) | US adults: any use, weekly use, use for politics, use for news, 2023-2026 | `code/02_fig_a_trends.R` |
| ![b](out/figures/fig_b_purposes.png) (b) | Among US AI users: use for politics, news, work, entertainment | `code/03_fig_b_purposes.R` |
| ![c](out/figures/fig_c_demographics.png) (c) | US use by age, education, gender and party, any and weekly use | `code/04_fig_c_demographics.R` |
| ![d](out/figures/fig_d_regions.png) (d) | The US compared with other world regions, and Europe by country | `code/05_fig_d_regions.R` |
| ![e](out/figures/fig_e_use_by_group.png) (e) | Who uses AI at all, for information, for news, and for politics and elections, by age, income, education, gender, race and party | `code/08_fig_e_use_by_group.R` |

How to read the lines: a **solid line** joins the same question asked again by
the same survey; a **dashed line** joins different but comparable questions.
Triangles are opt-in samples in figures (a) and (b). Hollow points are derived
from published categories or not yet checked against the source.

In figure (e), circles are probability samples, triangles are opt-in samples and
bars are 95% intervals. Compare groups within a survey, not levels between
surveys.

**Interactive chart.** `code/07_interactive_chart.py` puts all US figures in
`data/estimates.csv` on one time axis, in a self-contained web page. Color is
the kind of use, shape is the sample type and bars are 95% intervals. Hovering
over or tapping a mark shows the question, source, sample size and link. The
page opens on overall results; subgroups and other kinds of numbers are one
click away, and a dashed ring marks figures not yet checked against their
source. The [online version](https://lophoff.github.io/AI_reported_use/) is
rebuilt by `.github/workflows/chart-page.yml` when the data or the chart's code
changes on `main`. To build it locally, run the script and open
`interactive/index.html` in a browser.

## Tables

Written by `code/09_tables.py` to `out/tables/`, each as `.tex` and `.csv`.

| Table | What it shows |
|---|---|
| `tab_use_trends` | The same question asked again: first and latest wave, and the change, by kind of use. The `.csv` has every wave |
| `tab_use_by_group` | The numbers behind figure (e), with the gap between groups in each survey (`tab_use_by_group_gaps.csv`) |
| `tab_survey_sources` | Field dates, sample, sample size, question wording and source of every survey in the other two tables |

What these can and cannot say:

- They describe one characteristic at a time. A gap by education also reflects
  age and income, and published shares cannot separate them.
- A gap between two groups in one survey is comparable; a level in one survey
  against a level in another is not, because the questions differ.
- Only repeats of one question count as a trend. No survey in this collection
  prints use for politics or elections by group in more than one year.
- Several surveys print no sample sizes for groups, so some gaps have no
  interval.

## Data and comparability

- `data/estimates.csv`: every number collected (2,230 rows, 1,556 of them for the
  US), one row per figure, with organization, field dates, population, base,
  question wording, sample type, sample size, 95% interval, source link and check
  status. `category` says what the use was for (work, personal, news, politics,
  election and so on). `value_type` says what the number is; only rows with
  `value_type` = `use` are shares of people who used AI themselves. `ci_source`
  says how each interval was made (D-08).
- `data/raw/`: the data files behind the figures that had to be computed, and
  `data/from_raw.csv`: the shares and standard errors computed from them.
- `data/plot_*.csv`: the rows each figure uses, written by
  `code/01_build_plot_data.py`. Derived values (sums of published categories,
  or 1 minus a published "never") are flagged with their formula.
- `docs/comparability_decisions.md`: every call on which questions count as
  comparable, region coding, what was left out, and why.

## Run

```
python code/00_compute_from_raw.py
python code/06_add_intervals.py
python code/01_build_plot_data.py
Rscript code/02_fig_a_trends.R
Rscript code/03_fig_b_purposes.R
Rscript code/04_fig_c_demographics.R
Rscript code/05_fig_d_regions.R
python code/07_interactive_chart.py
Rscript code/08_fig_e_use_by_group.R
python code/09_tables.py
```

Python 3.9+ with numpy, openpyxl and pandas. R 4.5.2+ with dplyr, ggplot2, ggrepel, patchwork,
readr and scales. Run from the repository root. The `.tex` tables need the LaTeX
packages array, booktabs, graphicx, hyperref, longtable, makecell and pdflscape.

## Sources used in the figures

All sources are public. "Checked" says whether every
number taken from that source was matched against the source itself.

| Source | Field year | Sample | Figure | Checked | Link |
|---|---|---|---|---|---|
| AP-NORC / UChicago Harris | 2023 | prob | a | yes | [link](https://apnorc.org/wp-content/uploads/2023/11/Harris-AI-Poll-Topline-FINAL-10.30.pdf) |
| Brookings Institution (NORC AmeriSpeak) | 2025 | prob | a | yes | [link](https://brookings.edu/articles/how-are-americans-using-ai-evidence-from-a-nationwide-survey/) |
| CHIP50 (Civic Health and Institutions Project) | 2025 | opt-in | a | yes | [link](https://raw.githubusercontent.com/kateto/CHIP50/main/REPORTS/CHIP50%20REPORT%20116%20AI%20Usage.pdf) |
| Elon University, Imagining the Digital Future | 2024 | prob | a | yes | [link](https://imaginingthedigitalfuture.org/reports-and-publications/ai-politics-24/news-release-ai-politics-24/) |
| Elon University, Imagining the Digital Future | 2025 | prob | a, b, c | yes | [link](https://imaginingthedigitalfuture.org/wp-content/uploads/2025/03/ITDF-LLM-User-Report-3-12-25.pdf) |
| Elon University, Imagining the Digital Future | 2026 | prob | a, b | yes | [link](https://imaginingthedigitalfuture.org/wp-content/uploads/2026/09/ITDF-AI-Resilience-topline-methodology.pdf) |
| Elon University, Imagining the Digital Future | 2026 | prob | c | no | [link](https://imaginingthedigitalfuture.org/wp-content/uploads/2026/09/ITDF-AI-resilience-report-9-15-26.pdf) |
| Epoch AI / Ipsos | 2026 | prob | a | yes | [link](https://www.ipsos.com/en-us/half-americans-report-using-ai-services-information-and-productivity-leading-use-cases) |
| Epoch AI / Ipsos | 2026 | prob | a, c | yes | [October](https://epoch.ai/data/polling/polling_on_ai_usage_oct_2026_microdata.csv), [November](https://epoch.ai/data/polling/polling_on_ai_usage_nov_2026_microdata.csv) |
| Epoch AI / PF Global | 2026 | opt-in | a, e | yes | [report](https://epoch.ai/publications/how-us-adults-used-ai-2026-midterms), [results by group](https://epoch.ai/data/polling/pf-global-2026-11) |
| Eurostat, ICT use in households and by individuals | 2025, 2026 | prob | d | yes | [link](https://ec.europa.eu/eurostat/databrowser/view/isoc_ai_iaiu/default/table?lang=en) |
| Gallup World Poll (with Microsoft) | 2026 | prob | a, d | yes | [link](https://news.gallup.com/poll/714593/ai-optimism-globally-widespread-despite-uneven-use.aspx) |
| Google / Ipsos | 2023 | opt-in, prob | a, d | yes | [link](https://www.ipsos.com/sites/default/files/ct/news/documents/2024-01/Google%20Ipsos%20Multi%20Country%20AI%20Survey%20Topline%2001%2011%202024.pdf) |
| Google / Ipsos | 2024 | opt-in, prob | a, b, d | yes | [link](https://www.ipsos.com/sites/default/files/ct/news/documents/2025-01/Google%20Ipsos%20Multi%20Country%20AI%20Study%20Topline%20for%202025%20.pdf) |
| Google / Ipsos | 2025 | opt-in, prob | a, d | yes | [link](https://www.ipsos.com/sites/default/files/ct/news/documents/2026-01/Google%20Ipsos%20Our%20Life%20With%20AI%202025%20Topline.pdf) |
| Ipsos (KnowledgePanel) | 2026 | prob | a | yes | [link](https://www.ipsos.com/sites/default/files/ct/news/documents/2026-12/Ipsos%20Holiday%20Poll%20Topline%2012.11.2026.pdf) |
| Menlo Ventures / Morning Consult | 2025 | opt-in | a | yes | [link](https://menlovc.com/perspective/2025-the-state-of-consumer-ai/) |
| Menlo Ventures / Morning Consult | 2026 | opt-in | a | yes | [link](https://www.menlovc.com/perspective/2026-the-state-of-consumer-ai/) |
| Mernyk et al. (preprint) | 2025 | opt-in | a | yes | [link](https://osf.io/preprints/psyarxiv/whsm8_v3) |
| NCHS Rapid Surveys System (Andrew et al., preprint) | 2026 | prob | a | yes | [link](https://www.researchsquare.com/article/rs-11988074) |
| NCoC / The Carter Center | 2026 | prob | a, e | yes | [link](https://ncoc.org/ai-midterms-report/) |
| NY Fed Survey of Consumer Expectations | 2024 | mixed | a, b | yes | [link](https://libertystreeteconomics.newyorkfed.org/2024/10/exposure-to-generative-ai-and-expectations-about-inequality/) |
| NY Fed Survey of Consumer Expectations (Loschiavo et al.) | 2024 | mixed | a | yes | [link](https://www.bancaditalia.it/pubblicazioni/qef/2025-0989/QEF_989_25.pdf) |
| Pew Research Center | 2023 | prob | a | yes | [link](https://www.pewresearch.org/short-reads/2023/05/24/a-majority-of-americans-have-heard-of-chatgpt-but-few-have-tried-it-themselves) |
| Pew Research Center | 2023, 2024, 2025 | prob | c | yes | [link](https://www.pewresearch.org/internet/2026/06/17/americans-and-ai-appendix-detailed-chart-and-tables) |
| Pew Research Center | 2023, 2025 | prob | a | yes | [link](https://www.pewresearch.org/wp-content/uploads/sites/20/2025/06/SR_25.06.24_chat-gpt_topline.pdf) |
| Pew Research Center | 2024 | prob | a | yes | [link](https://www.pewresearch.org/wp-content/uploads/2024/03/SR_24.03.26_chat-bot_topline.pdf) |
| Pew Research Center | 2024 | prob | c | yes | [link](https://www.pewresearch.org/internet/2026/06/17/the-gender-gap-in-ai) |
| Pew Research Center | 2024, 2026 | prob | a, b | yes | [link](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/06/PI_2026.06.17_Americans-and-AI_TOPLINE.pdf) |
| Pew Research Center | 2025 | prob | c | yes | [link](https://www.pewresearch.org/short-reads/2025/06/25/34-of-us-adults-have-used-chatgpt-about-double-the-share-in-2023) |
| Pew Research Center | 2025, 2026 | prob | a | yes | [link](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/12/PJ_26.12.07_search-news_topline.pdf) |
| Pew Research Center | 2026 | prob | a | yes | [link](https://www.pewresearch.org/short-reads/2026/10/23/few-americans-say-they-are-asking-ai-chatbots-for-2026-election-information) |
| Pew Research Center | 2026 | prob | b | yes | [link](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/10/SR_26.10.21_chatbots_election_AI-and-elections-topline.pdf) |
| Pew Research Center | 2026 | prob | c, e | yes | [link](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/06/PI_2026.06.17_Americans-and-AI_REPORT.pdf) |
| Pew Research Center | 2026 | prob | e | yes | [age](https://www.pewresearch.org/internet/2026/06/17/how-opinions-and-use-of-ai-differ-by-age), [gender](https://www.pewresearch.org/internet/2026/06/17/the-gender-gap-in-ai), [race and ethnicity](https://www.pewresearch.org/internet/2026/06/17/racial-and-ethnic-differences-in-how-adults-use-and-view-ai) |
| Pew Research Center | 2026 | prob | e | yes | [link](https://www.pewresearch.org/journalism/fact-sheet/news-platform-fact-sheet/) |
| Polarization Research Lab / YouGov | 2026 | opt-in | a | yes | [link](https://americaspoliticalpulse.com/report/trust-llms-and-the-ballot-box-americans-views-on-ai-and-elections) |
| Poynter / University of Minnesota (NORC AmeriSpeak) | 2025 | prob | a, c | yes | [link](https://hubbardschool.umn.edu/report-newsrooms-look-innovate-ai-americans-remain-skeptical-and-distrusting) |
| Quinnipiac University Poll | 2026 | prob | e | yes | [link](https://poll.qu.edu/images/polling/us/us03302026_uaio53.pdf) |
| Real-Time Population Survey (Bick, Blandin & Deming), via FRED | 2024, 2025, 2026 | opt-in | a | yes | [link](https://fred.stlouisfed.org/data/RPSGENAIUSAGESHAREALL) |
| Real-Time Population Survey (Bick, Blandin & Deming), via FRED | 2024, 2025, 2026 | opt-in | a | yes | [link](https://fred.stlouisfed.org/data/RPSGENAIUSAGESHARELWNONWO) |
| Reuters Institute (YouGov fieldwork) | 2024, 2025 | opt-in | a | no | [link](https://reutersinstitute.politics.ox.ac.uk/sites/default/files/2025-10/Gen_AI_and_News_Report_2025.pdf) |
| Reuters Institute (YouGov fieldwork) | 2024, 2025 | opt-in | a | yes | [link](https://reutersinstitute.politics.ox.ac.uk/generative-ai-and-news-report-2025-how-people-think-about-ais-role-journalism-and-society) |
| Reuters Institute (YouGov fieldwork), Digital News Report, country table in Shen et al. | 2025, 2026 | opt-in | a, d | yes | [link](https://arxiv.org/pdf/2612.00847) |
| Reuters Institute (YouGov fieldwork) | 2026 | opt-in | a | no | [link](https://www.niemanlab.org/2026/11/ai-is-becoming-an-information-gateway-audiences-still-dont-want-it-making-their-news/) |
| Reuters Institute (YouGov fieldwork) | 2026 | opt-in | a | yes | [link](https://reutersinstitute.politics.ox.ac.uk/generative-ai-and-news-report-2026-standalone-tools-information-infrastructure) |
| Reuters Institute (YouGov fieldwork) | 2026 | opt-in | d | no | [link](https://frittord.no/attachments/12d8a0bd999be94177f92b959c091a9f75435e06/551-20260616020953475697.pdf) |
| Rutgers National AI Opinion Monitor (NAIOM) | 2024 | opt-in | b | yes | [link](https://naiom.net/public-reports/NAIOM%20Report%2001%20AI%20Use%202024.pdf) |
| Rutgers National AI Opinion Monitor (NAIOM) | 2024, 2025, 2026 | opt-in | a, c | yes | [link](https://naiom.net/public-reports/NAIOM%20Report%2004%20AI%20Attitudes%20Work%20and%20Regulation.pdf) |
| UK Department for Science, Innovation and Technology, Public Engagement Survey | 2025-26 | prob | d | yes | [link](https://www.gov.uk/government/statistics/dsit-public-engagement-survey-20252026/dsit-public-engagement-survey-20252026) |
| U.S. Census Bureau, Household Trends and Outlook Pulse Survey | 2026 | prob | e | yes | [link](https://www.census.gov/data/tables/2026/demo/hhp/2611.html) |
| University of South Carolina AI Public Opinion Tracker | 2024 | opt-in | a | yes | [link](https://apple.sc.edu/study/colleges_schools/cic/docs/pdfs/ai_index_vol2.pdf) |
| University of South Carolina AI Public Opinion Tracker | 2026 | opt-in | a | yes | [link](https://sc.edu/study/colleges_schools/cic/docs/pdfs/globalpublicopiniontracker.pdf) |
| USC Understanding America Study (Angrisani et al.) | 2023, 2024 | prob | a, c | yes | [link](https://dornsife.usc.edu/cesr/wp-content/uploads/sites/54/2025/09/WP_2025_006_.pdf) |
| Verasight | 2025 | mixed | a | yes | [link](https://data.verasight.io/ai/few-americans-use-large-language-models-to-get-political-information) |
| Verasight | 2026 | mixed | a | yes | [link](https://data.verasight.io/ai/adults-views-on-ai-in-elections) |
| Verasight | 2026 | mixed | a | yes | [link](https://github.com/Verasight/verasight-report-2026-153) |
| Weidenbaum Center, Washington University in St. Louis | 2025 | opt-in | e | yes | [groups](https://repository.library.washu.edu/cgi/viewcontent.cgi?article=1000&context=wcs), [overall](https://wc.washu.edu/node/15560) |

Sources of the tables are listed in `out/tables/tab_survey_sources.csv`. The full
list of sources collected, including ones not plotted, is in the
`source_url` column of `data/estimates.csv`.

## Data files in `data/raw/`

- `epoch_ipsos/`: polling on AI usage by Epoch AI and Ipsos, March, October and
  November 2026. Licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
  by [Epoch AI](https://epoch.ai/data/polling). Change made here: the free-text
  answer columns (names ending in `_TEXT`) are left out of the March file.
  The results by group from Epoch AI's midterm survey with PF Global, under the
  same license, are in `data/estimates.csv`; the file itself is not copied here.
- `census_htops/`: AI tables and their standard errors from the U.S. Census
  Bureau, Household Trends and Outlook Pulse Survey,
  [June 2025](https://www.census.gov/data/tables/2025/demo/hhp/2506.html),
  [September 2026](https://www.census.gov/data/tables/2026/demo/hhp/2609.html) and
  [November 2026](https://www.census.gov/data/tables/2026/demo/hhp/2611.html).
  The Census Bureau labels these data experimental. June 2025 table 3 (search
  engine topics) is kept with the other two, but no figure uses it.
