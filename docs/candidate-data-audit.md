# Candidate data for the GEN / GEN-W fertility-selection question

Rajasthan and Uttar Pradesh have the required candidate characteristics. The
research question is whether a fertility-rule change shifts women's caste
composition within caste-open seats. Analyze GEN→GEN and GEN-W→GEN-W separately;
do not substitute the seat's reservation for the candidate's own recorded category.
An increase in General women's share need not mean more General women run.

## Verified local files

This audit read the actual Parquet schemas and records, checked populated
category values, and verified candidate-to-seat joins against unique `row_id`
keys. Counts below describe source coverage, before analytical quality screens.

| Dataset under `../local_elections/data/master/` | Candidate records | Years | Relevant attributes and limitation |
|---|---:|---|---|
| `candidates_rajasthan.parquet` | 68,202 | 2020: 67,690; 2021: 327; 2022: 185 | Sex, candidate category, age, education, assets, and children before/after the November 1995 cutoff. All candidate-category fields populated. Later years are small additional election collections, not statewide repeats. |
| `candidates_uttar_pradesh.parquet` | 373,096 | 2021 | Sex, candidate category, age, education, assets. All candidate-category fields populated; no child counts. |
| `candidates_bihar.parquet` | 1,569,245 | 2016 and 2021 | Sex and age; 636,888 populated candidate categories, all from 2016. Category is absent in the pooled 2021 records. Multiple offices. |
| `candidates_uttarakhand.parquet` | 116,514 | 2008, 2010, 2014, 2015, 2019 | Candidate records span a relevant reform, but their sex and own caste columns are entirely empty. Seat reservation cannot supply those attributes. |

Rajasthan's original `CategoryOfCandidate` and `Gender` fields are separate
from `CategoryOfGramPanchayat`. UP's `candidate_reservation_status` and `sex`
are separate from `gp_reservation_status`. The pooled adapters retain these
distinctions. Use the actual sex field: Rajasthan's candidate category can have
a `(Woman)` suffix, but some female records lack it. `candidate_woman` in these
pooled files is a string (`"1"`/`"0"`), not a Boolean.

General/OC is the source-recorded category outside SC/ST/OBC, not a religion
indicator or a directly observed upper-caste Hindu identity. Check the source
meaning before treating a filing category as an exhaustive social classification.

## GEN and GEN-W coverage

These are inventory counts, not estimates of a fertility effect. GEN means
`caste_reservation=NONE` and `woman_reserved=False`; GEN-W has the same caste
status and `woman_reserved=True`. Seat events are distinct `row_id` values.

| State and year | Seat class | Seat events | Candidate records |
|---|---|---:|---:|
| Rajasthan 2020 | GEN | 2,514 | 16,352 |
| Rajasthan 2020 | GEN-W | 2,729 | 15,970 |
| Uttar Pradesh 2021 | GEN | 17,512 | 126,028 |
| Uttar Pradesh 2021 | GEN-W | 8,352 | 62,917 |

Some women-reserved events contain male-coded candidate records. Those require
source reconciliation or explicit exclusion; these inventory totals do not
certify the records as analysis-ready. Rajasthan's 2020 counts above contain
the two general-election phases only.

To reproduce these counts from the repository root:

```python
from pathlib import Path
import pandas as pd

root = Path('../local_elections/data/master')
for state, year in [('rajasthan', 2020), ('uttar_pradesh', 2021)]:
    data = pd.read_parquet(root / f'candidates_{state}.parquet')
    sample = data[data.year.eq(year) & data.caste_reservation.eq('NONE')]
    print(state, sample.groupby('woman_reserved').agg(
        seat_events=('row_id', 'nunique'), candidate_records=('row_id', 'size')
    ))
```

## Which policy contrast is available?

The local Rajasthan candidate rosters all precede the 2026 repeal. The official
Assembly register records passage on 9 March 2026 and Act number 6/2026; the
bill deletes the two-child disqualification and associated provisions. Retrieve
the final Gazette's commencement date and candidate rosters from elections
whose nomination periods follow it before defining post-repeal observations.
The Assembly register establishes enactment; passage date alone is not an
assumed treatment date. [Assembly register](https://assembly.rajasthan.gov.in/Containers/Legislation/GovernmentBills.aspx),
[bill text](https://assembly.rajasthan.gov.in/BillInformationSystem/BillReport/72026.pdf).

Rajasthan plus a comparable unchanged-policy jurisdiction is therefore a
concrete administrative-data path. UP 2021 can supply a baseline candidate
composition, but one candidate wave cannot supply a control trend. UP's older
2005/2010/2015 GP-head tables are winner lists, not all-contestant histories.
The presence of the same demographic field on winners does not recover entry.
Verify legal exposure separately before assigning any jurisdiction as a control.

Rajasthan 2020 versus UP 2021 alone would confound the fertility rule with
state, year, population composition and other electoral institutions. GEN-W
versus GEN alone estimates neither the fertility effect nor a policy change.
The child's birth cutoff is not a candidate-age cutoff; current candidate
records do not furnish a before/after-policy experiment by splitting age.

Other checked subsets do not immediately fill the gap: Haryana's 2000 historical
occurrences and 2016/2022 winner files supply seat categories; the checked West
Bengal candidate exports have names/votes without candidate caste and sex.
Kerala's winner files do not provide an all-candidate caste panel. Uttarakhand's
2019 reform also introduced education requirements, in addition to the missing
candidate demographics. [Uttarakhand SEC description](https://sec.uk.gov.in/about-department/introduction/).

The next acquisition priority is comparable Rajasthan post-repeal candidate
records and a control candidate history, with verified eligibility rules,
reservation histories and geographic continuity. Older REDS histories remain
another option; they are not the only possible route.

## Source versions inspected

- `local_elections`: `010ff38a8435924e85939fe59a38616ca458b3bb`
- `local_elections_rajasthan`: `19efd8439e8406596042eef954259dde6cc13cbe`
- `local_elections_up`: `12a08223a0bfabe949beb8f2ca73c5020d41b70e`

This audit inspected sources without modifying or rebuilding the data repositories.
