import numpy as np
import pandas as pd
import pytest

from quota_fertility.selection import KEYS, prepare_collection, summarize_pairs


def inputs(collection="Sepri1", groups=1):
    villages, elections, candidates = [], [], []
    for group in range(groups):
        key = dict(zip(KEYS, [9999, f"V{group}", f"GP{group}", "T", "B", "D"]))
        villages.append({**key, "q1_1h": "HARIYANA"})
        for term, year in [(2, 2005), (1, 2010)]:
            elections.append(
                {
                    **key,
                    "s11_d1_p35_q01": term,
                    "s11_d1_p35_q03": year,
                    "s11_d1_p35_q04": 3,
                    "s11_d1_p35_q07": 2,
                    "s11_d1_p35_q08": 2,
                    "s11_d1_p35_q09": 2,
                    "s11_d1_p35_q10": 2,
                }
            )
            for serial, sex, caste in [(1, 2, 4), (2, 1, 3)]:
                caste_col = 10 if collection == "Sepri1" else 11
                mode_col = 12 if collection == "Sepri1" else 13
                candidates.append(
                    {
                        **key,
                        "s11_d2_p36_q01": term,
                        "s11_d2_p36_q02": serial,
                        "s11_d2_p36_q07": sex,
                        f"s11_d2_p36_q{caste_col:02}": caste,
                        f"s11_d2_p36_q{mode_col:02}": 2,
                    }
                )
    return tuple(pd.DataFrame(x) for x in [villages, elections, candidates])


@pytest.mark.parametrize("collection", ["Sepri1", "Sepri2"])
def test_candidate_schema_and_repeated_village_serial(collection):
    v, e, c = inputs(collection, groups=2)
    if collection == "Sepri2":
        c["s11_d2_p36_q10"] = 1  # Religion occupies the former caste position.
    panel, audit = prepare_collection(v, e, c, collection)
    assert audit["usable_pairs"] == 2
    assert panel.state.eq("HARYANA").all()
    assert panel.n_oc_women_before.eq(1).all()
    assert panel.oc_share_women_after.eq(1).all()


@pytest.mark.parametrize("problem", ["missing_roster", "missing_caste", "indirect"])
def test_unusable_roster_is_not_zero_entry(problem):
    v, e, c = inputs()
    later = c.s11_d2_p36_q01.eq(1)
    if problem == "missing_roster":
        c = c[~later]
    elif problem == "missing_caste":
        c.loc[later, "s11_d2_p36_q10"] = np.nan
    else:
        c.loc[later, "s11_d2_p36_q12"] = 1
    panel, audit = prepare_collection(v, e, c, "Sepri1")
    assert panel.empty
    assert audit["usable_pairs"] == 0


def test_no_women_is_zero_presence_but_undefined_share():
    v, e, c = inputs(groups=2)
    c.loc[c.gram_panchayat.eq("GP0") & c.s11_d2_p36_q01.eq(1), "s11_d2_p36_q07"] = 1
    panel, _ = prepare_collection(v, e, c, "Sepri1")
    result = summarize_pairs(panel)
    result = result[result.subset.eq("all_complete_direct_pairs")].set_index("outcome")
    presence = result.loc["any_oc_woman"]
    assert (presence.gps, presence.before, presence.after, presence.change) == (
        2,
        1,
        0.5,
        -0.5,
    )
    share = result.loc["oc_share_women"]
    assert (share.gps, share.before, share.after) == (1, 1, 1)


def test_reservation_conflicts_are_flagged_not_repaired():
    v, e, c = inputs(groups=2)
    e.loc[e.gram_panchayat.eq("GP0") & e.s11_d1_p35_q01.eq(1), "s11_d1_p35_q07"] = 1
    panel, audit = prepare_collection(v, e, c, "Sepri1")
    assert audit["paired_terms_reservation_sex_conflict"] == 1
    assert len(panel) == 2
    clean = summarize_pairs(panel).query("subset == 'no_reservation_sex_conflict'")
    assert clean.gps.eq(1).all()


def test_invalid_reservation_cannot_be_called_open_or_unchanged():
    v, e, c = inputs()
    e["s11_d1_p35_q08"] = 0
    e["s11_d1_p35_q07"] = 0
    panel, _ = prepare_collection(v, e, c, "Sepri1")
    assert panel.caste_open_before.isna().all()
    assert panel.women_reserved_before.isna().all()
    assert not summarize_pairs(panel).subset.str.startswith("caste_open").any()


@pytest.mark.parametrize("problem", ["candidate", "election", "reverse_dates"])
def test_ambiguous_or_unordered_history_excludes_entire_gp(problem):
    v, e, c = inputs(groups=2)
    if problem == "candidate":
        c = pd.concat([c, c.iloc[[0]]], ignore_index=True)
    elif problem == "election":
        e = pd.concat([e, e.iloc[[0]]], ignore_index=True)
    else:
        e.loc[e.gram_panchayat.eq("GP0") & e.s11_d1_p35_q01.eq(1), "s11_d1_p35_q03"] = (
            2000
        )
    panel, _ = prepare_collection(v, e, c, "Sepri1")
    assert len(panel) == 1
    assert panel.gram_panchayat_before.iloc[0] == "GP1"


def test_multiple_villages_in_one_gp_fail_before_pairing():
    v, e, c = inputs(groups=2)
    v["gram_panchayat"] = "GP0"
    with pytest.raises(ValueError, match="same GP"):
        prepare_collection(v, e, c, "Sepri1")
