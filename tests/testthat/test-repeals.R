# Verify repeal DiD regressions against independent base-R / first-difference routes.

suppressPackageStartupMessages({
  library(dplyr)
  library(readr)
})

root <- normalizePath(file.path("..", ".."), winslash = "/", mustWork = TRUE)
source(file.path(root, "scripts", "lib", "config.R"))
source(file.path(root, "scripts", "lib", "analysis.R"))

est <- read_csv(file.path(root, "output", "repeal_estimates.csv"), show_col_types = FALSE)

test_that("Rajasthan pooled quadratic model matches base stats::lm exactly", {
  raj_df <- load_rajasthan_repeal_panel(root)
  lm_fit <- lm(candidates ~ post * reserved + log_electors + log_electors_sq, data = raj_df)
  saved <- est |> filter(state == "Rajasthan", model == "Poly log(electors)")
  for (i in seq_len(nrow(saved))) {
    tm <- saved$term[i]
    expect_equal(saved$estimate[i], unname(coef(lm_fit)[tm]), tolerance = 1e-10)
  }
})

test_that("Telangana GP-FE panel matches manual first-difference OLS exactly", {
  ts_long <- load_telangana_repeal_panel(root)
  t19 <- ts_long |> filter(year == 2019L) |> arrange(gp_id)
  t25 <- ts_long |> filter(year == 2025L) |> arrange(gp_id)
  expect_identical(t19$gp_id, t25$gp_id)

  cats <- setdiff(levels(ts_long$reserved), "General")
  x_mat <- cbind(post = rep(1, nrow(t25)))
  for (ct in cats) {
    d25 <- as.numeric(t25$reserved == ct)
    d19 <- as.numeric(t19$reserved == ct)
    x_mat <- cbind(x_mat, d25 - d19, d25)
    colnames(x_mat)[(ncol(x_mat) - 1L):ncol(x_mat)] <- c(paste0("main:", ct), paste0("post:reserved", ct))
  }

  fd_cand <- lm.fit(x_mat, t25$candidates - t19$candidates)$coefficients
  saved_cand <- est |> filter(state == "Telangana", outcome == "candidates")
  for (i in seq_len(nrow(saved_cand))) {
    expect_equal(saved_cand$estimate[i], unname(fd_cand[saved_cand$term[i]]), tolerance = 1e-10)
  }

  fd_unopp <- lm.fit(x_mat, t25$unopposed - t19$unopposed)$coefficients
  saved_unopp <- est |> filter(state == "Telangana", outcome == "unopposed")
  for (i in seq_len(nrow(saved_unopp))) {
    expect_equal(saved_unopp$estimate[i], unname(fd_unopp[saved_unopp$term[i]]), tolerance = 1e-10)
  }
})
