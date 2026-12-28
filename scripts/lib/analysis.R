# Core estimators for candidate composition and 2025-2026 repeal entry effects.

suppressPackageStartupMessages({
  library(arrow)
  library(dplyr)
  library(fixest)
  library(stringr)
  library(tidyr)
})

normalize_name <- function(x, strip_samiti = FALSE) {
  out <- toupper(as.character(x))
  if (strip_samiti) {
    out <- str_remove_all(out, "PANCHAYAT[[:space:]]+SAMITI")
  }
  out |> str_remove_all("[^A-Z0-9 ]") |> str_squish()
}

load_candidate_ages <- function(root = repo_root()) {
  specs <- list(
    list(state = "Rajasthan 2020", policy = "Two-child ban", key = "raj_candidates", yr = 2020L),
    list(state = "Uttar Pradesh 2021", policy = "No ban", key = "up_candidates", yr = 2021L),
    list(state = "Bihar 2016", policy = "No rural ban", key = "bihar_candidates", yr = 2016L),
    list(state = "Bihar 2021", policy = "No rural ban", key = "bihar_candidates", yr = 2021L)
  )

  rows <- lapply(specs, function(s) {
    df <- read_parquet(source_path(s$key, root)) |>
      filter(year == s$yr, tier == "gp_head")
    ed_col <- if ("candidate_education" %in% names(df)) as.character(df$candidate_education) else NA_character_
    caste_col <- if ("candidate_caste" %in% names(df)) as.character(df$candidate_caste) else NA_character_
    win_col <- intersect(c("elected", "is_winner", "winner"), names(df))
    is_win <- if (length(win_col) > 0L) {
      as.character(df[[win_col[1]]]) %in% c("1", "1.0", "TRUE", "true")
    } else {
      rep(NA, nrow(df))
    }

    tibble(
      state = s$state,
      policy = s$policy,
      age = suppressWarnings(as.numeric(df$candidate_age)),
      sex = case_when(
        as.character(df$candidate_woman) %in% c("1", "1.0", "TRUE") ~ "Female",
        as.character(df$candidate_woman) %in% c("0", "0.0", "FALSE") ~ "Male",
        TRUE ~ NA_character_
      ),
      caste_raw = caste_col,
      education_raw = ed_col,
      is_winner = is_win
    ) |>
      filter(!is.na(age), age >= 21, age <= 99, !is.na(sex)) |>
      mutate(
        age_bin = cut(age, breaks = AGE_BREAKS, labels = AGE_LABELS),
        has_education = !is.na(education_raw) & str_trim(education_raw) != "",
        is_graduate = if_else(has_education, str_detect(toupper(education_raw), GRAD_REGEX), NA)
      )
  })

  bind_rows(rows)
}

compute_age_composition <- function(candidates_df) {
  summarise_group <- function(df, group_label) {
    counts <- df |>
      count(state, policy, sex, age_bin, name = "n_bin") |>
      mutate(pct = 100 * n_bin / sum(n_bin), .by = c(state, policy, sex)) |>
      pivot_wider(id_cols = c(state, policy, sex), names_from = age_bin, values_from = pct, values_fill = 0)

    totals <- df |>
      summarise(
        n = n(),
        mean_age = mean(age),
        grad_41_50 = 100 * mean(is_graduate[age_bin == "41-50"], na.rm = TRUE),
        grad_51_60 = 100 * mean(is_graduate[age_bin == "51-60"], na.rm = TRUE),
        .by = c(state, policy, sex)
      )

    left_join(totals, counts, by = c("state", "policy", "sex")) |>
      mutate(sample = group_label, .before = 1L)
  }

  bind_rows(
    summarise_group(candidates_df, "All candidates"),
    summarise_group(filter(candidates_df, is_winner), "Winners")
  )
}

compute_age_density <- function(candidates_df) {
  candidates_df |>
    filter(state %in% c("Rajasthan 2020", "Uttar Pradesh 2021", "Bihar 2021"), age <= 75) |>
    mutate(age_2yr = 21 + 2 * floor((age - 21) / 2)) |>
    count(state, policy, sex, age_2yr, name = "n") |>
    mutate(share_pct = 100 * n / sum(n), .by = c(state, policy, sex))
}

