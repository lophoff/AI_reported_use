# Shared plot theme for all analyses.
# Usage: source("utils/grant_theme.R")

grant_theme <- function(base_size = 8) {
  ggplot2::theme_classic(base_size = base_size) +
    ggplot2::theme(
      plot.margin = ggplot2::margin(4, 4, 4, 4, unit = "pt"),
      plot.background  = ggplot2::element_rect(fill = "white", colour = NA),
      panel.background = ggplot2::element_rect(fill = "white", colour = NA),
      panel.grid.major = ggplot2::element_blank(),
      panel.grid.minor = ggplot2::element_blank(),
      plot.tag = ggplot2::element_text(
        face   = "bold",
        margin = ggplot2::margin(t = 1.5, r = 0, b = 0, l = 0, unit = "pt")
      ),
      plot.tag.position = c(0.02, 0.98),
      plot.tag.location = "plot",
      plot.title = ggplot2::element_text(
        size   = base_size,
        face   = "plain",
        hjust  = 0,
        margin = ggplot2::margin(b = 2, unit = "pt")
      ),
      plot.subtitle = ggplot2::element_text(
        size   = base_size - 2,
        face   = "plain",
        hjust  = 0,
        margin = ggplot2::margin(b = 2, unit = "pt")
      ),
      axis.title = ggplot2::element_text(size = base_size),
      axis.text  = ggplot2::element_text(size = base_size - 2),
      strip.background = ggplot2::element_blank(),
      strip.text = ggplot2::element_text(size = base_size - 2, face = "plain"),
      legend.position = "none"
    )
}

# -------------------------------------------------------------------------
# BOLD-WIDTH CALIBRATION (measured 2026-07-31, 02_comscore caption font)
# -------------------------------------------------------------------------
# When wrapping ggtext/markdown captions to even visual row lengths, BOLD
# glyphs in this theme's font run ~1.24x the width of regular glyphs
# (empirically calibrated against rendered rows in
# fig_saiw_hte_gateway_by_period_ATT.pdf). Wrap on RENDERED units:
#   units = nchar(markdown-stripped text) + 0.24 * nchar(bold spans)
# Reference implementation: rendered_units()/flow_body() in
# 02_comscore/code/07n_viz_gateway_by_period.R. Recalibrate if the theme
# font changes.
