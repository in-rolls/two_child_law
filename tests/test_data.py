import numpy as np
import pandas as pd
import pytest

from quota_fertility.data import aggregate_events, attach_covariates, prepare_candidates


def records():
    return pd.DataFrame(
        {
            "source_id": ["a", "b", "c", "d"],
            "event_key": ["e1", "e1", "e2", "e3"],
            "match_key": ["g1", "g1", "g2", "g3"],
            "election_duration": ["JAN-MAR 2020"] * 4,
            "election_type": ["General Election"] * 4,
            "district_std": ["D1", "D1", "D2", "D2"],
            "samiti_std": ["Same"] * 4,
            "primary_reserved_woman": [0, 0, 1, np.nan],
            "primary_reserved_caste": ["GEN", "GEN", "GEN", None],
            "candidate_woman_raw": ["M", "M", "F", "O"],
            "candidate_key_unique": [True] * 4,
            "gp_event_unique": [True] * 4,
            "candidate_age": [30, 50, 35, 20],
            "candidate_children_before_1995_11_27": [0, 3, 0, 1],
            "candidate_children_from_1995_11_28": [2, 0, 1, np.nan],
            "reserved_raw": [
                "General",
                "General",
                "General (Woman)",
                "General",
            ],
        }
    )


def test_missing_gender_and_reservation_remain_missing():
    d = prepare_candidates(records())
    assert pd.isna(d.loc[3, "female"])
    assert pd.isna(d.loc[3, "woman_seat"])
    assert pd.isna(d.loc[3, "post_three_plus"])
    assert not d.loc[3, "complete"]
    assert d.loc[0, "block"] != d.loc[2, "block"]


def test_zero_women_and_missing_women_means_are_distinct():
    e = aggregate_events(prepare_candidates(records())).set_index("event_key")
    assert e.loc["e1", "n_female"] == 0
    assert pd.isna(e.loc["e1", "women_age"])
    assert e.loc["e1", "age"] == 40
    assert e.loc["e3", "n_complete"] == 0
    assert pd.isna(e.loc["e3", "age"])
    assert pd.isna(e.loc["e3", "any_woman"])


def test_wrong_period_duplicate_identity_and_event_conflict_fail():
    raw = records()
    raw.loc[0, "election_duration"] = "JAN 2021"
    with pytest.raises(ValueError, match="2020"):
        prepare_candidates(raw)
    raw = records()
    raw.loc[0, "source_id"] = "b"
    with pytest.raises(ValueError, match="unique"):
        prepare_candidates(raw)
    d = prepare_candidates(records())
    d.loc[0, "woman_seat"] = 1
    with pytest.raises(ValueError, match="Conflicting"):
        aggregate_events(d)


def test_covariate_join_uses_current_key_and_preserves_unlinked_events():
    e = aggregate_events(prepare_candidates(records()))
    panel = pd.DataFrame(
        {
            "match_key_2020": ["g2"],
            "match_key": ["g1"],
            "female_reserved_2015": [0],
            "pc01_pca_tot_p": [100],
            "pc01_pca_p_06": [20],
            "pc01_pca_p_sc": [10],
            "pc01_pca_p_st": [5],
            "pc01_pca_p_lit": [40],
        }
    )
    linked = attach_covariates(e, panel).set_index("event_key")
    assert len(linked) == len(e)
    assert linked.loc["e2", "literacy"] == 50
    assert linked.loc["e2", "sc_share"] == 10
    assert pd.isna(linked.loc["e1", "population"])
    with pytest.raises(ValueError, match="unique"):
        attach_covariates(e, pd.concat([panel, panel]))


def test_integer_screens_and_ambiguous_keys_are_explicit():
    raw = records()
    raw["candidate_age"] = raw.candidate_age.astype(float)
    raw.loc[0, "candidate_age"] = 30.5
    raw.loc[1, "candidate_children_from_1995_11_28"] = -1
    raw.loc[2, "candidate_key_unique"] = False
    d = prepare_candidates(raw)
    assert not d.complete.any()
    assert len(d) == len(raw)


def test_untrimmed_counts_preserve_integer_and_nonnegative_restrictions():
    raw = records()
    raw["candidate_children_before_1995_11_27"] = [16.0, 0.5, -1.0, 0.0]
    d = prepare_candidates(raw)
    screened = aggregate_events(d).set_index("event_key")
    untrimmed = aggregate_events(d, complete_only=False).set_index("event_key")
    assert screened.n_complete.sum() == 0
    assert untrimmed.n_complete.sum() == 1
    assert untrimmed.loc["e1", "pre"] == 16