compute_rajasthan_children_profile <- function(root = repo_root()) {
  raw <- read_parquet(source_path("raj_candidates_raw", root)) |>
    filter(grepl("2020", election_duration)) |>
    transmute(
      age = suppressWarnings(as.numeric(candidate_age)),
      sex = case_when(
        candidate_woman_raw == "F" ~ "Female",
        candidate_woman_raw == "M" ~ "Male",
        TRUE ~ NA_character_
      ),
      caste = case_when(
        grepl("^General", candidate_caste_raw) ~ "GEN",
        grepl("^OBC", candidate_caste_raw) ~ "OBC",
        grepl("^SC", candidate_caste_raw) ~ "SC",
        grepl("^ST", candidate_caste_raw) ~ "ST",
        TRUE ~ NA_character_
      ),
      children_pre = coalesce(suppressWarnings(as.numeric(candidate_children_before_1995_11_27)), 0),
      children_post = coalesce(suppressWarnings(as.numeric(candidate_children_from_1995_11_28)), 0)
    ) |>
    filter(!is.na(age), age >= 21, age <= 99, !is.na(sex)) |>
    mutate(
      children_total = children_pre + children_post,
      gt2_total = children_total > 2,
      gt2_post = children_post > 2,
      age_bin = cut(age, breaks = AGE_BREAKS, labels = AGE_LABELS)
    )

  by_age_2yr <- raw |>
    filter(age <= 75) |>
    mutate(age_2yr = 21 + 2 * floor((age - 21) / 2)) |>
    summarise(
      n = n(),
      pct_gt2_total = 100 * mean(gt2_total),
      pct_gt2_post = 100 * mean(gt2_post),
      .by = c(sex, age_2yr)
    )

  by_caste <- raw |>
    filter(!is.na(caste)) |>
    count(sex, caste, age_bin, name = "n_bin") |>
    mutate(pct = 100 * n_bin / sum(n_bin), .by = c(sex, caste)) |>
    pivot_wider(id_cols = c(sex, caste), names_from = age_bin, values_from = pct, values_fill = 0) |>
    left_join(
      raw |> filter(!is.na(caste)) |> summarise(n = n(), mean_age = mean(age), .by = c(sex, caste)),
      by = c("sex", "caste")
    ) |>
    relocate(n, mean_age, .after = caste)

  list(by_age_2yr = by_age_2yr, by_caste = by_caste, overall_gt2_post_pct = 100 * mean(raw$gt2_post))
}

load_rajasthan_repeal_panel <- function(root = repo_root()) {
  w20 <- read_parquet(source_path("raj_winners_2020", root)) |>
    filter(grepl("2020", election_duration)) |>
    transmute(
      year = 2020L,
      post = 0L,
      samiti = paste(normalize_name(district), normalize_name(panchayat_samiti, strip_samiti = TRUE), sep = "::"),
      gp = normalize_name(gram_panchayat),
      reserved = str_squish(reserved_raw),
      candidates = suppressWarnings(as.numeric(contesting_candidates)),
      electors = suppressWarnings(as.numeric(electors)),
      unopposed = as.numeric(tolower(as.character(unopposed)) %in% c("yes", "true", "1", "unopposed"))
    )

  w26 <- read_parquet(source_path("raj_winners_2026", root)) |>
    transmute(
      year = 2026L,
      post = 1L,
      samiti = paste(normalize_name(district_raw), normalize_name(samiti_raw, strip_samiti = TRUE), sep = "::"),
      gp = normalize_name(gp_raw),
      reserved = str_squish(reserved_raw),
      candidates = as.numeric(candidate_count),
      electors = as.numeric(electors),
      unopposed = as.numeric(as.logical(unopposed))
    )

  bind_rows(w20, w26) |>
    filter(!is.na(candidates), !is.na(electors), electors > 0, !is.na(reserved)) |>
    mutate(
      log_electors = log(electors),
      log_electors_sq = log_electors^2,
      reserved = relevel(factor(reserved), ref = "General")
    )
}

extract_fixest_terms <- function(fit, model_name, state_name, outcome_name) {
  ct <- as.data.frame(coeftable(fit))
  tibble(
    state = state_name,
    model = model_name,
    outcome = outcome_name,
    term = rownames(ct),
    estimate = ct[, 1],
    std_error = ct[, 2],
    statistic = ct[, 3],
    p_value = ct[, 4],
    n_obs = as.integer(fit$nobs),
    r2 = unname(r2(fit, "r2"))
  ) |>
    filter(str_starts(term, "post"))
}

estimate_rajasthan_repeal <- function(raj_df) {
  m_poly <- feols(candidates ~ post * reserved + log_electors + log_electors_sq,
                  data = raj_df, vcov = ~samiti)
  m_fe <- feols(candidates ~ post * reserved + log_electors + log_electors_sq | samiti,
                data = raj_df, vcov = ~samiti)
  m_flex <- feols(candidates ~ post * reserved + log_electors * reserved | samiti,
                  data = raj_df, vcov = ~samiti)

  bind_rows(
    extract_fixest_terms(m_poly, "Poly log(electors)", "Rajasthan", "candidates"),
    extract_fixest_terms(m_fe, "Samiti FE + Poly log(electors)", "Rajasthan", "candidates"),
    extract_fixest_terms(m_flex, "Samiti FE + Reserved x log(electors)", "Rajasthan", "candidates")
  )
}

