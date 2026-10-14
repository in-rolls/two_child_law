# Research design

This is a retrospective analysis plan: the original exploratory coefficients
and summaries were already visible. It is not a preregistration.

## Question and estimand

Describe recorded family composition among Rajasthan's 2020 sarpanch candidate
records, and compare mean age and child counts between elections reserved for
women and elections without that reservation. The primary regression gives
each observed election equal weight and includes district–samiti–caste-stratum
intercepts. Four outcomes form the declared family: age, pre-cutoff children,
post-cutoff children, and their sum. Candidate-weighted and women-only estimates
answer different questions and are identified as such.

The comparison uses strata containing both reservation statuses in the
outcome-specific sample. Single-status and singleton strata contribute no
within-stratum comparison and are explicitly excluded. Missing primary
reservation is not recoded as non-reserved. Model output records sample sizes,
strata, clusters, cluster-size ranges, raw comparison means, and full-precision
estimates.

## Interpretation

These are conditional associations. The available files do not reconstruct the
actual 2020 assignment lottery, its eligible seats, or its rotation constraints.
The primary quota roster validates a measurement, not randomization. Census
balance and reservation-history comparisons can expose discrepancies; neither
proves exchangeability. No permutation test pretending to recover a lottery is
performed. Caste categories are controls, not randomized treatments.

Observed entrants do not reveal who wanted to stand but was excluded. The
women-only comparison conditions on entry, which reservation can change.
It is neither a fixed-population experiment nor a bound. Candidate-weighted
regressions give greater weight to elections with more entrants; equal-election
regressions instead describe the mean composition of observed elections.

The two child-count fields do not establish legal eligibility. Section 19(l)
concerned total children and included commencement/grace-period, multiple-birth,
and disability provisions. The data lack the histories needed to implement all
exceptions. Both `post_three_plus` and `mixed_large_family` are numerical
descriptions. Age above any threshold is not grandfather status. Comparing
older candidates' pre-cutoff births to younger candidates' post-cutoff births
cannot identify the law's effect because cohort, age, exposure, and selection
differ.

## Inference and sensitivity

OLS is estimated by the within-stratum transformation. For N elections, S
strata, and G clusters, the covariance uses the CR1 correction
`G/(G-1) * (N-1)/(N-S-1)` and t reference with G−1 degrees of freedom.
Main clusters are district–samiti units, accommodating dependence within local
administrations; they are not claimed to be verified randomization units.
Tests compare coefficients, standard errors, and intervals against an explicit
dummy-variable statsmodels regression.

District-clustered intervals and a null-imposed Rademacher wild cluster-t test
provide a coarser dependence check. The latter uses 9,999 draws, seed 20261013,
two-sided exceedances, and `(extreme+1)/(draws+1)` p-values. Strata are nested in
districts, so sign multiplication preserves their null residual means. The
bootstrap quantifies model-based uncertainty; it does not repair identification.
Holm-adjusted p-values accompany the four primary outcomes. Descriptive
collection totals receive no artificial sampling intervals.

The complete specification family is reported: equal-election and candidate
weights; women candidates; agreement of reservation sources; strata additionally
conditioning on observed 2015 reservation; exclusion of young/pre-cutoff flags;
removal of the upper child-count screen; and elections with at least two
complete records. Dropping each district checks influence. History and
women-only comparisons change support and are not interchangeable estimates of
one population effect.

## Verification ledger

| Check | Evidence and limitation |
|---|---|
| Period and denominator | Canonical 2020 phases; all-source and complete-record counts generated separately |
| Missingness | Missing reservation remains missing; zero women and missing women-only means remain distinct |
| Joins and row loss | Unique source IDs; constant event fields; many-to-one covariate join; row conservation tests |
| Measurement | Source disagreement, implausible records, and absent legal exception fields documented |
| Support and weighting | Outcome-specific mixed-status strata; GP and candidate weighting reported separately |
| Inference | Explicit CR1/t, district sensitivity, null-imposed wild bootstrap, Holm family, and synthetic estimator tests |
| Influence and functional form | Leave-one-district-out contrasts; child-count and low-candidate-count sensitivities |
| Design | Census balance on linked subset; rotation histories; lottery not reconstructed |
| Provenance | Hashed sources, generated tables/macros/README, deterministic seeded rebuild |
| Inapplicable designs | No treatment-effect IV, RD, panel outcome DiD, predictive model, or latent scale is estimated |

The paper's legal discussion concerns the historical 2020 setting. The official
[2026 bill](https://assembly.rajasthan.gov.in/BillInformationSystem/BillReport/72026.pdf)
reproduces the earlier rule and proposes its deletion; a bill alone is not
evidence of commencement of a repeal. No post-repeal effect is estimated here.
