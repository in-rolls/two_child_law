# Does the two-child rule change which women run?

The available pilot does **not establish whether fertility restrictions increase
entry by women outside SC/ST/OBC**. The relevant comparison is entry composition
within caste-open seats, separately for GEN→GEN and GEN-W→GEN-W, around a fertility
reform. The small SEPRI sample does not support that comparison. The unfiltered
counts below are exclusion diagnostics, not substantive findings about repeal.

The treatment of interest is the two-child eligibility rule. The earlier
[Rajasthan paper](../ms/main.pdf) compares women's reservation statuses within a
period when the fertility restriction was in force; it does not answer this question.

## Main design and larger candidate sources

If fertility restrictions disproportionately exclude SC/ST/OBC women, General/OC
women's share could rise without an increase in their own number. Measure both
groups' numbers and presence alongside the share among women. Restrict to
caste-open seats, keep women's-reservation status fixed, and compare changes
around the fertility reform with comparable jurisdictions without that change.
The rule can affect caste-reserved seats too; those seats are not untreated controls.

Rajasthan and UP have large candidate files with sex and candidate category
separate from seat reservation. The [candidate-data audit](candidate-data-audit.md)
documents their fields, years, and GEN/GEN-W coverage. They are usable inputs;
the missing piece for this design is a verified policy transition with comparable
candidate rosters on both sides. REDS is one possible extension, not a prerequisite
for using the administrative data.

## Excluded comparisons: SEPRI audit only

The two SEPRI collections cover different states. Their village-head candidate
histories include sex and caste for current and previous elections. OC means
the recorded “other caste” category, outside SC/ST/OBC; it does not identify
religion. The outcome below is the **number of paired GP elections with at least
one OC woman candidate**, not her individual probability of running.

| State | Paired GPs | Any OC woman: earlier → later | Caste-open both | Also unchanged women's reservation |
|---|---:|---:|---:|---:|
| Haryana | 9 | 2 → 0 | 3 | 0 |
| Chhattisgarh | 6 | 1 → 0 | 3 | 2 |
| Madhya Pradesh | 12 | 0 → 0 | 2 | 1 |
| Rajasthan | 23 | 2 → 3 | 9 | 4 |

The Haryana and Chhattisgarh earlier elections are in 2005; later elections are
in 2009–10 and 2010 respectively. Madhya Pradesh's earlier elections are in
2005–06 and later elections in 2010. Rajasthan's elections are in 2005 and
2009–10. Rajasthan is a descriptive benchmark with the rule still in force,
not an established counterfactual. The CSV reports each state's exact year range.

In Haryana, both GPs losing OC women also switch from women-reserved to
non-women-reserved seats. Neither has a woman candidate in the later roster.
No GP remains in the caste-open, unchanged-women's-reservation comparison.
This is insufficient to separate repeal from reservation rotation.

Chhattisgarh's single GP losing an OC woman has a later election recorded as
women-reserved but an entirely male roster. Several Madhya Pradesh records have
similar inconsistencies. These records are flagged without guessing which field
is wrong. A sensitivity analysis excludes the entire GP if either term records
any male candidate in a women-reserved seat:

| State | Paired election terms with reservation/sex conflicts | GPs after excluding conflicts | Any OC woman: earlier → later |
|---|---:|---:|---:|
| Haryana | 0 | 9 | 2 → 0 |
| Chhattisgarh | 1 | 5 | 0 → 0 |
| Madhya Pradesh | 5 | 7 | 0 → 0 |
| Rajasthan | 0 | 23 | 2 → 3 |

That sensitivity was added after inspecting the initial results. It removes
Chhattisgarh's apparent decline. Passing this check cannot establish that the
remaining records are correct or that all candidates were captured.

## Policy timing and competing changes

| State | Repeal evidence | Consequence for this comparison |
|---|---|---|
| Haryana | Act 28 of 2006, section 3, deletes section 175(q), with retrospective effect from 1 January 2005. | Retrospective legal relief cannot change past entry decisions. The earlier ordinance and nomination rules need verification before classifying the 2005 elections. |
| Madhya Pradesh | Act 27 of 2006 repeals section 36(1)(m) from 1 September 2006. | One earlier election is dated September 2006; its nomination-period exposure is ambiguous. A separate 2007 amendment raises women's reservation to half. |
| Chhattisgarh | Act 13 of 2008 removes section 36(1)(m), effective 23 May 2008. | The same amendment raises women's reservation to half and changes reservation rotation. |