load_telangana_repeal_panel <- function(root = repo_root()) {
  lnk <- read_parquet(source_path("ts_linkage", root))
  t19 <- read_parquet(source_path("ts_results_2019", root))
  c19 <- read_parquet(source_path("ts_candidates_2019", root)) |>
    count(district, block, gram_panchayat, name = "candidates_2019")
  t25 <- read_parquet(source_path("ts_results_2025", root))

  r19 <- t19 |>
    left_join(c19, by = c("district", "block", "gram_panchayat")) |>
    transmute(
      district_2019 = district,
      block_2019 = block,
      gram_panchayat_2019 = gram_panchayat,
      caste_2019 = as.character(reserved_caste),
      woman_2019 = as.integer(reserved_woman),
      candidates_2019 = as.numeric(candidates_2019)
    )

  r25 <- t25 |>
    transmute(
      district_2025 = district,
      block_2025 = block,
      gram_panchayat_2025 = gram_panchayat,
      caste_2025 = as.character(reserved_caste),
      woman_2025 = as.integer(reserved_woman),
      candidates_2025 = suppressWarnings(as.numeric(candidates))
    )

  wide <- lnk |>
    mutate(gp_id = row_number()) |>
    inner_join(r19, by = c("district_2019", "block_2019", "gram_panchayat_2019")) |>
    inner_join(r25, by = c("district_2025", "block_2025", "gram_panchayat_2025")) |>
    filter(
      !is.na(candidates_2019), !is.na(candidates_2025),
      !is.na(caste_2019), !is.na(caste_2025),
      !is.na(woman_2019), !is.na(woman_2025)
    )

  label_seat <- function(caste, woman) {
    base_lbl <- recode(caste, "NONE" = "General", "BC" = "BC", "SC" = "SC", "ST" = "ST")
    if_else(woman == 1L, paste0(base_lbl, " (Woman)"), base_lbl)
  }

  bind_rows(
    transmute(
      wide,
      gp_id,
      mandal = paste(district_2019, block_2019, sep = "::"),
      year = 2019L,
      post = 0L,
      reserved = label_seat(caste_2019, woman_2019),
      candidates = candidates_2019,
      unopposed = as.numeric(candidates_2019 == 1)
    ),
    transmute(
      wide,
      gp_id,
      mandal = paste(district_2019, block_2019, sep = "::"),
      year = 2025L,
      post = 1L,
      reserved = label_seat(caste_2025, woman_2025),
      candidates = candidates_2025,
      unopposed = as.numeric(candidates_2025 == 1)
    )
  ) |>
    mutate(reserved = relevel(factor(reserved), ref = "General"))
}

estimate_telangana_repeal <- function(ts_long) {
  m_cand <- feols(candidates ~ post * reserved | gp_id, data = ts_long, vcov = ~mandal)
  m_unopp <- feols(unopposed ~ post * reserved | gp_id, data = ts_long, vcov = ~mandal)

  bind_rows(
    extract_fixest_terms(m_cand, "GP FE", "Telangana", "candidates"),
    extract_fixest_terms(m_unopp, "GP FE", "Telangana", "unopposed")
  )
}

compute_placebo_entry <- function(root = repo_root()) {
  summarise_state <- function(state_lbl, cand_key, master_key, years) {
    cnt <- read_parquet(source_path(cand_key, root), col_select = c(row_id, year, tier)) |>
      filter(tier == "gp_head", year %in% years) |>
      count(row_id, year, name = "candidates")
    m <- read_parquet(source_path(master_key, root),
                      col_select = c(row_id, year, tier, reserved_caste, reserved_woman)) |>
      filter(tier == "gp_head", year %in% years) |>
      inner_join(cnt, by = c("row_id", "year")) |>
      mutate(
        caste = recode(as.character(reserved_caste), "NONE" = "General", "BC" = "BC", "SC" = "SC", "ST" = "ST"),
        reserved = if_else(reserved_woman == 1L, paste0(caste, " (Woman)"), caste)
      )
    m |>
      summarise(n = n(), mean_candidates = mean(candidates), .by = c(year, reserved)) |>
      mutate(state = state_lbl, .before = 1L)
  }

  bind_rows(
    summarise_state("Bihar (rural, no ban)", "bihar_candidates", "bihar_master", c(2016L, 2021L)),
    summarise_state("Tamil Nadu (no ban)", "tn_candidates", "tn_master", c(2011L, 2019L, 2021L))
  )
}
