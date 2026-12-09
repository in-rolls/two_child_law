#!/usr/bin/env Rscript
# Compute all composition summaries, repeal DiD models, and placebo benchmarks.

suppressPackageStartupMessages({
  library(cli)
  library(readr)
})

source("scripts/lib/config.R")
source("scripts/lib/analysis.R")

main <- function() {
  root <- repo_root()
  out_dir <- file.path(root, "output")
  dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

  cli_h1("01_estimate: two-child law composition and repeal analysis")

  cli_progress_step("Verifying upstream SHA-256 hashes")
  verify_sources(root)

  cli_progress_step("Computing cross-state candidate and winner age composition")
  cand_ages <- load_candidate_ages(root)
  age_comp <- compute_age_composition(cand_ages)
  age_dens <- compute_age_density(cand_ages)
  write_csv(age_comp, file.path(out_dir, "age_composition.csv"))
  write_csv(age_dens, file.path(out_dir, "age_density_2yr.csv"))

  cli_progress_step("Computing Rajasthan 2020 children pre/post-1995 and caste-age profiles")
  raj_prof <- compute_rajasthan_children_profile(root)
  write_csv(raj_prof$by_age_2yr, file.path(out_dir, "raj_children_by_age.csv"))
  write_csv(raj_prof$by_caste, file.path(out_dir, "raj_age_by_caste.csv"))

  cli_progress_step("Estimating Rajasthan 2020 -> 2026 repeal regressions")
  raj_panel <- load_rajasthan_repeal_panel(root)
  raj_est <- estimate_rajasthan_repeal(raj_panel)

  cli_progress_step("Estimating Telangana 2019 -> 2025 linked-GP fixed-effects regressions")
  ts_panel <- load_telangana_repeal_panel(root)
  ts_est <- estimate_telangana_repeal(ts_panel)

  repeal_est <- bind_rows(raj_est, ts_est)
  write_csv(repeal_est, file.path(out_dir, "repeal_estimates.csv"))

  cli_progress_step("Computing Tamil Nadu and rural Bihar non-repeal benchmarks")
  placebo <- compute_placebo_entry(root)
  write_csv(placebo, file.path(out_dir, "placebo_entry.csv"))

  summary_meta <- list(
    raj_2020_post_cutoff_violation_pct = round(raj_prof$overall_post_violation_pct, 3),
    raj_repeal_n = nrow(raj_panel),
    ts_repeal_gps = dplyr::n_distinct(ts_panel$gp_id)
  )
  write_json(summary_meta, file.path(out_dir, "summary.json"), auto_unbox = TRUE, pretty = TRUE)

  cli_alert_success("Saved 6 analytical outputs to output/")
}

if (sys.nframe() == 0L) {
  main()
}
