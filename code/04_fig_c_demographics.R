# R >= 4.5.2
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 04_fig_c_demographics.R
# Purpose : Figure (c): who uses AI chatbots / genAI, by age, education,
#           gender and party, over time (US, all adults)
# Author  : lophoff
# Usage   : Rscript code/04_fig_c_demographics.R   # from repo root
# Notes   : Input data/plot_c_demographics.csv. Within a survey: solid line
#           = same question repeated, dashed = same survey, changed wording
#           (Pew ChatGPT 2023-25 -> Pew AI chatbots 2026). Different
#           surveys are not joined here: their levels differ too much
#           (docs/comparability_decisions.md, D-c1 to D-c3)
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
library(ggrepel)

base::source("code/utils/plot_helpers.R")

# -------------------------------------------------------------------------
# Data
# -------------------------------------------------------------------------

VARS <- base::c(age = "Age", education = "Education", gender = "Gender", party = "Party")

df <- read_plot_data("plot_c_demographics.csv") |>
  dplyr::mutate(
    source   = dplyr::case_when(
      base::grepl("^Pew", org)   ~ "Pew",
      base::grepl("^Elon", org)  ~ "Elon",
      base::grepl("^Rutgers", org) ~ "Rutgers",
      base::grepl("^USC", org)     ~ "USC",
      base::grepl("^Poynter", org) ~ "Poynter",
      .default                   = "Ipsos/Epoch"
    ),
    #--- Join only within one survey org and one level (D-c1)
    family    = base::paste(source, use, subgroup_var, level),
    series_id = base::paste(series_id, level),
    var       = base::factor(VARS[subgroup_var], levels = VARS),
    use       = base::factor(use, levels = base::c("Any use", "Weekly use"),
                             labels = base::c("Any use (ever / currently)",
                                              "Weekly or past-week use")),
    src_key   = base::paste(source, base::ifelse(hollow, "hollow", "filled"))
  )

#--- Colors: ordered groups light -> dark; party in its usual colors
PAL <- base::c(
  "18-29" = "#a1d99b", "30-49" = "#41ab5d", "50-64" = "#238b45", "65+" = "#00441b",
  "HS or less" = "#fdae6b", "Some college" = "#fd8d3c", "College+" = "#a63603",
  "Men" = "#7570b3", "Women" = "#e7298a",
  "Rep" = "#d7301f", "Dem" = "#2b8cbe"
)
SRC_SHAPES <- base::c(
  "Pew filled" = 16, "Pew hollow" = 1,
  "Elon filled" = 15, "Elon hollow" = 0,
  "Ipsos/Epoch filled" = 18, "Ipsos/Epoch hollow" = 5,
  "Rutgers filled" = 17, "USC filled" = 8,
  "Poynter filled" = 25, "Poynter hollow" = 6
)

# -------------------------------------------------------------------------
# Plot
# -------------------------------------------------------------------------

p <- ggplot2::ggplot(df, ggplot2::aes(x = plot_date, y = estimate, color = level,
                                    fill = level)) +
  ggplot2::geom_path(data = mixed_families(df), ggplot2::aes(group = family),
                     linewidth = 0.4, linetype = "dashed") +
  ggplot2::geom_line(data = repeat_series(df), ggplot2::aes(group = series_id),
                     linewidth = 0.6) +
  ggplot2::geom_point(ggplot2::aes(shape = src_key), size = 1.7, stroke = 0.6) +
  ggrepel::geom_text_repel(
    #--- Group names sit right of the last point in each panel, clear of the
    #    lines; colors mean the same group in both rows
    data          = df |>
      dplyr::group_by(use, var, level) |>
      dplyr::slice_max(plot_date, n = 1, with_ties = FALSE) |>
      dplyr::ungroup(),
    ggplot2::aes(label = level),
    size          = 1.8,
    fontface      = "bold",
    direction     = "y",
    xlim          = base::c(NA, Inf),
    nudge_x       = 80,
    hjust         = 0,
    min.segment.length = 0.3,
    box.padding   = 0.12,
    segment.size  = 0.2,
    seed          = 1,
    show.legend   = FALSE
  ) +
  ggplot2::facet_grid(use ~ var) +
  ggplot2::coord_cartesian(clip = "off") +
  ggplot2::scale_x_date(
    breaks = base::as.Date(base::c("2023-01-01", "2024-01-01", "2025-01-01", "2026-01-01", "2027-01-01")),
    labels = scales::label_date("%Y"),
    limits = base::as.Date(base::c("2023-01-01", "2028-05-01"))
  ) +
  ggplot2::scale_y_continuous(
    labels = scales::label_percent(accuracy = 1),
    limits = base::c(0, 0.88),
    breaks = base::seq(0, 0.80, by = 0.20),
    expand = ggplot2::expansion(mult = base::c(0, 0.02))
  ) +
  ggplot2::scale_color_manual(values = PAL, guide = "none") +
  ggplot2::scale_fill_manual(values = PAL, guide = "none") +
  ggplot2::scale_shape_manual(
    values = SRC_SHAPES, name = "Survey",
    breaks = base::c("Pew filled", "Elon filled", "Elon hollow", "Ipsos/Epoch hollow",
                     "USC filled", "Rutgers filled", "Poynter hollow", "Poynter filled"),
    labels = base::c("Pew", "Elon", "Elon (2026 breakdowns not yet checked)",
                     "Ipsos/Epoch (1 - no personal use in past 7 days)",
                     "USC", "Rutgers (opt-in)", "Poynter (sum of printed categories)",
                     "Poynter")
  ) +
  ggplot2::guides(shape = ggplot2::guide_legend(
    ncol = 4, override.aes = base::list(fill = "black"))) +
  ggplot2::labs(
    title    = "Who uses AI chatbots in the US, by group",
    subtitle = base::paste0(
      "Share of US adults in each group. Pew 2023-25 asks about ChatGPT, Pew 2026 about AI chatbots (dashed). ",
      "Elon asks about LLMs.\nSurveys are not joined to each other. ",
      "Party: Pew and USC count leaners, Elon does not, Rutgers does not say.\n",
      "Other age bands go with the nearest one shown (18-24 with 18-29, 25-44 and 30-44 with 30-49, and so on)."
    ),
    caption  = "Sources, wording and comparability calls: README.md and docs/comparability_decisions.md.",
    x        = "Survey end date",
    y        = "Share of US adults in group"
  ) +
  fig_theme() +
  ggplot2::theme(panel.spacing.x = ggplot2::unit(10, "pt"))

# -------------------------------------------------------------------------
# Save
# -------------------------------------------------------------------------

save_fig(p, "fig_c_demographics", height = 6.4)
