#!/usr/bin/env Rscript
# Generate booktabs LaTeX tables for two_child_law.

suppressPackageStartupMessages({
  library(cli)
  library(dplyr)
  library(readr)
  library(stringr)
  library(tidyr)
})

source("scripts/lib/config.R")

write_age_composition_table <- function(age_comp, raj_caste, path) {
  state_order <- c("Rajasthan 2020", "Uttar Pradesh 2021", "Bihar 2021")
  panel_rows <- function(df) {
    df <- df |>
      filter(state %in% state_order) |>
      mutate(state = factor(state, levels = state_order)) |>
      arrange(sex, state)
    vapply(seq_len(nrow(df)), function(i) {
      r <- df[i, ]
      sprintf(
        "%s (%s) & %s & %s & %s & %s & %s & %s & %s \\\\",
        r$state, substr(r$sex, 1L, 1L),
        fmt_int(r$n), fmt_num(r$mean_age, 1L),
        fmt_num(r[["21-30"]], 1L), fmt_num(r[["31-40"]], 1L),
        fmt_num(r[["41-50"]], 1L), fmt_num(r[["51-60"]], 1L),
        fmt_num(r[["61+"]], 1L)
      )
    }, character(1))
  }

  caste_order <- c("GEN", "OBC", "ST", "SC")
  caste_rows <- raj_caste |>
    filter(sex == "Female") |>
    mutate(caste = factor(caste, levels = caste_order)) |>
    arrange(caste)
  caste_lines <- vapply(seq_len(nrow(caste_rows)), function(i) {
    r <- caste_rows[i, ]
    sprintf(
      "Rajasthan 2020 Female -- %s & %s & %s & %s & %s & %s & %s & %s \\\\",
      r$caste,
      fmt_int(r$n), fmt_num(r$mean_age, 1L),
      fmt_num(r[["21-30"]], 1L), fmt_num(r[["31-40"]], 1L),
      fmt_num(r[["41-50"]], 1L), fmt_num(r[["51-60"]], 1L),
      fmt_num(r[["61+"]], 1L)
    )
  }, character(1))

  lines <- c(
    "\\begin{table}[!htbp]",
    "\\centering",
    "\\caption{Age distribution of Gram Panchayat head candidates and winners (\\%)}",
    "\\label{tab:age_composition}",
    "\\small",
    "\\begin{tabular}{lrrrrrrr}",
    "\\toprule",
    "Sample & $N$ & Mean age & 21--30 & 31--40 & \\textbf{41--50} & 51--60 & 61+ \\\\",
    "\\midrule",
    "\\multicolumn{8}{l}{\\textit{Panel A: All candidates}} \\\\",
    panel_rows(filter(age_comp, sample == "All candidates")),
    "\\midrule",
    "\\multicolumn{8}{l}{\\textit{Panel B: Elected winners (Sarpanches / Pradhans / Mukhiyas)}} \\\\",
    panel_rows(filter(age_comp, sample == "Winners")),
    "\\midrule",
    "\\multicolumn{8}{l}{\\textit{Panel C: Rajasthan 2020 female candidates by caste}} \\\\",
    caste_lines,
    "\\bottomrule",
    "\\end{tabular}",
    "\\begin{minipage}{0.96\\linewidth}",
    "\\vspace{0.3em}\\footnotesize",
    "\\textit{Notes:} Rajasthan had a two-child rule with exceptions (Section 19). Uttar Pradesh and rural Bihar had no two-child ban. Row shares (ages 21--99) sum to 100\\%.",
    "\\end{minipage}",
    "\\end{table}"
  )
  writeLines(lines, path)
}

