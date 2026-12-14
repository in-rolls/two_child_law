#!/usr/bin/env Rscript
# Generate the two main figures for two_child_law.

suppressPackageStartupMessages({
  library(cli)
  library(dplyr)
  library(ggplot2)
  library(patchwork)
  library(readr)
  library(stringr)
  library(tidyr)
})

source("scripts/lib/config.R")

build_missing_middle_figure <- function(age_dens, raj_kids) {
  state_palette <- c(
    "Rajasthan 2020 (2-child ban)" = "#D55E00",
    "Uttar Pradesh 2021 (no ban)"  = "#0072B2",
    "Bihar 2021 (no rural ban)"    = "#7F7F7F"
  )

  d_age <- age_dens |>
    mutate(
      series = case_when(
        state == "Rajasthan 2020"     ~ "Rajasthan 2020 (2-child ban)",
        state == "Uttar Pradesh 2021" ~ "Uttar Pradesh 2021 (no ban)",
        state == "Bihar 2021"         ~ "Bihar 2021 (no rural ban)"
      ),
      series = factor(series, levels = names(state_palette))
    )

  p_age <- ggplot(d_age, aes(x = age_2yr + 1, y = share_pct, color = series, linetype = series)) +
    annotate("rect", xmin = 41, xmax = 50, ymin = -Inf, ymax = Inf, fill = "#FDEBD0", alpha = 0.5) +
    geom_line(linewidth = 0.85) +
    facet_wrap(~sex, ncol = 2) +
    scale_color_manual(values = state_palette) +
    scale_linetype_manual(values = c("solid", "dashed", "dotted")) +
    scale_x_continuous(breaks = seq(25, 75, by = 10)) +
    labs(
      title = "A. Candidate age distribution (GP heads, ages 21-75)",
      subtitle = "Shaded band: ages 41-50, where Rajasthan's 1995 cutoff cuts candidacy in half",
      x = "Candidate age (years, 2-year bins)",
      y = "Share of candidates (%)"
    ) +
    theme_paper(base_size = 9.5)

  d_kids <- raj_kids |>
    pivot_longer(
      cols = c(pct_gt2_total, pct_gt2_post),
      names_to = "measure",
      values_to = "pct"
    ) |>
    mutate(
      measure = recode(
        measure,
        pct_gt2_total = "Total children > 2 (grandfathered pre-1995)",
        pct_gt2_post  = "Children born after Nov 27, 1995 > 2 (barred)"
      )
    )

  p_kids <- ggplot(d_kids, aes(x = age_2yr + 1, y = pct, color = measure, linetype = measure)) +
    annotate("rect", xmin = 41, xmax = 50, ymin = -Inf, ymax = Inf, fill = "#FDEBD0", alpha = 0.5) +
    geom_line(linewidth = 0.85) +
    facet_wrap(~sex, ncol = 2) +
    scale_color_manual(values = c("#009E73", "#D55E00")) +
    scale_linetype_manual(values = c("solid", "dashed")) +
    scale_x_continuous(breaks = seq(25, 75, by = 10)) +
    scale_y_continuous(limits = c(0, 85), breaks = seq(0, 80, by = 20)) +
    labs(
      title = "B. Mechanism in Rajasthan 2020: strict post-1995 compliance, pre-1995 grandfathering",
      subtitle = "Cohorts old enough to have 3+ children before Nov 1995 re-enter the candidate pool after age 50",
      x = "Candidate age (years, 2-year bins)",
      y = "Candidates with >2 children (%)"
    ) +
    theme_paper(base_size = 9.5)

  p_age / p_kids + plot_layout(heights = c(1.05, 1))
}

