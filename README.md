# Fertility restrictions and political entry

[Fertility-rule pilot](docs/fertility-selection.md) · [Selection design](docs/fertility-selection-plan.md) · [Earlier Rajasthan paper](ms/main.pdf)

## Question and motivation

Does the two-child candidacy restriction change which women run, especially
entry by women outside SC/ST/OBC? The treatment of interest is the fertility
rule and its removal.

The main design compares women's caste composition within caste-open seats,
separately for GEN→GEN and GEN-W→GEN-W, around a fertility-rule change. It measures
group counts as well as shares: differential exclusion could raise General
women's share without increasing their number.

The [candidate-data audit](docs/candidate-data-audit.md) verifies large Rajasthan
and UP files with candidate sex and category. Comparable candidate histories
spanning a policy transition remain necessary. The [SEPRI pilot](docs/fertility-selection.md)
has too little support for this design; its unfiltered counts are exclusion
diagnostics, not findings about repeal. Run the pilot with `make fertility-selection`,
using local SEPRI inputs under `../reds/data` or `SEPRI_DATA_DIR`.

The earlier Rajasthan analysis below describes candidate family composition
and compares women's reservation statuses while the fertility rule was in force.
**It does not estimate the effect of introducing or removing that rule.**

## Earlier Rajasthan analysis: data and design

The analysis uses the January–March and September–October 2020 general-election
phases, with candidate identities and election events reconciled upstream in
`local_elections_rajasthan`. Reservation comes from the primary GP roster.
Comparisons give each election equal weight within district–samiti–caste
strata; uncertainty is clustered by district–samiti. Candidate-weighted,
women-only, reservation-history, and source-agreement comparisons are reported
separately. Census 2001 covariates provide balance diagnostics on the linked
subset. Neither those diagnostics nor fixed effects establish random assignment.

## Earlier Rajasthan descriptive findings

The analysis covers **67,689 candidate records in 11,300 GP election events** from the two 2020 phases. 67,597 records meet the common plausibility screen.

Only 0.40% of those records report more than two children after the cutoff. This is a recorded family-size pattern; it is not an estimate of the law’s effect or a count of legally ineligible candidates.

Within district–samiti–caste strata, women-reserved elections have a 1.78-year lower mean candidate age (difference -1.78; 95% CI -2.12 to -1.45) and 0.07 more recorded post-cutoff children per candidate (95% CI 0.05 to 0.09), giving each election equal weight. The estimates describe conditional composition differences. They do not establish changes in individual fertility or political entry.

![Quota and non-quota candidate composition](figs/quota_comparisons.png)

Dots compare women-reserved with non-women-reserved elections. Intervals are
95% cluster-robust t intervals. The women-only comparison concerns selected
entrants, rather than holding the population of potential candidates fixed.
See the paper for sample sizes, balance checks, and sensitivity results.

## Reproduce

```sh
make restore
make check
```

Use Python 3.13 or newer, `uv`, XeLaTeX, `latexmk`, and `actionlint`.
`make check` rebuilds the analysis and paper, runs Black/isort/flake8,
validates the workflows, and executes the tests. `make ci-docker` runs the
same checks in the standard Python image, installing the required TeX tools.
`uv.lock` pins Python dependencies.

Inputs are pinned by commit and SHA-256 in `data_sources.json`. The resolver
uses a verified sibling checkout if present; otherwise Pooch verifies or
downloads the pinned artifact under `$INDIA_DATA_HOME`, defaulting to `~/data`.
No API key is required. Public aggregate outputs contain no names, telephone
numbers, or email addresses. Candidate and GP working files remain ignored.

## Files and pipeline

| Path | Contents |
|---|---|
| `src/quota_fertility/selection.py` | Paired SEPRI candidate histories, composition outcomes, and reservation consistency checks |
| `docs/fertility-selection.md` | Fertility-rule pilot, legal timing, limitations, and next data requirements |
| `src/quota_fertility/data.py` | Source validation, candidate screens, election aggregation, and checked covariate joins |
| `src/quota_fertility/analysis.py` | Descriptions, within-stratum estimates, balance, bootstrap, and influence checks |
| `src/quota_fertility/exhibits.py` | Shared figure style, tables, manuscript macros, and README results |
| `src/quota_fertility/pipeline.py` | Complete analysis runner |
| `data/derived/` | Generated candidate and election files; ignored by Git |
| `tabs/` | Full-precision estimates, coverage, source hashes, and generated LaTeX fragments |
| `figs/` | Regenerable PDF and PNG figures |
| `ms/` | LaTeX source, bibliography, and compiled paper |
| `tests/` | Data contracts, estimator checks against statsmodels, and output consistency |

All numerical manuscript results come from `tabs/macros.tex` or generated
tables. This README is rebuilt from `docs/README.md.in`; its Adjacent section
is preserved automatically. Edit the template for prose changes.

The initial exploratory scripts predated the data audit. The current analysis
corrects election-period leakage, distinguishes age from legal eligibility,
and uses consistent election-level reservation. [Methods](docs/design.md)
describe the screens, weighting, and interpretation limits.

<!-- adjacent:start -->

## 🔗 Adjacent Repositories

- [in-rolls/local_elections_entry](https://github.com/in-rolls/local_elections_entry) — Number of candidates for Sarpanch by state
- [in-rolls/quota_representation](https://github.com/in-rolls/quota_representation) — The Effect of Gender Quotas in Local Bodies on Women's Representation in Rural India
- [in-rolls/quota_spending](https://github.com/in-rolls/quota_spending) — Effects of Randomly Assigned Reservations for Women Leaders in Indian Local Government on Allocation and Development Outcomes
- [in-rolls/quota_sanitation](https://github.com/in-rolls/quota_sanitation) — Replication and analysis of gender quotas, sanitation preferences and toilet provision in India
- [in-rolls/quota_marriage](https://github.com/in-rolls/quota_marriage) — Gender quotas and marriage outcomes in Rajasthan and Uttar Pradesh

_Powered by [Adjacent](https://github.com/gojiplus/adjacent)_

<!-- adjacent:end -->
