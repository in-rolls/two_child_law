# Verify upstream source manifests and SHA-256 hashes.

source(file.path("..", "..", "scripts", "lib", "config.R"))

test_that("all 13 pinned upstream parquet inputs exist and match SHA-256", {
  root <- normalizePath(file.path("..", ".."), winslash = "/", mustWork = TRUE)
  res <- verify_sources(root)
  expect_equal(nrow(res), 13L)
  expect_true(all(res$exists))
  expect_true(all(res$ok))
})
