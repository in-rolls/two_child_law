"""
descriptive.py  --  the two-child norm's footprint in the candidate
universe. DESCRIPTIVE, not causal: the norm does not vary within Rajasthan,
so these are facts about who appears on the ballot under the norm, novel
because Amar (2025) never observes candidate fertility, but not effects.

D1 truncation: the pool is cut at the cap (mechanical eligibility filter).
D2 age-grandfathering: pre-1995 births are exempt, so the eligible pool
   over-represents older cohorts; reproduces Amar's Table 6.5 age shift as
   direct observation.
D3 constrained vs unconstrained benchmark: the same data hold an
   unconstrained fertility distribution (pre-1995 births) and a constrained
   one (post-1995 births). Their contrast is the norm's footprint on
   fertility, using a within-data benchmark rather than a cross-state one.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from build import build, CAP


def d1_truncation(df):
    dist = df.post.clip(upper=CAP + 1).value_counts().sort_index()
    dist.index = [str(i) if i <= CAP else f">{CAP}" for i in dist.index]
    out = dist.rename("n").rename_axis("post_children").reset_index()
    out["share_pct"] = (100 * out.n / out.n.sum()).round(3)
    out.attrs["share_over_cap_pct"] = round(100 * df.over_cap.mean(), 3)
    return out


def d2_age(df):
    df = df.assign(cohort=pd.cut(df.age, [17, 30, 40, 50, 60, 100],
                   labels=["<=30", "31-40", "41-50", "51-60", "60+"]))
    return (df.groupby("cohort", observed=True)
            .agg(n=("post", "size"), mean_pre=("pre", "mean"),
                 mean_post=("post", "mean"), mean_total=("total", "mean"),
                 share_over_cap_pct=("over_cap", lambda s: 100 * s.mean()))
            .round(3).reset_index())


def d3_benchmark(df):
    """Unconstrained (pre-cutoff births, candidates 50+) vs constrained
    (post-cutoff births, candidates <=40 whose fertility postdates 1995)."""
    unc = df.loc[df.age >= 50, "pre"]
    con = df.loc[df.age <= 40, "post"]
    rows = []
    for k in range(0, 6):
        rows.append(dict(children=k,
                         unconstrained_pre_share=round((unc == k).mean(), 4),
                         constrained_post_share=round((con == k).mean(), 4)))
    out = pd.DataFrame(rows)
    out.attrs["unc_mean"] = round(unc.mean(), 3)
    out.attrs["con_mean"] = round(con.mean(), 3)
    out.attrs["unc_share_3plus"] = round((unc >= 3).mean(), 4)
    out.attrs["con_share_3plus"] = round((con >= 3).mean(), 4)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="optional checksum-verified source file")
    ap.add_argument("--outdir", default="output")
    a = ap.parse_args(argv)
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    df = build(a.data)

    d1 = d1_truncation(df); d1.to_csv(out / "desc_d1_truncation.csv", index=False)
    d2 = d2_age(df); d2.to_csv(out / "desc_d2_age.csv", index=False)
    d3 = d3_benchmark(df); d3.to_csv(out / "desc_d3_benchmark.csv", index=False)

    print("D1 truncation (share over cap = "
          f"{d1.attrs['share_over_cap_pct']}%):")
    print(d1.to_string(index=False))
    print("\nD2 age-grandfathering:")
    print(d2.to_string(index=False))
    print(f"\nD3 unconstrained (pre, 50+) mean={d3.attrs['unc_mean']} "
          f"(3+ share {d3.attrs['unc_share_3plus']}) vs "
          f"constrained (post, <=40) mean={d3.attrs['con_mean']} "
          f"(3+ share {d3.attrs['con_share_3plus']}):")
    print(d3.to_string(index=False))
    print(f"\nwritten to {out}/desc_*.csv")


if __name__ == "__main__":
    main()
