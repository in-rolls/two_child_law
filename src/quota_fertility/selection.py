"""Paired candidate-composition diagnostics around fertility-rule repeals."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from .config import ROOT, TABS

KEYS = [
    "village_sr_no",
    "village_name",
    "gram_panchayat",
    "tehsil_taluka",
    "cd_block",
    "district",
]
OUTCOMES = [
    "any_oc_woman",
    "n_oc_women",
    "oc_share_women",
    "any_sc_st_obc_woman",
    "any_woman",
    "n_women",
]
ALIASES = {
    "TAMILNDU": "TAMILNADU",
    "TAAMILNADU": "TAMILNADU",
    "CHHATISGARH": "CHHATTISGARH",
    "CHHTTISGARH": "CHHATTISGARH",
    "HARIYANA": "HARYANA",
    "UP": "UTTARPRADESH",
    "ORISSA": "ODISHA",
    "ODISHA15": "ODISHA",
    "GUJRAT": "GUJARAT",
    "MAHRASHTRA": "MAHARASHTRA",
}
STATES = {
    "RAJASTHAN",
    "JHARKHAND",
    "TAMILNADU",
    "HARYANA",
    "ANDHRAPRADESH",
    "BIHAR",
    "MADHYAPRADESH",
    "CHHATTISGARH",
    "MAHARASHTRA",
    "UTTARPRADESH",
    "ODISHA",
    "GUJARAT",
    "WESTBENGAL",
}


def state_names(values):
    names = values.str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    names = names.replace(ALIASES)
    return names.where(names.isin(STATES))


def prepare_collection(villages, elections, candidates, collection):
    """Exclude whole GPs with ambiguous identities; never fill absent rosters."""
    if collection not in {"Sepri1", "Sepri2"}:
        raise ValueError(f"Unknown collection: {collection}")
    if villages.duplicated(KEYS).any():
        raise ValueError("Duplicate composite village identities")
    v = villages[KEYS].copy()
    v["state"] = state_names(villages.q1_1h)
    gp_keys = ["state", "district", "cd_block", "gram_panchayat"]
    normalized = v[gp_keys].apply(lambda s: s.astype("string").str.upper().str.strip())
    if normalized.duplicated().any():
        raise ValueError("Multiple sampled villages may belong to the same GP")
    v["gp"] = collection + "_" + villages.index.astype(str)
    e = elections.merge(v, on=KEYS, how="left", validate="many_to_one")
    c = candidates.merge(v, on=KEYS, how="left", validate="many_to_one")
    if e.gp.isna().any() or c.gp.isna().any():
        raise ValueError("Source rows do not match the village dictionary")
    e = e.rename(
        columns={
            "s11_d1_p35_q01": "term",
            "s11_d1_p35_q03": "year",
            "s11_d1_p35_q04": "month",
            "s11_d1_p35_q07": "women_reserved",
        }
    )
    caste_column = 10 if collection == "Sepri1" else 11
    mode_column = 12 if collection == "Sepri1" else 13
    c = c.rename(
        columns={
            "s11_d2_p36_q01": "term",
            "s11_d2_p36_q02": "serial",
            "s11_d2_p36_q07": "sex",
            f"s11_d2_p36_q{caste_column:02}": "caste",
            f"s11_d2_p36_q{mode_column:02}": "mode",
        }
    )
    bad_e = e.duplicated(["gp", "term"], keep=False) | ~e.term.isin([1, 2])
    bad_c = (
        c.duplicated(["gp", "term", "serial"], keep=False)
        | ~c.term.isin([1, 2])
        | c.serial.isna()
    )
    bad_gp = set(e.loc[bad_e, "gp"]) | set(c.loc[bad_c, "gp"])
    audit = {
        "collection": collection,
        "villages": len(v),
        "election_rows": len(e),
        "candidate_rows": len(c),
        "ambiguous_election_rows": int(bad_e.sum()),
        "ambiguous_candidate_rows": int(bad_c.sum()),
        "excluded_ambiguous_gps": len(bad_gp),
        "unknown_state_gps": int(v.state.isna().sum()),
    }
    e, c = e[~e.gp.isin(bad_gp)].copy(), c[~c.gp.isin(bad_gp)].copy()
    caste_res = e[[f"s11_d1_p35_q{i:02}" for i in [8, 9, 10]]]
    e["caste_open"] = (
        caste_res.eq(2).all(axis=1).where(caste_res.isin([1, 2]).all(axis=1))
    )
    e["women_reserved"] = e.women_reserved.where(e.women_reserved.isin([1, 2]))
    c["known"] = c.sex.isin([1, 2]) & c.caste.isin([1, 2, 3, 4])
    c["direct"] = c["mode"].isin([2, 3])
    c["woman"] = c.sex.eq(2)
    c["oc_woman"] = c.woman & c.caste.eq(4)
    c["sc_st_obc_woman"] = c.woman & c.caste.isin([1, 2, 3])
    outcomes = c.groupby(["gp", "term"]).agg(
        n_candidates=("serial", "size"),
        complete_demographics=("known", "all"),
        direct=("direct", "all"),
        n_women=("woman", "sum"),
        n_oc_women=("oc_woman", "sum"),
        any_sc_st_obc_woman=("sc_st_obc_woman", "max"),
    )
    outcomes["any_oc_woman"] = outcomes.n_oc_women.gt(0)
    outcomes["any_woman"] = outcomes.n_women.gt(0)
    outcomes["oc_share_women"] = outcomes.n_oc_women / outcomes.n_women.replace(
        0, np.nan
    )
    events = e.merge(outcomes, on=["gp", "term"], how="left", validate="one_to_one")
    events["reservation_sex_conflict"] = events.women_reserved.eq(1) & (
        events.n_women < events.n_candidates
    )
    audit["events_without_roster"] = int(events.n_candidates.isna().sum())
    audit["events_incomplete_demographics"] = int(
        events.complete_demographics.eq(False).sum()
    )
    audit["events_indirect_or_unknown_mode"] = int(events.direct.eq(False).sum())
    keep = events.complete_demographics.eq(True) & events.direct.eq(True)
    keep &= events.state.notna() & events.year.between(1990, 2016)
    events = events[keep].copy()
    previous = events[events.term.eq(2)].set_index("gp")
    current = events[events.term.eq(1)].set_index("gp")
    pairs = previous.join(current, lsuffix="_before", rsuffix="_after", how="inner")
    audit["unordered_pairs"] = int(pairs.year_after.le(pairs.year_before).sum())
    pairs = pairs[pairs.year_after.gt(pairs.year_before)].copy()
    pairs["state"] = pairs.state_before
    assert pairs.state_before.eq(pairs.state_after).all()
    audit["usable_pairs"] = len(pairs)
    audit["paired_terms_reservation_sex_conflict"] = int(
        pairs.reservation_sex_conflict_before.sum()
        + pairs.reservation_sex_conflict_after.sum()
    )
    return pairs, audit


def summarize_pairs(pairs):
    frames = []
    caste_open = pairs.caste_open_before.eq(True) & pairs.caste_open_after.eq(True)
    stable_gender = pairs.women_reserved_before.eq(pairs.women_reserved_after)
    stable_gender &= pairs.women_reserved_before.notna()
    for subset, mask in [
        ("all_complete_direct_pairs", pd.Series(True, index=pairs.index)),
        ("caste_open_both_terms", caste_open),
        ("caste_open_and_gender_reservation_unchanged", caste_open & stable_gender),
        (
            "no_reservation_sex_conflict",
            ~pairs.reservation_sex_conflict_before
            & ~pairs.reservation_sex_conflict_after,
        ),
    ]:
        for state, group in pairs[mask].groupby("state"):
            for outcome in OUTCOMES:
                usable = group.dropna(subset=[outcome + "_before", outcome + "_after"])
                if usable.empty:
                    continue
                before = usable[outcome + "_before"].astype(float)
                after = usable[outcome + "_after"].astype(float)
                frames.append(
                    {
                        "subset": subset,
                        "state": state,
                        "outcome": outcome,
                        "gps": len(usable),
                        "before": before.mean(),
                        "after": after.mean(),
                        "change": (after - before).mean(),
                        "first_before_year": int(usable.year_before.min()),
                        "last_before_year": int(usable.year_before.max()),
                        "first_after_year": int(usable.year_after.min()),
                        "last_after_year": int(usable.year_after.max()),
                    }
                )
    return pd.DataFrame(frames)


def report_tables(summary, pairs):
    """Render aggregate counts from the same paired observations as the CSV."""
    states = ["HARYANA", "CHHATTISGARH", "MADHYAPRADESH", "RAJASTHAN"]
    labels = ["Haryana", "Chhattisgarh", "Madhya Pradesh", "Rajasthan"]
    rows = [
        "| State | Paired GPs | Any OC woman: earlier → later | "
        "Caste-open both | Also unchanged women's reservation |",
        "|---|---:|---:|---:|---:|",
    ]
    conflicts = [
        "| State | Paired election terms with reservation/sex conflicts | "
        "GPs after excluding conflicts | Any OC woman: earlier → later |",
        "|---|---:|---:|---:|",
    ]
    for state, label in zip(states, labels, strict=True):
        part = summary[summary.state.eq(state) & summary.outcome.eq("any_oc_woman")]
        part = part.set_index("subset")
        full = part.loc["all_complete_direct_pairs"]

        def support(subset):
            return int(part.loc[subset, "gps"]) if subset in part.index else 0

        def counts(row):
            return f"{round(row.before * row.gps)} → {round(row.after * row.gps)}"

        rows.append(
            f"| {label} | {int(full.gps)} | {counts(full)} | "
            f"{support('caste_open_both_terms')} | "
            f"{support('caste_open_and_gender_reservation_unchanged')} |"
        )
        state_pairs = pairs[pairs.state.eq(state)]
        n_conflicts = int(
            state_pairs.reservation_sex_conflict_before.sum()
            + state_pairs.reservation_sex_conflict_after.sum()
        )
        clean = part.loc["no_reservation_sex_conflict"]
        conflicts.append(
            f"| {label} | {n_conflicts} | {int(clean.gps)} | {counts(clean)} |"
        )
    return {"counts": "\n".join(rows), "conflicts": "\n".join(conflicts)}


def main():
    root = Path(os.environ.get("SEPRI_DATA_DIR", ROOT.parent / "reds/data"))
    manifest = json.loads((ROOT / "sepri_sources.json").read_text())
    pairs, audits = [], []
    for collection in ["Sepri1", "Sepri2"]:
        inputs = []
        for filename in [
            "VILLAGE_DETAIL.dta",
            "SECTION_11_D.dta",
            "SECTION_11_D_2.dta",
        ]:
            relative = f"{collection}/Village/{filename}"
            path = root / relative
            if hashlib.sha256(path.read_bytes()).hexdigest() != manifest[relative]:
                raise ValueError(f"Checksum mismatch: {relative}")
            inputs.append(pd.read_stata(path, convert_categoricals=False))
        panel, audit = prepare_collection(*inputs, collection)
        pairs.append(panel)
        audits.append(audit)
    panel = pd.concat(pairs)
    TABS.mkdir(exist_ok=True)
    summary = summarize_pairs(panel)
    summary.to_csv(TABS / "fertility_selection_by_state.csv", index=False)
    (TABS / "fertility_selection_audit.json").write_text(
        json.dumps(audits, indent=2) + "\n"
    )
    report = (ROOT / "docs/fertility-selection.md.in").read_text()
    for key, value in report_tables(summary, panel).items():
        report = report.replace("{{ " + key + " }}", value)
    (ROOT / "docs/fertility-selection.md").write_text(report)
    print(json.dumps(audits, indent=2))
    print("Saved paired composition diagnostics; no causal effect estimated.")


if __name__ == "__main__":
    main()
