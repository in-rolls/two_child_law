# Fertility restrictions and women's caste composition

## Question

Does disqualification for having more than two children change political entry
by women outside SC/ST/OBC? The exposure is the fertility restriction, including
its removal. Women's reservation is a separate institution and potential
confounder. The Rajasthan quota estimates do not estimate this effect.

This is an exploratory extension requested on 14 October 2026. Before the
contrasts below were calculated, the Rajasthan results, SEPRI variable labels,
pooled category counts, election-year distributions, and data-quality problems
had been inspected. This is not a preregistration.

## Outcomes and units

Use SEPRI's current and previous village-head candidate rosters. The primary
outcome is whether at least one woman recorded as OC (other caste, category 4)
contests a GP election. OC is distinct from SC=1, ST=2, and OBC=3; it is not a
religion classification. Secondary outcomes are OC women's number, their share
of female contestants, any SC/ST/OBC woman, and all women's number/presence.
Each GP receives equal weight. A woman's individual probability of running
requires a denominator of potential female candidates that this roster lacks.

A share increase need not imply an increase in OC women's number. For repeal,
the hypothesized compositional effect has the opposite sign to introduction.
Neither symmetry nor instantaneous reversal of a long-standing rule is assumed.

## Data contracts

Read both SEPRI collections separately. They cover different states, not two
survey waves of the same villages. Join on the full six-field village key;
village serial alone repeats. Validate one village record, one election per term,
and one candidate per term/serial. Exclude affected GPs when candidate/election
identities are ambiguous. Retain missingness, and never treat an absent roster
as zero contestants. Require known sex and caste for every roster member in
the primary composition summaries. Require chronologically ordered election
years, known state, and direct-election/unopposed modes for both terms. Do not
turn missing or invalid reservation codes into unreserved seats.

The caste field is question 10 in Sepri1 and question 11 in Sepri2: the latter
adds candidate age earlier in the questionnaire. Pin the source files by hash.
Publish only aggregate outputs; leave raw and derived individual records local.

## Comparison and identification gates

First establish state-specific repeal enactment and behavioral timing from
statutes. Retrospective legal relief does not retrospectively change candidate
entry. Show state-by-state paired changes, election years, and sample sizes.
Compare repeal-state changes with continuously restricted Rajasthan only as a
descriptive benchmark; do not label that subtraction a causal estimate.
Also report the subsets with caste-open seats in both terms and with unchanged
women's reservation, without selecting the subset by its result.

Madhya Pradesh and Chhattisgarh changed women's reservation around repeal;
Chhattisgarh bundled these changes in the same amendment. Seat-level controls
alone cannot separate all consequences of simultaneous statewide reforms.
Few treated states, sparse comparable observations, concurrent reforms, and
source inconsistencies limit causal inference. The two observed terms provide
no pretrend check. Do not add candidate-level standard
errors or a synthetic lottery to manufacture precision. State contrasts are
reported without causal p-values until a credible design is established.

## What would answer the question

A usable policy contrast must combine verified exposure dates, comparable
candidate rosters on both sides, stable category definitions, seat-reservation
histories, and a defensible counterfactual trend. A prospective recent-repeal
extension or the older REDS election-history modules may improve this design.
An informative feasibility finding is preferable to relabeling a women's-quota
comparison or a selected-candidate fertility correlation as the law's effect.

## Post-result audit addition

Independent reconstruction found male candidates recorded in women-reserved
elections in Chhattisgarh and Madhya Pradesh. After inspecting the initial
results, add a sensitivity excluding entire GPs with this conflict in either
term; retain the original diagnostic rather than silently correcting sex or
reservation. Record that one earlier Madhya Pradesh election is in September
2006, making nomination-period exposure to repeal ambiguous. Require complete
demographics of observed records without claiming exhaustive roster coverage.