write_repeal_table <- function(repeal_est, path) {
  term_specs <- tibble(
    term_raj = c("post", "post:reservedGeneral (Woman)", "post:reservedOBC", "post:reservedOBC (Woman)",
                 "post:reservedSC", "post:reservedSC (Woman)", "post:reservedST", "post:reservedST (Woman)"),
    term_ts  = c("post", "post:reservedGeneral (Woman)", "post:reservedBC", "post:reservedBC (Woman)",
                 "post:reservedSC", "post:reservedSC (Woman)", "post:reservedST", "post:reservedST (Woman)"),
    label    = c("Post (General open)", "Post $\\times$ General (Woman)", "Post $\\times$ OBC / BC",
                 "Post $\\times$ OBC / BC (Woman)", "Post $\\times$ SC", "Post $\\times$ SC (Woman)",
                 "Post $\\times$ ST", "Post $\\times$ ST (Woman)")
  )

  cell <- function(df, term_val, scale = 1, digits = 2L) {
    row <- df |> filter(term == term_val)
    if (nrow(row) != 1L) return(c("--", ""))
    est <- fmt_num(row$estimate * scale, digits)
    se <- fmt_num(row$std_error * scale, digits)
    st <- fmt_stars(row$p_value)
    c(paste0(est, st), paste0("(", se, ")"))
  }

  r1 <- filter(repeal_est, state == "Rajasthan", model == "Poly log(electors)")
  r2 <- filter(repeal_est, state == "Rajasthan", model == "Samiti FE + Poly log(electors)")
  r3 <- filter(repeal_est, state == "Rajasthan", model == "Samiti FE + Reserved x log(electors)")
  t1 <- filter(repeal_est, state == "Telangana", outcome == "candidates")
  t2 <- filter(repeal_est, state == "Telangana", outcome == "unopposed")

  body_lines <- character()
  for (i in seq_len(nrow(term_specs))) {
    c1 <- cell(r1, term_specs$term_raj[i], 1, 2L)
    c2 <- cell(r2, term_specs$term_raj[i], 1, 2L)
    c3 <- cell(r3, term_specs$term_raj[i], 1, 2L)
    c4 <- cell(t1, term_specs$term_ts[i], 1, 2L)
    c5 <- cell(t2, term_specs$term_ts[i], 100, 1L)
    body_lines <- c(
      body_lines,
      sprintf("%s & %s & %s & %s & %s & %s \\\\", term_specs$label[i], c1[1], c2[1], c3[1], c4[1], c5[1]),
      sprintf(" & %s & %s & %s & %s & %s \\\\", c1[2], c2[2], c3[2], c4[2], c5[2])
    )
  }

  n_row <- sprintf(
    "Observations & %s & %s & %s & %s & %s \\\\",
    fmt_int(r1$n_obs[1]), fmt_int(r2$n_obs[1]), fmt_int(r3$n_obs[1]),
    fmt_int(t1$n_obs[1]), fmt_int(t2$n_obs[1])
  )
  r2_row <- sprintf(
    "$R^2$ & %s & %s & %s & %s & %s \\\\",
    fmt_num(r1$r2[1], 3L), fmt_num(r2$r2[1], 3L), fmt_num(r3$r2[1], 3L),
    fmt_num(t1$r2[1], 3L), fmt_num(t2$r2[1], 3L)
  )

  lines <- c(
    "\\begin{table}[!htbp]",
    "\\centering",
    "\\caption{Candidate entry and unopposed races after the 2025--2026 two-child repeals}",
    "\\label{tab:repeal_estimates}",
    "\\footnotesize",
    "\\setlength{\\tabcolsep}{4pt}",
    "\\begin{tabular}{lccccc}",
    "\\toprule",
    " & \\multicolumn{3}{c}{Rajasthan (2020 $\\rightarrow$ 2026)} & \\multicolumn{2}{c}{Telangana (2019 $\\rightarrow$ Dec 2025)} \\\\",
    "\\cmidrule(lr){2-4} \\cmidrule(lr){5-6}",
    " & Candidates & Candidates & Candidates & Candidates & Unopposed (pp) \\\\",
    " & (1) & (2) & (3) & (4) & (5) \\\\",
    "\\midrule",
    body_lines,
    "\\midrule",
    "Fixed effects & None & Samiti & Samiti & GP & GP \\\\",
    "Size controls & Quad.\\ $\\log(\\text{el.})$ & Quad.\\ $\\log(\\text{el.})$ & Seat $\\times \\log(\\text{el.})$ & GP FE & GP FE \\\\",
    n_row,
    r2_row,
    "\\bottomrule",
    "\\end{tabular}",
    "\\begin{minipage}{0.96\\linewidth}",
    "\\vspace{0.3em}\\footnotesize",
    "\\textit{Notes:} Interactions measure changes relative to General open seats. All models include seat-category effects. Rajasthan groups observations by district and Panchayat Samiti name for fixed effects and clustering. Telangana clusters by mandal. Unopposed means one recorded candidate. Tests are pointwise. $^{***}\\,p<0.001$; $^{**}\\,p<0.01$; $^{*}\\,p<0.05$.",
    "\\end{minipage}",
    "\\end{table}"
  )
  writeLines(lines, path)
}

main <- function() {
  root <- repo_root()
  out_dir <- file.path(root, "output")
  tab_dir <- file.path(root, "tabs")
  dir.create(tab_dir, showWarnings = FALSE, recursive = TRUE)

  cli_h1("03_tables: generating LaTeX tables")

  age_comp <- read_csv(file.path(out_dir, "age_composition.csv"), show_col_types = FALSE)
  raj_caste <- read_csv(file.path(out_dir, "raj_age_by_caste.csv"), show_col_types = FALSE)
  repeal_est <- read_csv(file.path(out_dir, "repeal_estimates.csv"), show_col_types = FALSE)

  cli_progress_step("Writing tabs/age_composition.tex")
  write_age_composition_table(age_comp, raj_caste, file.path(tab_dir, "age_composition.tex"))

  cli_progress_step("Writing tabs/repeal_estimates.tex")
  write_repeal_table(repeal_est, file.path(tab_dir, "repeal_estimates.tex"))

  cli_alert_success("Generated 2 tables in tabs/")
}

if (sys.nframe() == 0L) {
  main()
}
