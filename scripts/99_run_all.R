#!/usr/bin/env Rscript
# Run the full two_child_law analysis, figure, and table pipeline.

suppressPackageStartupMessages(library(cli))

run_stage <- function(script) {
  cli_rule(script)
  status <- system2("Rscript", c("--vanilla", script))
  if (!identical(status, 0L)) {
    stop("Stage failed: ", script, " (exit ", status, ")", call. = FALSE)
  }
}

main <- function() {
  for (s in c("scripts/01_estimate.R", "scripts/02_figures.R", "scripts/03_tables.R")) {
    run_stage(s)
  }
  cli_alert_success("All stages completed cleanly.")
}

if (sys.nframe() == 0L) {
  main()
}
