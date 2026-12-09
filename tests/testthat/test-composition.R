# Verify candidate and winner age composition and Rajasthan 1995 cutoff compliance.

suppressPackageStartupMessages({
  library(dplyr)
  library(readr)
})

root <- normalizePath(file.path("..", ".."), winslash = "/", mustWork = TRUE)
age_comp <- read_csv(file.path(root, "output", "age_composition.csv"), show_col_types = FALSE)
raj_kids <- read_csv(file.path(root, "output", "raj_children_by_age.csv"), show_col_types = FALSE)
raj_caste <- read_csv(file.path(root, "output", "raj_age_by_caste.csv"), show_col_types = FALSE)

test_that("age-bin percentages sum to 100% for every state, sex, and sample", {
  sums <- rowSums(age_comp[, c("21-30", "31-40", "41-50", "51-60", "61+")])
  expect_true(all(abs(sums - 100) < 1e-6))

  caste_sums <- rowSums(raj_caste[, c("21-30", "31-40", "41-50", "51-60", "61+")])
  expect_true(all(abs(caste_sums - 100) < 1e-6))
})

test_that("Rajasthan 2020 exhibits the missing 41-50 middle for candidates and winners", {
  for (smp in c("All candidates", "Winners")) {
    for (sx in c("Female", "Male")) {
      raj_41_50 <- age_comp |> filter(sample == smp, state == "Rajasthan 2020", sex == sx) |> pull(`41-50`)
      up_41_50 <- age_comp |> filter(sample == smp, state == "Uttar Pradesh 2021", sex == sx) |> pull(`41-50`)
      bih_41_50 <- age_comp |> filter(sample == smp, state == "Bihar 2021", sex == sx) |> pull(`41-50`)
      expect_lt(raj_41_50, up_41_50 - 8)
      expect_lt(raj_41_50, bih_41_50 - 10)
    }
  }
})

test_that("Rajasthan 2020 enforces near-universal post-1995 compliance with pre-1995 grandfathering", {
  expect_true(all(raj_kids$pct_gt2_post < 2.0))
  young_gt2 <- raj_kids |> filter(sex == "Female", age_2yr <= 35) |> pull(pct_gt2_total) |> mean()
  old_gt2 <- raj_kids |> filter(sex == "Female", age_2yr >= 61) |> pull(pct_gt2_total) |> mean()
  expect_lt(young_gt2, 2.0)
  expect_gt(old_gt2, 65.0)
})
