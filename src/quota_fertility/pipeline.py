"""Rebuild data, estimates, exhibits, and every repeated numerical claim."""

import hashlib
import json

import pandas as pd

from .analysis import compare_models, descriptive_tables
from .config import DERIVED, FIGS, TABS
from .data import load_data
from .exhibits import figures, latex_tables, write_macros, write_readme
from .sources import SOURCES, source_path


def main():
    for path in [DERIVED, FIGS, TABS]:
        path.mkdir(parents=True, exist_ok=True)
    candidates, events = load_data()
    print(
        f"Prepared {len(candidates):,} records and {len(events):,} elections",
        flush=True,
    )
    candidates.to_parquet(DERIVED / "candidates.parquet", index=False)
    events.to_parquet(DERIVED / "events.parquet", index=False)
    tables = descriptive_tables(candidates, events)
    tables.update(compare_models(candidates, events))
    raw = pd.read_csv(source_path("rajasthan"), low_memory=False)
    complete = candidates[candidates.complete]
    metrics = {
        "raw_records": len(raw),
        "general_records": int(raw.ElectionType.eq("General Election").sum()),
        "non_2020_general": int(
            (
                raw.ElectionType.eq("General Election")
                & raw.ElectionDuration.eq("JAN 2021")
            ).sum()
        ),
        "candidate_records": len(candidates),
        "complete_records": len(complete),
        "events": len(events),
        "known_reservation_events": int(events.woman_seat.notna().sum()),
        "missing_reservation_events": int(events.woman_seat.isna().sum()),
        "covariate_events": int(events.population.notna().sum()),
        "conflict_events": int(events.reservation_conflict.sum()),
        "ambiguous_key": int((~candidates.unique_key).sum()),
        "under_21": int(candidates.age.lt(21).sum()),
        "invalid_children": int((~candidates.valid_children).sum()),
        "young_pre_birth": int(candidates.young_pre_birth.sum()),
        "post_three_plus_pct": 100 * complete.post_three_plus.mean(),
        "mixed_large_family_pct": 100 * complete.mixed_large_family.mean(),
    }
    (TABS / "summary.json").write_text(json.dumps(metrics, indent=2) + "\n")
    manifest = {
        name: {
            **spec,
            "verified_sha256": hashlib.sha256(
                source_path(name).read_bytes()
            ).hexdigest(),
        }
        for name, spec in SOURCES.items()
    }
    (TABS / "source_verification.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )
    for name, table in tables.items():
        table.to_csv(TABS / f"{name}.csv", index=False)
    figures(tables)
    latex_tables(tables, metrics)
    write_macros(metrics, tables)
    write_readme(metrics, tables)
    print("Wrote analytical tables, figures, manuscript inputs, and README", flush=True)


if __name__ == "__main__":
    main()
