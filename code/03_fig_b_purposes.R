# R >= 4.5.2
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 03_fig_b_purposes.R
# Purpose : Figure (b): among US adults who use AI chatbots / genAI, the
#           share who use them for politics, news, work and entertainment
# Author  : lophoff
# Usage   : Rscript code/03_fig_b_purposes.R   # from repo root
# Notes   : Input data/plot_b_purposes.csv. Bases differ (ever users vs
#           past-week or ChatGPT users; some work items among employed users
#           only); color shows the base (docs/comparability_decisions.md, D-b1
#           to D-b3). Dashed line joins one survey's item across waves
#           when the wording is the same but the base changed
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

#--- Family = one survey's item within a panel (drawn dashed across waves)
df <- read_plot_data("plot_b_purposes.csv") |>
  dplyr::mutate(
    family    = base::paste(org, panel),
    series_id = base::paste(series_id, base, sep = "__"),
    panel     = base::factor(panel, levels = base::c(
      "Politics / elections", "News", "Work", "Entertainment"
    )),
    user_base = base::factor(user_base, levels = base::c("Ever users", "Past-week users",
                                                         "ChatGPT users"))
  )

PAL <- base::c("Ever users" = "#1b9e77", "Past-week users" = "#d95f02",
               "ChatGPT users" = "#7570b3")

#--- Survey names keep clear of the dashed lines
lab <- dplyr::bind_rows(
  df,
  dplyr::bind_rows(base::lapply(
    base::split(mixed_families(df), mixed_families(df)$family),
    line_obstacles, path_cols = "family"
  ))
)

# -------------------------------------------------------------------------
# Plot
# -------------------------------------------------------------------------

p <- ggplot2::ggplot(df, ggplot2::aes(x = plot_date, y = estimate)) +
  ggplot2::geom_path(data = mixed_families(df), ggplot2::aes(group = family),
                     linewidth = 0.4, linetype = "dashed", color = "gray50") +
  ggplot2::geom_point(ggplot2::aes(color = user_base, shape = point_key),
                      size = 2.0, stroke = 0.6) +
  ggrepel::geom_text_repel(
    data          = lab,
    ggplot2::aes(label = label, color = user_base),
    size          = 1.9,
    fontface      = "bold",
    min.segment.length = 0.2,
    segment.size  = 0.2,
    box.padding   = 0.2,
    point.padding = 0.25,
    max.overlaps  = Inf,
    max.iter      = 50000,
    max.time      = 10,
    seed          = 1,
    show.legend   = FALSE
  ) +
  ggplot2::facet_wrap(~ panel, nrow = 1) +
  ggplot2::scale_x_date(
    breaks = base::as.Date(base::c("2024-01-01", "2025-01-01", "2026-01-01")),
    labels = scales::label_date("%Y"),
    limits = base::as.Date(base::c("2023-12-01", "2026-12-31"))
  ) +
  ggplot2::scale_y_continuous(
    labels = scales::label_percent(accuracy = 1),
    limits = base::c(0, 0.80),
    breaks = base::seq(0, 0.80, by = 0.10),
    expand = ggplot2::expansion(mult = base::c(0, 0.02))
  ) +
  ggplot2::scale_color_manual(values = PAL, name = "Share of") +
  ggplot2::scale_shape_manual(values = SHAPES, guide = "none") +
  ggplot2::labs(
    title    = "What US AI users use it for: politics, news, work and entertainment",
    subtitle = base::paste0(
      "Share of AI chatbot / genAI users who say they have used it for each purpose. ",
      "Circle: probability or mixed sample. Triangle: opt-in.\n",
      "Elon's item pools news and political information, so it appears in both panels. ",
      "Dashed line: same item, different user base."
    ),
    caption  = "Sources, wording and comparability calls: README.md and docs/comparability_decisions.md.",
    x        = "Survey end date",
    y        = "Share of AI users"
  ) +
  fig_theme()

# -------------------------------------------------------------------------
# Save
# -------------------------------------------------------------------------

save_fig(p, "fig_b_purposes", height = 3.6)
