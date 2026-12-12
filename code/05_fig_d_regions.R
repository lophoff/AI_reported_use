# R >= 4.5.2
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 05_fig_d_regions.R
# Purpose : Figure (d): the US compared with Europe and other world regions
# Author  : lophoff
# Usage   : Rscript code/05_fig_d_regions.R   # from repo root
# Notes   : Input data/plot_d_regions.csv. Three cross-national sources,
#           one panel each; they are never pooled with each other
#           (docs/comparability_decisions.md, D-d1 to D-d4). Region value =
#           unweighted mean of the countries the source covers; the
#           Google/Ipsos trend uses only countries in all three waves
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

REGIONS <- base::c(
  "United States", "Canada & Oceania", "Europe", "Asia", "Latin America",
  "Middle East & N. Africa", "Sub-Saharan Africa"
)
PAL <- base::c(
  "United States"           = "black",
  "Canada & Oceania"        = "#66a61e",
  "Europe"                  = "#7570b3",
  "Asia"                    = "#d95f02",
  "Latin America"           = "#e7298a",
  "Middle East & N. Africa" = "#a6761d",
  "Sub-Saharan Africa"      = "#1b9e77"
)

#--- Ipsos: in the 2023 wave these samples cover the online population only
#    (report text); treated the same in later waves (D-d3)
ONLINE_ONLY <- base::c("BRA", "IND", "MEX", "ZAF", "ARE")

df <- read_plot_data("plot_d_regions.csv") |>
  dplyr::mutate(
    region = base::factor(region, levels = REGIONS),
    year   = base::as.integer(wave_year)
  )

#--- Region means (unweighted over countries), with country counts
region_means <- function(d) {
  d |>
    dplyr::group_by(panel, year, region) |>
    dplyr::summarize(estimate = base::mean(estimate), n = dplyr::n(), .groups = "drop") |>
    dplyr::mutate(lab = base::ifelse(region == "United States", "US",
                                     base::paste0(region, " (", n, ")")))
}

# -------------------------------------------------------------------------
# Panel 1: Google/Ipsos trend, balanced panel
# -------------------------------------------------------------------------

gi  <- df |> dplyr::filter(panel == 1, balanced)
gim <- region_means(gi)

p1 <- ggplot2::ggplot(gim, ggplot2::aes(x = year, y = estimate, color = region)) +
  ggplot2::geom_point(
    data = gi,
    ggplot2::aes(shape = base::ifelse(country %in% ONLINE_ONLY, "online", "general")),
    size = 0.9, alpha = 0.45, position = ggplot2::position_jitter(width = 0.08, seed = 1)
  ) +
  ggplot2::geom_line(linewidth = 0.6, linetype = "dashed") +
  ggplot2::geom_point(size = 1.8) +
  ggrepel::geom_text_repel(
    data      = gim |> dplyr::filter(year == 2025),
    ggplot2::aes(label = lab),
    size = 1.9, fontface = "bold", nudge_x = 0.25, hjust = 0, direction = "y",
    segment.size = 0.2, seed = 1
  ) +
  ggplot2::scale_shape_manual(values = base::c(general = 16, online = 1), guide = "none") +
  ggplot2::scale_x_continuous(breaks = 2023:2025, limits = base::c(2022.9, 2026.3)) +
  ggplot2::labs(
    title    = "Used genAI / an AI app in the past 12 months",
    subtitle = "Google/Ipsos, 2023-2025; wording changed each wave (dashed).\n15 countries in all three waves. US: probability panel;\nothers: online panels (hollow = online pop. only)",
    x = NULL, y = "Share of adults"
  )

# -------------------------------------------------------------------------
# Panels 2 and 3: single-year country strips
# -------------------------------------------------------------------------

strip_plot <- function(key, ttl, sub) {
  d  <- df |> dplyr::filter(panel == key, year == base::max(year))
  dm <- region_means(d)
  ggplot2::ggplot(d, ggplot2::aes(x = region, y = estimate, color = region)) +
    ggplot2::geom_point(ggplot2::aes(shape = point_key), size = 1.1, alpha = 0.6,
                        position = ggplot2::position_jitter(width = 0.15, height = 0, seed = 1)) +
    ggplot2::geom_point(data = dm, shape = 95, size = 7) +
    ggplot2::geom_text(data = dm, ggplot2::aes(label = n, y = -0.02), size = 1.8,
                       color = "gray40") +
    ggplot2::scale_shape_manual(values = SHAPES, guide = "none") +
    ggplot2::scale_x_discrete(drop = TRUE, labels = function(x) base::sub(" & ", " &\n", x)) +
    ggplot2::labs(title = ttl, subtitle = sub, x = NULL, y = "Share of adults")
}

p2 <- strip_plot(
  2, "Use AI weekly or more, 2026",
  "Gallup World Poll (probability, 15+; asks about AI in general)\nDaily + weekly categories added (hollow).\nBar = region mean; number = countries"
)
p3 <- strip_plot(
  3, "AI chatbots for news, last week, 2026",
  "Reuters Institute Digital News Report (opt-in online)\nHollow = not yet checked against the report chart"
)

# -------------------------------------------------------------------------
# Combine
# -------------------------------------------------------------------------

common <- list(
  ggplot2::scale_color_manual(values = PAL, guide = "none"),
  ggplot2::scale_y_continuous(labels = scales::label_percent(accuracy = 1),
                              limits = base::c(-0.03, 0.95),
                              breaks = base::seq(0, 0.9, by = 0.1),
                              expand = ggplot2::expansion(mult = base::c(0, 0.02))),
  fig_theme(),
  ggplot2::theme(
    plot.title    = ggplot2::element_text(size = 8, face = "bold"),
    plot.subtitle = ggplot2::element_text(size = 6, color = "gray45"),
    axis.text.x   = ggplot2::element_text(size = 5.5, angle = 35, hjust = 1)
  )
)
p1 <- p1 + common + ggplot2::theme(axis.text.x = ggplot2::element_text(size = 6, angle = 0, hjust = 0.5))
p2 <- p2 + common
p3 <- p3 + common + ggplot2::coord_cartesian(ylim = base::c(-0.03, 0.40))

p <- (p1 | p2 | p3) +
  patchwork::plot_layout(widths = base::c(1.15, 1, 0.85)) +
  patchwork::plot_annotation(
    title    = "The US compared with other regions",
    subtitle = base::paste0(
      "Each panel is one cross-national survey; the panels use different questions and are not comparable ",
      "with each other.\nRegion value = unweighted mean of the countries each survey covers. ",
      "US in black."
    ),
    caption  = "Sources, wording, region coding and comparability calls: README.md and docs/comparability_decisions.md.",
    theme    = fig_theme()
  )

# -------------------------------------------------------------------------
# Save
# -------------------------------------------------------------------------

save_fig(p, "fig_d_regions", width = 9.0, height = 4.2)
