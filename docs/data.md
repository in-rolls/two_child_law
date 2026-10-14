# Data and construction

`data_sources.json` is the source manifest. The three inputs are the deposited
Rajasthan candidate collection, the canonical 2020 candidate-event file in
`local_elections_rajasthan`, and the linked historical/Census panel in
`quota_representation`. Commits and file hashes identify the exact editions.
`tabs/source_verification.json` records verification on every build.

The deposited collection is Gaurav Sood and Suriyan Laohaprapanon (2023),
*Gram Panchayat Election Data For Rajasthan (2020/2021/2022)*,
[Harvard Dataverse](https://doi.org/10.7910/DVN/6YPB5C), version 1.0.
Its original source is the Rajasthan State Election Commission. The deposit
covers multiple phases; the analytical sample uses only `JAN-MAR 2020` and
`SEP-OCT 2020`. Upstream drops an exact duplicate and supplies stable source-row
identities and reviewed event keys. A source-row identity is not a persistent
person identifier.

## Dictionary and recodes

| Variable | Meaning and construction |
|---|---|
| `source_id` | Upstream file and original row identifier; unique |
| `event_key` | Election phase plus reviewed district–samiti–GP key |
| `match_key` | Contemporary reviewed GP geography; not a cross-year person ID |
| `woman_seat` | Women's reservation in the primary GP source; unavailable remains missing |
| `caste_seat` | Primary GEN/SC/ST/OBC seat category |
| `block` | District and samiti together; repeated samiti names cannot merge districts |
| `stratum` | District–samiti–caste category; a comparison stratum, not a verified lottery block |
| `age` | Source-reported age; age is not grandfather status |
| `pre`, `post` | Recorded child counts in the source's two cutoff fields |
| `total` | Sum of the two recorded child counts |
| `female` | F=1, M=0; O or unavailable is missing for this binary measure |
| `complete` | Unique candidate/event key, integer age 21–100, both integer counts 0–15 |
| `post_three_plus` | More than two post-cutoff children; not a legal-disqualification code |
| `mixed_large_family` | Total children exceeds two and at least one post-cutoff child; also not a legal-disqualification code |
| `young_pre_birth` | Age below 25 with a positive pre-cutoff child count; reported and excluded in a sensitivity analysis |
| `reservation_conflict` | Candidate-reported gender/caste seat category disagrees with the primary roster |

The age and child-count bounds are transparent plausibility screens, not a
correction to source records. Records outside the screens remain in the
prepared data, with flags. The main composition sample uses common complete
records for every outcome; a sensitivity analysis removes the upper child-count
screen. Event coverage and complete-record shares expose differential loss.

Candidate names, relatives' names, contact information, and assets are not
carried into the analytical files. Working data are generated and ignored.
Only aggregates enter version control.

## Election aggregation and historical linkage

Event-level reservation must be constant. Inconsistent primary values fail the
build. Candidate-reported disagreements are recorded and tested by exclusion.
Election means use complete candidate records. An election with no complete
female record has a missing female-only mean; it does not have a zero mean.
Female candidate counts do include true zeros. Candidate counts refer to source
records, including flagged records, so the two ambiguous keys remain visible
in completeness diagnostics.

The covariate join is many-to-one from current `match_key` to the historical
panel's **`match_key_2020`**, never its historical `match_key`. Duplicate right
keys fail; a left join preserves every event. The upstream panel supplies 2015
reservation and aggregated Census **2001** measures. Population is the Primary
Census Abstract total; SC/ST shares divide group counts by that total; literacy
divides literate persons by population aged seven or older. Zero or missing
denominators remain unavailable. Linkage covers a selected subset and is
reported by reservation in `tabs/coverage.csv`.

The Census inputs were accessed upstream through the SHRUG, with village-to-GP
aggregation documented in `quota_representation/scripts/03a_raj_shrug_match.R`.
The upstream geography combines historical election links and a later LGD
bridge; it is not an independently verified 2020 boundary crosswalk. See the
[SHRUG population metadata](https://docs.devdatalab.org/SHRUG-Metadata/Population%20Census/population-census-metadata/)
and retain the source attribution and applicable data terms. This repository
does not redistribute licensed village-level SHRUG source files.
