"""
identified.py  --  the single causal analysis the data licenses.

Identification
--------------
The two-child norm does not vary within Rajasthan, so its average effect is
NOT identified here (that needs a within-state repeal; see notes/). What is
exogenous is the horizontal women's reservation of a gram panchayat, which
Rajasthan rotates by lottery and which Chattopadhyay-Duflo (2004), Bhavnani
(2009), and the quota_representation validation treat as as-good-as-random. The
vertical caste reservation is population-determined and is conditioned out
(caste-stratum fixed effects). District-clustered SEs; the rotation unit is
within district/block, so block FE is offered as a tighter alternative.

Estimand
--------
The causal effect of (random) women's reservation on the fertility-and-age
composition of the sarpanch candidate pool. Outcomes:
  age, old_grandfathered (>=50, the pre-1995-family cohort),
  pre  (grandfathered births), post (capped births).
Reported two ways:
  (1) full pool   -- the total reduced-form effect (includes the mechanical
                     shift to women candidates that reservation causes).
  (2) women only  -- holds gender fixed, isolating selection among women.

Reading
-------
Reservation pulls the pool toward younger, fertility-constrained entrants
(more post-cutoff, fewer grandfathered) and away from older grandfathered
candidates. This is Amar's E1 win-probability channel under an exogenous
shock: where winning is likely, fertility-constrained aspirants enter rather
than ceding to grandfathered elders. It is a mechanism estimate, not the
norm's average effect.

Validation TODO (do before shipping a paper): join GP covariates from SHRUG
and run a balance test of woman_seat within caste stratum + rotation block.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
import statsmodels.formula.api as smf

from build import build

OUTCOMES = ["age", "old_grandfathered", "pre", "post"]


def _est(data, outcome, fe="C(caste_seat)", cluster="district"):
    m = smf.ols(f"{outcome} ~ woman_seat + {fe}", data=data).fit(
        cov_type="cluster", cov_kwds={"groups": data[cluster]})
    return dict(outcome=outcome, coef=m.params["woman_seat"],
                se=m.bse["woman_seat"], t=m.tvalues["woman_seat"],
                p=m.pvalues["woman_seat"], n=int(m.nobs),
                nclust=data[cluster].nunique())


def run(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    full = pd.DataFrame(_est(df, o) for o in OUTCOMES)
    women = pd.DataFrame(_est(df[df.female == 1], o) for o in OUTCOMES)
    # tighter spec: block FE within caste stratum
    block = pd.DataFrame(
        _est(df, o, fe="C(caste_seat) + C(block)", cluster="district")
        for o in OUTCOMES)
    means = (df.groupby(["caste_seat", "woman_seat"])
             .agg(n=("age", "size"), mean_age=("age", "mean"),
                  share_old=("old_grandfathered", "mean"),
                  mean_pre=("pre", "mean"), mean_post=("post", "mean"))
             .round(3).reset_index())
    return {"full_pool": full, "women_only": women,
            "block_fe": block, "stratum_means": means}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="optional checksum-verified source file")
    ap.add_argument("--outdir", default="output")
    a = ap.parse_args(argv)
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    df = build(a.data)
    res = run(df)
    for k, v in res.items():
        v.to_csv(out / f"identified_{k}.csv", index=False)
        print(f"\n## {k}")
        print(v.round(4).to_string(index=False))
    print(f"\nwritten to {out}/identified_*.csv")


if __name__ == "__main__":
    main()
