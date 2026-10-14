# quota_fertility

Candidate selection under India's two-child electoral disqualification,
using the in-rolls Rajasthan contesting-sarpanch universe (2020 general
cycle), which records each candidate's children on each side of the
27/28 Nov 1995 grace cutoff. Extends Amar (2025) on the one margin his
household survey cannot reach: observed candidate fertility.

## Scope discipline
This repo ships two things and refuses a third.

1. Description of the norm's footprint in the candidate universe (src/descriptive.py).
   Novel because candidate fertility is observed; explicitly not causal.
2. One identified estimate (src/identified.py): the effect of random
   women's reservation, within caste stratum, on the pool's fertility-age
   composition. See notes/identification.md.

Not shipped: any cross-state comparison, and any claim about the norm's
average effect from Rajasthan alone. The norm does not vary within
Rajasthan, so that effect is not identified here. The repeal-based design
(Andhra Pradesh 2024, Telangana 2026) is noted as the next, prospective
paper, not included.

## Reproduce
```bash
pip install -r requirements.txt
python src/build.py       --out output/analysis.csv.gz
python src/descriptive.py --outdir output
python src/identified.py  --outdir output
```
Deterministic. Tables land in output/ as CSV; the identified figure is
output/fig_identified_reservation.png.

## Headline numbers (N=67,703 candidates, 33 districts)
Descriptive: 0.40% of candidates exceed the cap; the pool falls 99% from
two to three post-cutoff children. Mean total fertility rises 1.07 (<=30)
to 3.74 (60+) as older candidates lean on grandfathered pre-1995 births.
Within the same data, unconstrained pre-1995 fertility is 58% at three-plus
children; constrained post-1995 fertility is 0.3%.

Identified: random women's reservation makes the pool 1.8 years younger
(p<1e-16), cuts the grandfathered (>=50) share 1.9 points, and raises
post-1995 (capped) children 0.085 (p<1e-9), robust to block fixed effects.
Within women only, age -0.97 (p=0.005) and post +0.12 (p<1e-9). Reservation
draws fertility-constrained young entrants where open seats lean on
grandfathered elders, Amar's E1 channel under an exogenous win-probability
shock.

## Layout
```
src/build.py         load, clean, derive the analysis frame
src/descriptive.py   D1 truncation, D2 age-grandfathering, D3 benchmark
src/identified.py    women's reservation within caste stratum (causal)
notes/identification.md   what is and is not identified; validation owed
output/              tables and the figure
```

## Next (in notes/identification.md)
Join SHRUG GP covariates and run the balance test of woman_seat within
stratum and rotation block before drawing the paper's causal claim. Add the
name classifier on candidate_name to split the identified estimate by
religion (the within-state version of Amar's Muslim result).

## Pinned election inputs

`data_sources.json` records immutable upstream commits, relative paths and
SHA-256 checksums. Pooch downloads the declared inputs once and verifies
their checksums on reuse. All consumers share
`$INDIA_DATA_HOME/<provider>/<commit>/<relative-path>`; `INDIA_DATA_HOME`
defaults to `~/data`. An existing verified cache supports offline rebuilds.

Rajasthan v1.1: `b543c4759519dd44682fbd278d81bdccaa152e99`,
`data/ContestingSarpanch.csv.gz`. Optional `--data` accepts a local copy
with the same pinned checksum.

Run the focused input checks with `python -m unittest discover -s tests`.

<!-- adjacent:start -->

## 🔗 Adjacent Repositories

- [in-rolls/local_elections_entry](https://github.com/in-rolls/local_elections_entry) — Number of candidates for Sarpanch by state
- [in-rolls/quota_representation](https://github.com/in-rolls/quota_representation) — The Effect of Gender Quotas in Local Bodies on Women's Representation in Rural India
- [in-rolls/quota_spending](https://github.com/in-rolls/quota_spending) — Effects of Randomly Assigned Reservations for Women Leaders in Indian Local Government on Allocation and Development Outcomes
- [in-rolls/quota_sanitation](https://github.com/in-rolls/quota_sanitation) — Replication and analysis of gender quotas, sanitation preferences and toilet provision in India
- [in-rolls/quota_marriage](https://github.com/in-rolls/quota_marriage) — Gender quotas and marriage outcomes in Rajasthan and Uttar Pradesh

_Powered by [Adjacent](https://github.com/gojiplus/adjacent)_

<!-- adjacent:end -->
