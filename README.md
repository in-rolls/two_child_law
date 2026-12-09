# Two-Child Candidacy Laws and Local Representation in India

How do state two-child candidacy disqualifications reshape who runs for and wins Gram Panchayat (GP) office in India, and what happens when states repeal them?

This repository produces a concise research note ([ms/main.pdf](ms/main.pdf)) combining administrative candidate and winner rosters across Rajasthan, Uttar Pradesh, Bihar, Telangana, and Tamil Nadu from the sibling [in-rolls/local_elections](https://github.com/in-rolls/local_elections) repositories.

## Main Findings

1. **The missing middle (ages 41--50):** Rajasthan's November 27, 1995 two-child cutoff enforces >99.4% compliance on post-1995 births while grandfathering older cohorts. Compared with Uttar Pradesh (2021) and rural Bihar (2021), the share of GP-head candidates aged 41--50 is cut in half for both women (12.8% vs. 24.5% and 27.9%) and men (16.6% vs. 27.5% and 32.0%), with nearly identical gaps among elected Sarpanches. Mean age hides this distortion because candidates shift into both the 21--30 and 61+ tails.
2. **Entry rebound after the 2025--2026 repeals:** Following Rajasthan's March 9, 2026 repeal (October--November 2026 GP polls) and Telangana's November 3, 2025 repeal ordinance (December 2025 GP polls), candidate entry increases and unopposed races fall disproportionately in higher-fertility reserved seats—led by SC women's seats in Rajasthan (+0.80 candidates/GP with Samiti FE) and ST seats in Telangana (-9.8 to -13.3 pp unopposed in a 11,101-GP fixed-effects panel).

## Structure

- `data_sources.json` — SHA-256 manifest pinning all 13 upstream Parquet inputs in sibling `../local_elections*` repositories.
- `scripts/lib/config.R` — path resolution, SHA-256 verification, and shared formatting/plotting utilities.
- `scripts/lib/analysis.R` — cross-state age/fertility composition and Rajasthan/Telangana repeal estimators.
- `scripts/01_estimate.R` — runs all estimations and saves compact analytical CSVs to `output/`.
- `scripts/02_figures.R` — renders `figs/missing_middle.pdf` and `figs/repeal_entry.pdf`.
- `scripts/03_tables.R` — writes `tabs/age_composition.tex` and `tabs/repeal_estimates.tex`.
- `scripts/99_run_all.R` — runs stages 01--03 sequentially.
- `tests/testthat/` — verifies source hashes, age-share identities, base-R / manual first-difference regression parity, LaTeX formatting, and manuscript-artifact sync.
- `ms/main.tex` — XeLaTeX research note compiled to `ms/main.pdf`.

## Reproduce

```sh
make check
```

`make check` verifies all upstream SHA-256 hashes, computes the estimates, renders the figures and tables, compiles `ms/main.pdf`, and runs the `testthat` suite.
