# R >= 4.5.2
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 08_fig_e_use_by_group.R
# Purpose : Figure (e): who uses AI at all, for information, for news, and
#           for politics and elections, by group (US adults)
# Author  : lophoff
# Usage   : Rscript code/08_fig_e_use_by_group.R   # from repo root
# Notes   : Input data/plot_e_use_by_group.csv. One panel per kind of use,
#           at most three surveys per panel, all on one scale. Compare
#           groups within a survey, not levels between surveys: the
#           questions differ (docs/comparability_decisions.md, D-f1 to D-f6)
# -------------------------------------------------------------------------

# -------------------------------------------------------------------------
# Clear Environment
# -------------------------------------------------------------------------

#--- Clear workspace for clean execution
base::rm(list = base::ls())

# -------------------------------------------------------------------------
# Load Packages
# -------------------------------------------------------------------------
library(dplyr)
library(ggplot2)

base::source("code/utils/plot_helpers.R")

# -------------------------------------------------------------------------
# Layout
# -------------------------------------------------------------------------

USES <- base::c("Any use", "Information", "News", "Politics and elections")

#--- One vertical axis holds all blocks. Each block has a heading at `top`;
#    age and income run on their own scale below it, the other groups get
#    one row each, one unit apart
AGE_TOP  <- -2.7
INC_TOP  <- -10.7
age_y    <- function(age) AGE_TOP - (age - 18) / 11
income_y <- function(thousands) INC_TOP - (thousands - 5) / 53

ROWS <- dplyr::tribble(
  ~block,      ~level,             ~y,
  "all",       "All adults",       -0.4,
  "education", "HS or less",       -17.2,
  "education", "No 4-year degree", -17.7,
  "education", "Some college",     -18.2,
  "education", "College degree",   -19.2,
  "gender",    "Men",              -21.4,
  "gender",    "Women",            -22.4,
  "race",      "White",            -24.6,
  "race",      "Black",            -25.6,
  "race",      "Hispanic",         -26.6,
  "race",      "Asian",            -27.6,
  "party",     "Republican",       -29.8,
  "party",     "Democrat",         -30.8
)

HEADINGS <- dplyr::tribble(
  ~label,              ~y,
  "Age",               -1.7,
  "Household income",  -9.8,
  "Education",         -16.3,
  "Gender",            -20.5,
  "Race and ethnicity", -23.7,
  "Party",             -28.9
)

TICKS <- dplyr::bind_rows(
  dplyr::tibble(label = base::c("20", "30", "40", "50", "60", "70", "80+"),
                y     = age_y(base::c(20, 30, 40, 50, 60, 70, 82))),
  dplyr::tibble(label = base::c("$25K", "$75K", "$125K", "$175K", "$225K+"),
                y     = income_y(base::c(25, 75, 125, 175, 225))),
  ROWS |>
    dplyr::filter(level != "No 4-year degree") |>
    dplyr::select(label = level, y)
)

# -------------------------------------------------------------------------
# Data
# -------------------------------------------------------------------------

df <- readr::read_csv(base::file.path(DIR_DATA, "plot_e_use_by_group.csv"),
                      show_col_types = FALSE) |>
  dplyr::left_join(ROWS, by = base::c("block", "level")) |>
  dplyr::mutate(
    use    = base::factor(use, levels = USES),
    y      = dplyr::case_when(
      block == "age"    ~ age_y(position),
      block == "income" ~ income_y(position),
      .default          = y
    ),
    sample = base::ifelse(sample_type == "opt-in", "Opt-in sample",
                          "Probability sample")
  ) |>
  #--- Pew's income tiers have no dollar bounds (table only)
  dplyr::filter(!base::is.na(y))

#--- Surveys in a panel sit side by side within a row; age and income keep
#    their exact position
slots <- df |>
  dplyr::distinct(use, survey, asks, sample) |>
  dplyr::group_by(use) |>
  dplyr::mutate(slot = dplyr::row_number(), n_slots = dplyr::n()) |>
  dplyr::ungroup()

df <- df |>
  dplyr::left_join(slots, by = base::c("use", "survey", "asks", "sample")) |>
  dplyr::mutate(
    y = base::ifelse(block %in% base::c("age", "income"), y,
                     y - (slot - (n_slots + 1) / 2) * 0.26)
  )

#--- Survey names at the top of each panel take the place of a legend
keys <- slots |>
  dplyr::mutate(y     = 5.6 - (slot - 1) * 1.55,
                label = base::paste0(survey, "\n", asks))

COLORS <- base::c(
  "Pew, Feb 2026"        = "#257de0",
  "Census, Nov 2026"     = "#f47230",
  "Quinnipiac, Mar 2026" = "#00b894",
  "Pew, Aug 2026"        = "#ee7fac",
  "NCoC, Oct 2026"       = "#008a17",
  "Epoch, Nov 2026"      = "#6a4ce2",
  "Weidenbaum, Oct 2025" = "#f2a600"
)
SAMPLE_SHAPES <- base::c("Probability sample" = 16, "Opt-in sample" = 17)

