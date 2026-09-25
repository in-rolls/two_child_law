# Identification

## The constraint
The two-child disqualification does not vary within Rajasthan over the data
window. Its average effect on candidacy is therefore not identified from
this data. Any claim of the form "the norm reduced X" from Rajasthan alone
is not credible and is not made here.

## What is identified
Horizontal women's reservation of a gram panchayat is rotated by lottery in
Rajasthan and is treated as as-good-as-random by Chattopadhyay-Duflo (2004),
Bhavnani (2009), and the quota_representation validation. The vertical caste
reservation (SC/ST/OBC) is assigned by population share and is not random;
it is conditioned out with caste-stratum fixed effects. Within stratum, the
effect of women's reservation on the candidate pool is identified.

Estimand: the causal effect of women's reservation on the fertility-and-age
composition of the sarpanch candidate pool. The norm gives that composition
its meaning, because "pre-1995 (grandfathered)" versus "post-1995 (capped)"
fertility is an eligibility axis only under the norm. So this is a
mechanism estimate for Amar's E1 win-probability channel under an exogenous
shock, not an estimate of the norm's average effect.

Result (district-clustered, caste-stratum FE; robust to block FE):
- age: -1.8 years.
- old_grandfathered (>=50): -1.9 points.
- post-1995 children: +0.085.
- within women only: age -0.97, post +0.12, pre -0.13.
Reservation pulls in younger, fertility-constrained entrants and away from
grandfathered elders. Holds within women, so it is not only the mechanical
shift to women candidates.

## What is descriptive, not causal
D1 (truncation at the cap), D2 (age-grandfathering), D3 (unconstrained vs
constrained fertility within the same data) are facts about the candidate
universe under the norm. Novel, because Amar never observes candidate
fertility, but not effects. Labeled as description throughout.

## Threats and the validation still owed
- Balance: the randomness claim should be checked, not asserted. Join GP
  covariates from SHRUG (2011 population, literacy, SC/ST share) and test
  whether woman_seat predicts them within caste stratum and rotation block.
  This repo does not yet do that; it is the first task before a paper.
- Rotation unit: reservation rotates within block. block_fe is the tighter
  spec; confirm the actual rotation level against the Rajasthan rules and
  match FE and clustering to it.
- Spillovers: rotation means a GP reserved this cycle was not last cycle;
  with one cross-section this is latent. A panel (prior cycles) would let
  you condition on reservation history.
- Selection among women: the women-only spec compares reserved-seat women
  to open-seat women; open-seat women are a selected group. Read it as a
  bound, not a clean within-women experiment.

## The norm's average effect (out of scope here, the next paper)
Identifying the norm itself needs within-state variation in the norm. The
live options are the repeals: Andhra Pradesh (Aug 2024) and Telangana
(Jan 2026), where a pre-repeal cycle (with norm) and a post-repeal cycle
(without) bracket the change on the same panchayats, supporting a
GP-level difference-in-differences. That is prospective data collection,
not in this repo.
