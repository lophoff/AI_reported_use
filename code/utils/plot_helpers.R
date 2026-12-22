# R >= 4.5.2
# Hardware: MacBook Pro M1 Max (64GB RAM, 10 cores)
# -------------------------------------------------------------------------
# File    : plot_helpers.R
# Purpose : Shared constants and helpers for the four figure scripts
# Author  : lophoff
# Usage   : base::source("code/utils/plot_helpers.R")  # from repo root
# Notes   : Encodes the line rule in docs/comparability_decisions.md (D-a1):
#           solid line = same question, same org, same base repeated;
#           dashed line = different but comparable questions (one family);
#           hollow point = derived from published categories or not yet
#           checked against the source (status to_verify);
#           triangle = opt-in sample, circle = probability or mixed sample
# -------------------------------------------------------------------------

base::source("code/utils/grant_theme.R")

#--- Compatibility: ggplot2 < 3.5 does not know plot.tag.location, which
#    grant_theme() sets. Drop that one element on older ggplot2 so the
#    scripts also run there; on ggplot2 >= 3.5 nothing changes.
if (utils::packageVersion("ggplot2") < "3.5.0") {
  grant_theme_full <- grant_theme
  grant_theme <- function(base_size = 8) {
    th <- grant_theme_full(base_size = base_size)
    th[["plot.tag.location"]] <- NULL
    th
  }
}

#--- Paths and sizes (match 01_survey/code/05_viz_trends.R)
DIR_DATA       <- "data"
DIR_FIG        <- "out/figures"
FULL_WIDTH_IN  <- 6.5
FULL_HEIGHT_IN <- 4.0

#--- Read one plot table and add the marker columns
read_plot_data <- function(file) {
  readr::read_csv(base::file.path(DIR_DATA, file), show_col_types = FALSE) |>
    dplyr::mutate(
      plot_date = base::as.Date(plot_date),
      hollow    = derived | base::grepl("to_verify", status),
      sample    = base::ifelse(sample_type == "opt-in", "Opt-in sample",
                               "Probability or mixed sample"),
      point_key = base::paste(sample, base::ifelse(hollow, "hollow", "filled"))
    )
}

#--- Shapes: 16 filled circle, 1 hollow circle, 17 filled triangle,
#    2 hollow triangle
SHAPES <- base::c(
  "Probability or mixed sample filled" = 16,
  "Probability or mixed sample hollow" = 1,
  "Opt-in sample filled"               = 17,
  "Opt-in sample hollow"               = 2
)

#--- Last point of each series (where its source label goes)
last_points <- function(df, ...) {
  df |>
    dplyr::group_by(series_id, ...) |>
    dplyr::slice_max(plot_date, n = 1, with_ties = FALSE) |>
    dplyr::ungroup()
}

#--- Series with more than one point (drawn with a solid line)
repeat_series <- function(df, ...) {
  df |>
    dplyr::group_by(series_id, ...) |>
    dplyr::filter(dplyr::n() > 1) |>
    dplyr::ungroup()
}

#--- Families with points from more than one series (dashed line)
mixed_families <- function(df, ...) {
  df |>
    dplyr::group_by(family, ...) |>
    dplyr::filter(dplyr::n_distinct(series_id) > 1) |>
    dplyr::arrange(plot_date, .by_group = TRUE) |>
    dplyr::ungroup()
}

#--- Unlabeled points along every drawn line, added to the label data so that
#    ggrepel keeps survey names off the lines and off unlabeled points.
#    `df` holds one panel; `path_cols` are the columns that define one path
line_obstacles <- function(df, path_cols, step_days = 6) {
  along <- function(d, ...) {
    if (base::nrow(d) < 2) return(d[0, ])
    d    <- d[base::order(d$plot_date), ]
    segs <- base::lapply(base::seq_len(base::nrow(d) - 1), function(i) {
      span <- base::abs(base::as.numeric(d$plot_date[i + 1] - d$plot_date[i]))
      rise <- base::abs(d$estimate[i + 1] - d$estimate[i])
      n    <- base::max(3, base::ceiling(span / step_days), base::ceiling(rise / 0.01))
      out  <- d[base::rep(i, n), ]
      w    <- base::seq(0, 1, length.out = n)
      out$plot_date <- d$plot_date[i] + w * base::as.numeric(d$plot_date[i + 1] - d$plot_date[i])
      out$estimate  <- d$estimate[i] + w * (d$estimate[i + 1] - d$estimate[i])
      out
    })
    dplyr::bind_rows(segs)
  }
  lines <- base::lapply(path_cols, function(col) {
    dplyr::bind_rows(base::lapply(base::split(df, df[[col]]), along))
  })
  dplyr::bind_rows(df, lines) |> dplyr::mutate(label = "")
}

#--- Theme additions used by every figure (title/subtitle as in 05_viz)
fig_theme <- function() {
  grant_theme(base_size = 8) +
    ggplot2::theme(
      plot.title      = ggplot2::element_text(size = 10, face = "bold"),
      plot.subtitle   = ggplot2::element_text(size = 7, color = "gray45"),
      plot.caption    = ggplot2::element_text(size = 5.5, color = "gray45", hjust = 0),
      legend.position = "bottom",
      legend.text     = ggplot2::element_text(size = 6),
      legend.title    = ggplot2::element_text(size = 6.5),
      strip.text      = ggplot2::element_text(size = 7.5, face = "bold")
    )
}

#--- Save PDF (cairo, as in 05_viz) and PNG for the README
save_fig <- function(p, name, width = FULL_WIDTH_IN, height = FULL_HEIGHT_IN) {
  ggplot2::ggsave(base::file.path(DIR_FIG, base::paste0(name, ".pdf")), p,
                  width = width, height = height, device = grDevices::cairo_pdf)
  ggplot2::ggsave(base::file.path(DIR_FIG, base::paste0(name, ".png")), p,
                  width = width, height = height, dpi = 200, bg = "white")
  base::message("Saved: ", base::file.path(DIR_FIG, name), ".pdf/.png")
}