# -------------------------------------------------------------------------
# Plot
# -------------------------------------------------------------------------

p <- ggplot2::ggplot(df, ggplot2::aes(x = estimate, y = y, color = survey)) +
  ggplot2::geom_segment(
    data = dplyr::tibble(x = base::seq(0, 0.80, by = 0.20)),
    ggplot2::aes(x = x, xend = x, y = -31.6, yend = 0.3), inherit.aes = FALSE,
    color = "gray93", linewidth = 0.3
  ) +
  ggplot2::geom_hline(yintercept = HEADINGS$y + 0.75, color = "gray90",
                      linewidth = 0.3) +
  #--- Join the bands of one survey where it prints at least three of them
  ggplot2::geom_path(
    data = df |>
      dplyr::filter(block %in% base::c("age", "income")) |>
      dplyr::group_by(use, survey, block) |>
      dplyr::filter(dplyr::n() >= 3) |>
      dplyr::arrange(position, .by_group = TRUE) |>
      dplyr::ungroup(),
    ggplot2::aes(group = base::paste(survey, block)),
    linewidth = 0.35, alpha = 0.6
  ) +
  ggplot2::geom_errorbarh(
    data = df |> dplyr::filter(!base::is.na(ci_lo)),
    ggplot2::aes(xmin = ci_lo, xmax = ci_hi),
    height = 0, linewidth = 0.45, alpha = 0.75
  ) +
  ggplot2::geom_point(ggplot2::aes(shape = sample), size = 1.5) +
  ggplot2::geom_point(data = keys, ggplot2::aes(x = 0.02, y = y, shape = sample),
                      size = 1.5) +
  ggplot2::geom_text(data = keys, ggplot2::aes(x = 0.055, y = y + 0.36, label = label),
                     color = "gray20", size = 1.85, hjust = 0, vjust = 1,
                     lineheight = 0.95) +
  ggplot2::geom_text(
    data = dplyr::tibble(use = base::factor("News", levels = USES),
                         x = 0.04, y = income_y(115)),
    ggplot2::aes(x = x, y = y), label = "no figures by income found",
    inherit.aes = FALSE, color = "gray50", size = 1.85, hjust = 0
  ) +
  ggplot2::facet_wrap(~ use, nrow = 1) +
  ggplot2::scale_color_manual(values = COLORS, guide = "none") +
  ggplot2::scale_shape_manual(values = SAMPLE_SHAPES, name = NULL) +
  ggplot2::scale_x_continuous(
    labels = scales::label_percent(accuracy = 1),
    limits = base::c(0, 0.92),
    breaks = base::seq(0, 0.80, by = 0.20),
    expand = ggplot2::expansion(mult = base::c(0, 0))
  ) +
  ggplot2::scale_y_continuous(
    breaks = base::c(TICKS$y, HEADINGS$y),
    labels = base::c(TICKS$label, HEADINGS$label),
    limits = base::c(-31.6, 6.2),
    expand = ggplot2::expansion(mult = base::c(0, 0))
  ) +
  ggplot2::labs(
    title    = "Who uses AI, and for what",
    subtitle = base::paste0(
      "Compare groups within a survey: questions and levels differ between surveys. Bars are 95% intervals;\n",
      "a group has no bar where the source prints no group sample size."
    ),
    caption  = base::paste0(
      "Age and income: each mark sits at the middle of the band its survey prints; the oldest and highest bands are open-ended.\n",
      "Party: Pew and NCoC count leaners; for Epoch, Republican and Democrat are 2024 Trump and Harris voters. ",
      "Asian adults in Pew are English\nspeakers only. Epoch's \"HS or less\" is high school graduates. ",
      "Quinnipiac's lower education group is everyone without a 4-year degree.\n",
      "Wording and sources: out/tables/tab_survey_sources.tex."
    ),
    x        = "Share of US adults in group",
    y        = NULL
  ) +
  fig_theme() +
  ggplot2::theme(
    axis.line.y      = ggplot2::element_blank(),
    axis.ticks.y     = ggplot2::element_blank(),
    axis.text.y      = ggplot2::element_text(
      face  = base::rep(base::c("plain", "bold"),
                        base::c(base::nrow(TICKS), base::nrow(HEADINGS))),
      color = base::rep(base::c("gray35", "black"),
                        base::c(base::nrow(TICKS), base::nrow(HEADINGS)))
    ),
    legend.margin    = ggplot2::margin(0, 0, 0, 0),
    panel.spacing.x  = ggplot2::unit(9, "pt"),
    strip.text       = ggplot2::element_text(hjust = 0)
  )

# -------------------------------------------------------------------------
# Save
# -------------------------------------------------------------------------

save_fig(p, "fig_e_use_by_group", height = 7.6)
