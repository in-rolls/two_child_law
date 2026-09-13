"""
build.py  --  load and clean the Rajasthan contesting-sarpanch universe
into the analysis frame used by descriptive.py and identified.py.

Source: github.com/in-rolls/local_elections_rajasthan/data/ContestingSarpanch.csv.gz
        (also Harvard Dataverse doi:10.7910/DVN/6YPB5C)

The frame is the 2020 general-election contesting pool. Each row is a
candidate with children recorded on each side of the 27/28 Nov 1995 grace
cutoff of Rajasthan's two-child disqualification.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from sources import source_path

CAP = 2  # more than CAP post-cutoff children disqualifies


def build(path: str | Path | None = None) -> pd.DataFrame:
    df = pd.read_csv(source_path("rajasthan", path), low_memory=False)
    df = df[df["ElectionType"] == "General Election"].copy()

    df["post"] = pd.to_numeric(df["ChildrenOnOrAfter28111995"], errors="coerce")
    df["pre"] = pd.to_numeric(df["ChildrenBefore27111995"], errors="coerce")
    df["age"] = pd.to_numeric(df["Age"], errors="coerce")
    df = df[
        df.post.between(0, 15) & df.pre.between(0, 15) & df.age.between(18, 100)
    ].copy()

    df["total"] = df.post + df.pre
    df["female"] = (df["Gender"].astype(str).str.strip() == "F").astype(int)
    df["at_cap"] = (df.post == CAP).astype(int)
    df["over_cap"] = (df.post > CAP).astype(int)
    df["old_grandfathered"] = (df.age >= 50).astype(int)

    seat = df["CategoryOfGramPanchayat"].astype(str)
    # horizontal women's reservation: the rotated, as-good-as-random component
    df["woman_seat"] = seat.str.contains(r"\(Woman\)").astype(int)
    # vertical caste reservation: population-determined, NOT random
    df["caste_seat"] = seat.str.replace(r"\s*\(Woman\)", "", regex=True).str.strip()

    df["district"] = df["District"].astype(str).str.strip()
    df["block"] = df["PanchayatSamiti"].astype(str).str.strip()
    df["log_assets"] = np.log1p(
        pd.to_numeric(df["TotalValueOfCapitalAssets"], errors="coerce")
    )
    df["candidate_name"] = df["NameOfContestingCandidate"].astype(str)
    return df.reset_index(drop=True)


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="optional checksum-verified source file")
    ap.add_argument("--out", default="output/analysis.csv.gz")
    a = ap.parse_args()
    d = build(a.data)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.out, index=False, compression="gzip")
    print(f"built {len(d):,} rows -> {a.out}")
