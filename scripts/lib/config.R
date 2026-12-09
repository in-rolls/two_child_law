# Shared paths, input verification, and formatting helpers for two_child_law.

suppressPackageStartupMessages({
  library(digest)
  library(ggplot2)
  library(jsonlite)
})

repo_root <- function() {
  if (file.exists("data_sources.json")) {
    return(normalizePath(".", winslash = "/", mustWork = TRUE))
  }
  if (file.exists("../data_sources.json")) {
    return(normalizePath("..", winslash = "/", mustWork = TRUE))
  }
  stop("Cannot locate two_child_law repository root (missing data_sources.json).", call. = FALSE)
}

load_source_manifest <- function(root = repo_root()) {
  read_json(file.path(root, "data_sources.json"), simplifyVector = TRUE)
}

source_path <- function(key, root = repo_root()) {
  manifest <- load_source_manifest(root)
  if (!key %in% names(manifest)) {
    stop("Unknown data source key: ", key, call. = FALSE)
  }
  normalizePath(file.path(root, manifest[[key]]$path), winslash = "/", mustWork = TRUE)
}

verify_sources <- function(root = repo_root()) {
  manifest <- load_source_manifest(root)
  rows <- lapply(names(manifest), function(key) {
    entry <- manifest[[key]]
    p <- file.path(root, entry$path)
    exists_flag <- file.exists(p)
    actual <- if (exists_flag) unname(digest(file = p, algo = "sha256")) else NA_character_
    data.frame(
      key = key,
      path = entry$path,
      exists = exists_flag,
      ok = exists_flag && identical(actual, entry$sha256),
      stringsAsFactors = FALSE
    )
  })
  res <- do.call(rbind, rows)
  if (!all(res$ok)) {
    bad <- paste(res$key[!res$ok], collapse = ", ")
    stop("Upstream source verification failed for: ", bad, call. = FALSE)
  }
  invisible(res)
}

AGE_BREAKS <- c(20, 30, 40, 50, 60, 100)
AGE_LABELS <- c("21-30", "31-40", "41-50", "51-60", "61+")

GRAD_REGEX <- paste0(
  "GRAD|POST|MASTER|PHD|B[.]?A|B[.]?SC|B[.]?COM|B[.]?ED|",
  "M[.]?A|M[.]?SC|LLB|MBBS|DEGREE|स्नातक|परास्नातक"
)

fmt_num <- function(x, digits = 2L) {
  zero_tol <- 0.5 * 10^(-digits)
  vapply(x, function(val) {
    if (is.na(val)) return("--")
    if (abs(val) < zero_tol) val <- 0
    if (val < 0) {
      sprintf("\\ensuremath{-}%.*f", digits, abs(val))
    } else {
      sprintf("%.*f", digits, val)
    }
  }, character(1))
}

fmt_int <- function(x) {
  formatC(as.integer(round(x)), format = "d", big.mark = ",")
}

fmt_stars <- function(p) {
  ifelse(p < 0.001, "***", ifelse(p < 0.01, "**", ifelse(p < 0.05, "*", "")))
}

theme_note <- function(base_size = 10) {
  theme_minimal(base_size = base_size) +
    theme(
      panel.grid.minor = element_blank(),
      panel.grid.major.x = element_blank(),
      strip.text = element_text(face = "bold", size = base_size),
      plot.title = element_text(face = "bold", size = base_size + 1),
      plot.subtitle = element_text(color = "#444444", size = base_size - 1),
      legend.position = "bottom",
      legend.title = element_blank(),
      axis.title = element_text(size = base_size - 0.5)
    )
}
