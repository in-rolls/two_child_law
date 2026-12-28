# Verify LaTeX table cleanliness, figure existence, and manuscript-artifact sync.

suppressPackageStartupMessages(library(stringr))

root <- normalizePath(file.path("..", ".."), winslash = "/", mustWork = TRUE)
tex_main <- paste(readLines(file.path(root, "ms", "main.tex"), warn = FALSE), collapse = "\n")

test_that("every generated table and figure is referenced in ms/main.tex", {
  tab_files <- list.files(file.path(root, "tabs"), pattern = "\\.tex$", full.names = TRUE)
  fig_files <- list.files(file.path(root, "figs"), pattern = "\\.pdf$", full.names = TRUE)
  expect_equal(length(tab_files), 2L)
  expect_equal(length(fig_files), 2L)

  for (f in tab_files) {
    expect_true(str_detect(tex_main, fixed(basename(f))), info = paste("Unreferenced table:", basename(f)))
  }
  for (f in fig_files) {
    expect_true(str_detect(tex_main, fixed(basename(f))), info = paste("Unreferenced figure:", basename(f)))
  }
})

test_that("generated LaTeX tables contain no signed zeros or raw ASCII minus signs", {
  for (f in list.files(file.path(root, "tabs"), pattern = "\\.tex$", full.names = TRUE)) {
    txt <- paste(readLines(f, warn = FALSE), collapse = "\n")
    expect_false(str_detect(txt, "(-|\\\\ensuremath\\{-\\})0\\.0+(?![0-9])"),
                 info = paste("Signed zero in", basename(f)))
    expect_false(str_detect(txt, "(?<=[&( ])-[0-9]"),
                 info = paste("Raw ASCII minus sign in", basename(f)))
  }
})

test_that("manuscript prose stays concise (under 600 words of body text)", {
  body <- str_extract(tex_main, "(?s)\\\\begin\\{document\\}.*\\\\bibliography")
  clean <- body |>
    str_remove_all("\\\\begin\\{figure\\}.*?\\\\end\\{figure\\}") |>
    str_remove_all("\\\\input\\{[^}]+\\}") |>
    str_remove_all("\\\\[a-zA-Z]+(\\[[^\\]]*\\])?(\\{[^}]*\\})?") |>
    str_replace_all("[^A-Za-z0-9']+", " ") |>
    str_squish()
  n_words <- length(str_split(clean, " ")[[1]])
  expect_lt(n_words, 600L)
})

test_that("the note distinguishes adjusted and relative changes", {
  expect_true(str_detect(tex_main, fixed("506,865")))
  expect_true(str_detect(tex_main, fixed("+0.71")))
  expect_true(str_detect(tex_main, fixed("+0.79")))
  expect_false(str_detect(tex_main, fixed("two direct effects")))
})
