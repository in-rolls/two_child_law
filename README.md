# Two-Child Candidacy Laws and Local Representation in India

How do candidate ages compare across states with different eligibility rules, and how did electoral competition change around repeal?

This [research note](ms/main.pdf) uses administrative candidate and winner rosters from the sibling [in-rolls/local_elections](https://github.com/in-rolls/local_elections) repositories.

## Main Findings

1. **The missing middle.** Among 506,865 GP-head candidate records in the three waves in Table 1, women aged 41–50 accounted for 12.8% of women in Rajasthan (2020), 24.5% in Uttar Pradesh (2021) and 27.9% in rural Bihar (2021). The corresponding shares for men were 16.6%, 27.5% and 32.0%. Of 67,603 Rajasthan candidates, 279 reported more than two children born after November 27, 1995. Reports alone cannot establish legal eligibility.
2. **Competition around repeal.** From 2020 to 2026, Rajasthan's Scheduled Caste women's seats gained 0.11 candidates per election in raw means and 0.71 after adjustment, or 0.79 relative to General open seats. In 11,101 linked Telangana GPs from 2019 to 2025, single-candidate races declined by an extra 9.8 and 13.3 percentage points on Scheduled Tribe open and women's seats relative to General open seats.

State populations may differ, seat categories rotate and boundaries can change. General open seats also experienced repeal. These comparisons cannot isolate the laws' effects.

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