Sources: [Haryana amendment, printed page 134](https://prsindia.org/files/bills_acts/acts_states/haryana/1994/1994HR11.pdf),
[Madhya Pradesh High Court's July 2008 law reports](https://mphc.gov.in/ilr/assets/pdf_docs/2008/ILR_July_2008.pdf),
[Madhya Pradesh consolidated Act](https://www.indiacode.nic.in/bitstream/123456789/3586/1/Act_1993.pdf),
[Chhattisgarh amendment](https://prsindia.org/files/bills_acts/acts_states/chhattisgarh/2008/2008CG13.pdf),
[Chhattisgarh Gazette compilation](https://www.indiacode.nic.in/bitstream/123456789/12801/1/the_chhattisgarh_panchayat_raj_avam_gram_swaraj_adhiniyam_1993_no_1_of_1994_date_24011994.pdf).

These are historical comparisons, not treatment assignments inferred solely
from election year. We do not fit a causal regression or report causal p-values.
Concurrent reforms, reservation rotation, timing ambiguity, source inconsistencies,
and sparse comparable observations prevent a defensible effect estimate here.
The two-term histories also provide no pretrend check.

## What older evidence can and cannot answer

Priyadarshi Amar's dissertation studies fertility restrictions using REDS 2006.
Its Table 3.6.3 estimates a 7.94 percentage-point increase in the presence of an
upper-caste Hindu candidate household, with a state-clustered 95% interval from
−9.65 to +25.5 points. That is imprecise, concerns households across genders,
and uses a religion-specific group. It does not answer the OC-women question.
[Dissertation, chapter 3, printed page 70](https://asset.library.wisc.edu/1711.dl/KID2VJNX3PJIJ8U/R/file-d4d5d.pdf?dl=).

The REDS 2006 village dictionary identifies `vdeck35` election histories and
`vdeck36` candidate records, including sex, religion, and caste. Those files,
their village/state identifiers, and documentation are the next concrete data
requirements. They are absent from the local SEPRI collection. Access to the
restricted REDS data must follow the data holder's institutional agreement;
the public directory provides documentation, not those candidate files.
[Variable dictionary](https://adfdell.pstc.brown.edu/arisreds_data/public06/Variable_list.pdf),
[access terms](https://adfdell.pstc.brown.edu/arisreds_data/readme.txt).

With those files, the next step is to establish policy exposure and compare
women's caste composition across eligible policy transitions, checking concurrent
reforms and reservation histories. More observations alone would not fix the
identification problems. An individual woman's probability of entry additionally
requires a population denominator of potential candidates.

## Reproduce and inspect

```sh
make restore
make fertility-selection
```

The default input root is `../reds/data`; set `SEPRI_DATA_DIR` to another local
copy. `sepri_sources.json` pins the six Stata inputs by SHA-256. The candidate
schema is verified against the SEPRI questionnaire, pages 35–36, and the Stata
labels: Sepri2 inserts age, moving caste from question 10 to 11. No individual
records or village identifiers are published by this extension.

The builder joins on all six village identifiers, checks GP uniqueness, excludes
ambiguous identities, requires known sex and caste for every observed candidate,
retains direct/unopposed elections, and pairs chronologically ordered terms.
Missing rosters are never zero-filled. A share among women is undefined when
there are no female candidates; paired share comparisons require women in both
terms. These screens do not verify exhaustive candidate coverage or make the
sample representative of a state.

- [Full state/outcome/subset results](../tabs/fertility_selection_by_state.csv)
- [Collection audit and exclusion counts](../tabs/fertility_selection_audit.json)
- [Analysis plan and its timing](fertility-selection-plan.md)
- [Implementation](../src/quota_fertility/selection.py)

This report is generated from `docs/fertility-selection.md.in` and the paired
data. Edit the template for prose changes. `make check` tests the builder on
synthetic candidate histories; the actual SEPRI run requires the local inputs
and is separate from the public Rajasthan pipeline.
