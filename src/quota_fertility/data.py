"""Typed candidate records and one-row-per-election analytical summaries."""

import numpy as np
import pandas as pd

from .sources import source_path

PHASES = {"JAN-MAR 2020", "SEP-OCT 2020"}


def valid_integer(values, low, high):
    values = pd.to_numeric(values, errors="coerce")
    return values.between(low, high) & values.mod(1).eq(0)


def prepare_candidates(raw):
    if not raw.source_id.is_unique:
        raise ValueError("Candidate source IDs must be unique")
    if not raw.election_duration.isin(PHASES).all():
        raise ValueError("Only the two 2020 general-election phases are admissible")
    if not raw.election_type.eq("General Election").all():
        raise ValueError("By-elections cannot enter the 2020 general-election sample")
    d = raw[["source_id", "event_key", "match_key", "election_duration"]].copy()
    d["district"] = raw.district_std
    d["block"] = raw.district_std + "|" + raw.samiti_std
    d["woman_seat"] = raw.primary_reserved_woman.astype("float64")
    d["caste_seat"] = raw.primary_reserved_caste
    d["female"] = raw.candidate_woman_raw.map({"F": 1.0, "M": 0.0})
    d["gender_other"] = raw.candidate_woman_raw.eq("O")
    d["unique_key"] = raw.candidate_key_unique & raw.gp_event_unique
    for name, column in [
        ("age", "candidate_age"),
        ("pre", "candidate_children_before_1995_11_27"),
        ("post", "candidate_children_from_1995_11_28"),
    ]:
        d[name] = pd.to_numeric(raw[column], errors="coerce")
    d["valid_age"] = valid_integer(d.age, 21, 100)
    d["valid_children"] = valid_integer(d.pre, 0, 15) & valid_integer(d.post, 0, 15)
    d["complete"] = d.valid_age & d.valid_children & d.unique_key
    d["total"] = d.pre + d.post
    d["post_three_plus"] = d.post.gt(2).where(d.post.notna()).astype(float)
    d["mixed_large_family"] = (
        ((d.total > 2) & (d.post > 0)).where(d.total.notna()).astype(float)
    )
    d["young_pre_birth"] = d.age.lt(25) & d.pre.gt(0)
    seat = raw.reserved_raw.astype("string")
    d["reported_woman_seat"] = seat.str.contains(r"\(Woman\)").astype(float)
    d["reported_caste"] = seat.str.replace(r"\s*\(Woman\)", "", regex=True).replace(
        {"General": "GEN"}
    )
    d["reservation_conflict"] = d.woman_seat.notna() & (
        d.reported_woman_seat.ne(d.woman_seat) | d.reported_caste.ne(d.caste_seat)
    )
    d["stratum"] = d.block + "|" + d.caste_seat
    return d


def aggregate_events(candidates, complete_only=True):
    d = candidates
    keys = ["match_key", "district", "block", "woman_seat", "caste_seat", "stratum"]
    for key in keys:
        if d.groupby("event_key")[key].nunique(dropna=False).gt(1).any():
            raise ValueError(f"Conflicting event-level {key}")
    events = d.groupby("event_key", sort=True)[keys].first()
    events["n_candidates"] = d.groupby("event_key").size()
    events["n_female"] = d.groupby("event_key").female.sum(min_count=1)
    events["female_share"] = d.groupby("event_key").female.mean()
    events["any_woman"] = (
        events.n_female.gt(0).where(events.n_female.notna()).astype(float)
    )
    events["reservation_conflict"] = d.groupby("event_key").reservation_conflict.any()
    events["reported_woman_seat"] = d.groupby("event_key").reported_woman_seat.first()
    events["reported_category_unique"] = (
        d.groupby("event_key")[["reported_woman_seat", "reported_caste"]]
        .nunique(dropna=False)
        .eq(1)
        .all(axis=1)
    )
    sample = (
        d[d.complete]
        if complete_only
        else d[
            d.unique_key
            & d.valid_age
            & valid_integer(d.pre, 0, np.inf)
            & valid_integer(d.post, 0, np.inf)
        ]
    )
    outcomes = ["age", "pre", "post", "total", "post_three_plus", "mixed_large_family"]
    means = sample.groupby("event_key")[outcomes].mean()
    events = events.join(means, validate="one_to_one")
    events["n_complete"] = (
        sample.groupby("event_key").size().reindex(events.index, fill_value=0)
    )
    events["complete_share"] = events.n_complete / events.n_candidates
    women = sample[sample.female.eq(1)].groupby("event_key")[outcomes].mean()
    events = events.join(women.add_prefix("women_"), validate="one_to_one")
    return events.reset_index()


def attach_covariates(events, panel):
    key = "match_key_2020"
    if not panel[key].is_unique:
        raise ValueError("The contemporary GP covariate key must be unique")
    columns = [
        key,
        "female_reserved_2015",
        "pc01_pca_tot_p",
        "pc01_pca_p_06",
        "pc01_pca_p_sc",
        "pc01_pca_p_st",
        "pc01_pca_p_lit",
    ]
    out = events.merge(
        panel[columns],
        how="left",
        left_on="match_key",
        right_on=key,
        validate="many_to_one",
        indicator="history_link",
    )
    assert len(out) == len(events)
    pop = out.pc01_pca_tot_p.where(out.pc01_pca_tot_p.gt(0))
    adult = (pop - out.pc01_pca_p_06).where(lambda x: x.gt(0))
    out["population"] = pop
    out["log_population"] = np.log(pop)
    out["sc_share"] = 100 * out.pc01_pca_p_sc / pop
    out["st_share"] = 100 * out.pc01_pca_p_st / pop
    out["literacy"] = (100 * out.pc01_pca_p_lit / adult).where(
        lambda x: x.between(0, 100)
    )
    out["covariate_observed"] = out.population.notna().astype(float)
    return out


def load_data():
    candidates = prepare_candidates(pd.read_parquet(source_path("events")))
    events = attach_covariates(
        aggregate_events(candidates), pd.read_parquet(source_path("covariates"))
    )
    return candidates, events