build_repeal_figure <- function(repeal_est) {
  clean_label <- function(term) {
    str_remove(term, "^post:reserved")
  }

  raj_order <- c("SC (Woman)", "SC", "ST (Woman)", "General (Woman)", "OBC (Woman)", "OBC", "ST")
  d_raj <- repeal_est |>
    filter(
      state == "Rajasthan",
      model %in% c("Samiti FE + Poly log(electors)", "Samiti FE + Reserved x log(electors)"),
      term != "post"
    ) |>
    mutate(
      seat = factor(clean_label(term), levels = rev(raj_order)),
      spec = recode(
        model,
        "Samiti FE + Poly log(electors)" = "Samiti FE + quadratic log(electors)",
        "Samiti FE + Reserved x log(electors)" = "Samiti FE + seat-specific log(electors)"
      ),
      lo = estimate - 1.96 * std_error,
      hi = estimate + 1.96 * std_error
    )

  p_raj <- ggplot(d_raj, aes(x = estimate, y = seat, color = spec, shape = spec)) +
    geom_vline(xintercept = 0, linetype = "dashed", color = "#666666") +
    geom_errorbar(aes(xmin = lo, xmax = hi), orientation = "y", width = 0.22,
                  position = position_dodge(width = 0.45), linewidth = 0.6) +
    geom_point(position = position_dodge(width = 0.45), size = 2.1) +
    scale_color_manual(values = c("#0072B2", "#D55E00")) +
    labs(
      title = "A. Rajasthan repeal (2020 -> Nov 2026)",
      subtitle = "Extra candidates/GP vs. General open (95% CI, Samiti-clustered)",
      x = "Differential change in candidates per GP",
      y = NULL
    ) +
    theme_paper(base_size = 9.5) +
    theme(legend.position = "bottom", legend.direction = "vertical")

  ts_order <- c("ST (Woman)", "ST", "SC", "SC (Woman)", "General (Woman)", "BC", "BC (Woman)")
  d_ts <- repeal_est |>
    filter(state == "Telangana", outcome == "unopposed", term != "post") |>
    mutate(
      seat = factor(clean_label(term), levels = rev(ts_order)),
      est_pp = 100 * estimate,
      lo_pp = 100 * (estimate - 1.96 * std_error),
      hi_pp = 100 * (estimate + 1.96 * std_error)
    )

  p_ts <- ggplot(d_ts, aes(x = est_pp, y = seat)) +
    geom_vline(xintercept = 0, linetype = "dashed", color = "#666666") +
    geom_errorbar(aes(xmin = lo_pp, xmax = hi_pp), orientation = "y", width = 0.22,
                  color = "#009E73", linewidth = 0.65) +
    geom_point(color = "#009E73", size = 2.2) +
    labs(
      title = "B. Telangana repeal (2019 -> Dec 2025)",
      subtitle = "Unopposed share vs. General open (11,101-GP FE)",
      x = "Differential change in unopposed races (pp)",
      y = NULL
    ) +
    theme_paper(base_size = 9.5) +
    theme(plot.margin = margin(5.5, 10, 5.5, 5.5))

  p_raj + p_ts + plot_layout(widths = c(1.05, 1))
}

main <- function() {
  root <- repo_root()
  out_dir <- file.path(root, "output")
  fig_dir <- file.path(root, "figs")
  dir.create(fig_dir, showWarnings = FALSE, recursive = TRUE)

  cli_h1("02_figures: rendering manuscript figures")

  age_dens <- read_csv(file.path(out_dir, "age_density_2yr.csv"), show_col_types = FALSE)
  raj_kids <- read_csv(file.path(out_dir, "raj_children_by_age.csv"), show_col_types = FALSE)
  repeal_est <- read_csv(file.path(out_dir, "repeal_estimates.csv"), show_col_types = FALSE)

  cli_progress_step("Writing figs/missing_middle.pdf")
  p1 <- build_missing_middle_figure(age_dens, raj_kids)
  ggsave(file.path(fig_dir, "missing_middle.pdf"), p1, width = 7.4, height = 6.2, device = cairo_pdf)

  cli_progress_step("Writing figs/repeal_entry.pdf")
  p2 <- build_repeal_figure(repeal_est)
  ggsave(file.path(fig_dir, "repeal_entry.pdf"), p2, width = 7.6, height = 4.2, device = cairo_pdf)

  cli_alert_success("Rendered 2 figures in figs/")
}

if (sys.nframe() == 0L) {
  main()
}
