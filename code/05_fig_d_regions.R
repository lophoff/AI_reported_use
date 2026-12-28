# R >= 4.5.2
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : 05_fig_d_regions.R
# Purpose : Figure (d): the US compared with Europe and other world regions
# Author  : lophoff
# Usage   : Rscript code/05_fig_d_regions.R   # from repo root
# Notes   : Input data/plot_d_regions.csv. Four cross-national sources,
#           one panel each; they are never pooled with each other
#           (docs/comparability_decisions.md, D-d1 to D-d6). Region value =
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

#--- Reuters: these samples stand for younger English speakers online, not the
#    national population; shown as crosses, left out of region means (D-d6)
ENGLISH_ONLY <- base::c("IND", "KEN", "NGA", "ZAF")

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

strip_plot <- function(key, ttl, sub, apart = base::character(0)) {
  d     <- df |> dplyr::filter(panel == key) |> dplyr::filter(year == base::max(year))
  other <- d |> dplyr::filter(country %in% apart)
  d     <- d |> dplyr::filter(!country %in% apart)
  dm    <- region_means(d)
  ggplot2::ggplot(d, ggplot2::aes(x = region, y = estimate, color = region)) +
    ggplot2::geom_point(ggplot2::aes(shape = point_key), size = 1.1, alpha = 0.6,
                        position = ggplot2::position_jitter(width = 0.15, height = 0, seed = 1)) +
    ggplot2::geom_point(data = other, shape = 4, size = 1.1, alpha = 0.8) +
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
  "Reuters Institute Digital News Report (opt-in online)\nCross = younger English speakers, not averaged\nHollow = rounded value, not yet checked",
  apart = ENGLISH_ONLY
)

# -------------------------------------------------------------------------
# Panel 4: Europe by country, Eurostat 2025 and 2026
# -------------------------------------------------------------------------

#--- Countries in order of their 2026 value; the UK stands apart on the right
#    because it comes from another survey with another age range (D-d5)
eu <- df |>
  dplyr::filter(panel == 4) |>
  dplyr::mutate(
    set  = base::ifelse(org == "Eurostat", "Eurostat", "UK"),
    wave = base::ifelse(set == "UK", "UK survey (DSIT), Nov 2025 to Mar 2026, ages 16+",
                        base::paste("Eurostat", year))
  )
ord <- eu |>
  dplyr::filter(year == 2026) |>
  dplyr::arrange(set, dplyr::desc(estimate)) |>
  dplyr::pull(label)
eu <- eu |> dplyr::mutate(label = base::factor(label, levels = ord))

eu_change <- eu |>
  dplyr::filter(set == "Eurostat") |>
  dplyr::group_by(label) |>
  dplyr::filter(dplyr::n() == 2) |>
  dplyr::summarize(lo = base::min(estimate), hi = base::max(estimate), .groups = "drop")

WAVES <- base::c("Eurostat 2025", "Eurostat 2026",
                 "UK survey (DSIT), Nov 2025 to Mar 2026, ages 16+")

p4 <- ggplot2::ggplot(eu, ggplot2::aes(x = label, y = estimate)) +
  ggplot2::geom_segment(data = eu_change,
                        ggplot2::aes(xend = label, y = lo, yend = hi),
                        linewidth = 0.4, color = "gray70") +
  ggplot2::geom_point(ggplot2::aes(color = wave, shape = wave), size = 1.9) +
  ggplot2::geom_vline(xintercept = base::length(ord) - 0.5, linewidth = 0.3,
                      linetype = "dotted", color = "gray50") +
  ggplot2::geom_text(
    data = eu |> dplyr::filter(year == 2026, country %in% base::c("MULTI", "GBR")),
    ggplot2::aes(label = scales::percent(estimate, accuracy = 1)),
    size = 2.1, fontface = "bold", vjust = -0.9
  ) +
  ggplot2::scale_x_discrete(limits = ord) +
  ggplot2::scale_color_manual(
    values = stats::setNames(base::c("#bcbddc", "#54278f", "#d95f02"), WAVES),
    breaks = WAVES, name = NULL
  ) +
  ggplot2::scale_shape_manual(
    values = stats::setNames(base::c(16, 16, 18), WAVES), breaks = WAVES, name = NULL
  ) +
  ggplot2::scale_y_continuous(labels = scales::label_percent(accuracy = 1),
                              limits = base::c(0, 0.8), breaks = base::seq(0, 0.8, by = 0.2),
                              expand = ggplot2::expansion(mult = base::c(0, 0.02))) +
  ggplot2::labs(
    title    = "Europe: used generative AI in the past 3 months, 2025 and 2026",
    subtitle = base::paste0(
      "Eurostat, ages 16-74 (probability). Same definition and reference period in both years. ",
      "This survey does not cover the US or the UK; the UK figure is from a national survey."
    ),
    x = NULL, y = "Share of people"
  ) +
  fig_theme() +
  ggplot2::theme(
    plot.title      = ggplot2::element_text(size = 8, face = "bold"),
    plot.subtitle   = ggplot2::element_text(size = 6, color = "gray45"),
    axis.text.x     = ggplot2::element_text(
      size = 6, angle = 45, hjust = 1,
      face = base::ifelse(ord == "EU average", "bold", "plain")
    ),
    legend.position = "bottom",
    legend.margin   = ggplot2::margin(0, 0, 0, 0)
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

top <- (p1 | p2 | p3) + patchwork::plot_layout(widths = base::c(1.15, 1, 0.85))
p <- top / p4 +
  patchwork::plot_layout(heights = base::c(1.25, 1)) +
  patchwork::plot_annotation(
    title    = "The US compared with other regions",
    subtitle = base::paste0(
      "Each panel is one cross-national survey; the panels use different questions and are not comparable ",
      "with each other.\nTop row: region value = unweighted mean of the countries each survey covers. ",
      "US in black."
    ),
    caption  = "Sources, wording, region coding and comparability calls: README.md and docs/comparability_decisions.md.",
    theme    = fig_theme()
  )

# -------------------------------------------------------------------------
# Save
# -------------------------------------------------------------------------

save_fig(p, "fig_d_regions", width = 9.0, height = 7.2)
