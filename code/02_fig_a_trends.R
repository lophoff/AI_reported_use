# R >= 4.5.2
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 02_fig_a_trends.R
# Purpose : Figure (a): US trends in any, weekly, politics and news use of
#           AI chatbots / genAI, all adults, 2023-2026
# Author  : lophoff
# Usage   : Rscript code/02_fig_a_trends.R   # from repo root
# Notes   : Input data/plot_a_trends.csv (built by 01_build_plot_data.py).
#           Solid line = same question repeated; dashed = comparable
#           questions (docs/comparability_decisions.md, D-a1 to D-a8)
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
library(patchwork)

base::source("code/utils/plot_helpers.R")

# -------------------------------------------------------------------------
# Data
# -------------------------------------------------------------------------

#--- One row per plotted estimate; family and series_id drive the lines
df <- read_plot_data("plot_a_trends.csv")

PANELS <- base::c(
  "Any use"      = "Any use: ever or currently use AI chatbots / genAI",
  "Weekly use"   = "Weekly or past-week use",
  "Politics use" = "Use for politics or elections",
  "News use"     = "Use to get news"
)

#--- Colors per family (Dark2, as in the 01_survey figures)
PAL <- base::c("#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e", "#a6761d",
               "#666666", "#1f78b4")

#--- Starting offsets (days, share) for names that sit in a crowded spot;
#    ggrepel moves every other name on its own
LABEL_NUDGE <- dplyr::tribble(
  ~row_id,                       ~nudge_x, ~nudge_y,
  "us_268",                          -110,    0.075,
  "us_001",                            35,   -0.035,
  "drv_prl_anytool_2026",             -40,    0.045,
  "naiom_003",                         15,    0.020,
  "us_871",                            20,   -0.040,
  "risj_100",                          60,   -0.030,
  "us_846",                          -520,    0.010,
  "drv_verasight_pol_any_2026",        40,    0.040,
  "us_1063",                           20,    0.032,
  "sheet_002",                       -260,    0.012,
  "sc_002",                           -60,   -0.025,
  "drv_verasight_pol_weekly_2025",    -20,    0.028,
  "sheet_001",                        -90,    0.025,
  "pew_068",                          -50,    0.022,
  "drv_pew_weekly_2026",               90,   -0.028
)

# -------------------------------------------------------------------------
# Plot
# -------------------------------------------------------------------------

#--- One panel per measure; families get their own color and legend row
panel_plot <- function(key, label_all = FALSE, wrap = 60) {
  d   <- df |> dplyr::filter(panel == key)
  #--- label_all: one label per series (each survey once, a repeated
  #    series only at its latest point); otherwise one per family
  lab <- if (label_all) {
    d |> dplyr::group_by(series_id) |> dplyr::slice_max(plot_date, n = 1) |> dplyr::ungroup()
  } else {
    last_points(d)
  }
  #--- Survey names keep clear of the lines (solid and dashed) and points
  lab <- dplyr::bind_rows(
    lab,
    line_obstacles(d, path_cols = base::c("series_id", "family")) |>
      dplyr::mutate(row_id = "")
  ) |>
    dplyr::left_join(LABEL_NUDGE, by = "row_id") |>
    dplyr::mutate(
      nudge_x = dplyr::coalesce(nudge_x, 0),
      nudge_y = dplyr::coalesce(nudge_y, 0),
      #--- Two lines keep this name inside the narrow weekly panel
      label   = base::ifelse(row_id == "us_871", "Ipsos/\nEpoch", label)
    )
  brk <- if (label_all) "6 months" else "1 year"
  fam <- base::unique(d$family[base::order(d$plot_date)])
  pal <- stats::setNames(PAL[base::seq_along(fam)], fam)

  ggplot2::ggplot(d, ggplot2::aes(x = plot_date, y = estimate, color = family)) +
    ggplot2::geom_path(data = mixed_families(d), linewidth = 0.4, linetype = "dashed") +
    ggplot2::geom_line(data = repeat_series(d), ggplot2::aes(group = series_id),
                       linewidth = 0.6, linetype = "solid") +
    ggplot2::geom_point(ggplot2::aes(shape = point_key), size = 1.8, stroke = 0.6) +
    ggrepel::geom_text_repel(
      data          = lab,
      ggplot2::aes(label = label),
      size          = 2.0,
      fontface      = "bold",
      lineheight    = 0.9,
      nudge_x       = lab$nudge_x,
      nudge_y       = lab$nudge_y,
      min.segment.length = 0.2,
      segment.size  = 0.2,
      box.padding   = 0.12,
      point.padding = 0.15,
      force         = 2,
      force_pull    = 0.5,
      max.overlaps  = Inf,
      max.iter      = 50000,
      max.time      = 10,
      seed          = 1,
      show.legend   = FALSE
    ) +
    ggplot2::scale_x_date(
      breaks = base::seq.Date(base::as.Date("2023-01-01"), base::as.Date("2027-01-01"),
                              by = brk),
      labels = scales::label_date_short(),
      limits = base::as.Date(base::c("2023-01-01", "2026-12-31"))
    ) +
    ggplot2::scale_y_continuous(
      labels = scales::label_percent(accuracy = 1),
      limits = base::c(0, 0.75),
      breaks = base::seq(0, 0.70, by = 0.10),
      expand = ggplot2::expansion(mult = base::c(0, 0.02))
    ) +
    ggplot2::scale_color_manual(values = pal, name = NULL,
                                 labels = scales::label_wrap(wrap)) +
    ggplot2::scale_shape_manual(values = SHAPES, guide = "none") +
    ggplot2::guides(color = ggplot2::guide_legend(ncol = 1)) +
    ggplot2::labs(title = PANELS[[key]], x = NULL, y = "Share of US adults") +
    fig_theme() +
    ggplot2::theme(
      plot.title      = ggplot2::element_text(size = 8, face = "bold"),
      legend.margin   = ggplot2::margin(0, 0, 0, 0),
      legend.key.size = ggplot2::unit(8, "pt")
    )
}

#--- Any use gets the full width (it holds the most surveys, each labeled);
#    the other three measures share the row below
p <- panel_plot("Any use", label_all = TRUE) /
     (panel_plot("Weekly use", wrap = 30) + panel_plot("Politics use", wrap = 30) +
        panel_plot("News use", wrap = 30)) +
  patchwork::plot_layout(heights = base::c(1.25, 1)) +
  patchwork::plot_annotation(
    title    = "AI chatbot use among US adults, 2023-2026",
    subtitle = base::paste0(
      "Solid line: same question asked again by the same survey. ",
      "Dashed line: different but comparable questions.\n",
      "Circle: probability or mixed sample. Triangle: opt-in. ",
      "Hollow: derived from published categories, or not yet checked against the source."
    ),
    caption  = "Sources, wording and comparability calls: README.md and docs/comparability_decisions.md.",
    theme    = fig_theme()
  )

# -------------------------------------------------------------------------
# Save
# -------------------------------------------------------------------------

save_fig(p, "fig_a_trends", height = 9.0)
