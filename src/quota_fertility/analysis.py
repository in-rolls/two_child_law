"""Within-stratum comparisons with explicit finite-sample inference."""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from .config import BOOTSTRAPS, OUTCOMES, SEED
from .data import aggregate_events


def estimation_sample(data, outcome, cluster="block", stratum="stratum"):
    d = data.dropna(subset=[outcome, "woman_seat", stratum, cluster]).copy()
    support = d.groupby(stratum).woman_seat.transform("nunique").eq(2)
    return d[support].copy()


def within_arrays(data, outcome, cluster, stratum):
    d = estimation_sample(data, outcome, cluster, stratum)
    centered = d[[outcome, "woman_seat"]] - d.groupby(stratum)[
        [outcome, "woman_seat"]
    ].transform("mean")
    x = centered.woman_seat.to_numpy(float)
    y = centered[outcome].to_numpy(float)
    codes, labels = pd.factorize(d[cluster], sort=True)
    n, k, g = len(d), d[stratum].nunique() + 1, len(labels)
    if g < 2 or n <= k or x @ x <= 0:
        raise ValueError(
            "Insufficient treatment support or residual degrees of freedom"
        )
    correction = g / (g - 1) * (n - 1) / (n - k)
    return d, x, y, codes, correction


def estimate(data, outcome, cluster="block", stratum="stratum"):
    d, x, y, codes, correction = within_arrays(data, outcome, cluster, stratum)
    xx = x @ x
    beta = x @ y / xx
    residual = y - beta * x
    scores = np.bincount(codes, weights=x * residual)
    g = len(scores)
    se = np.sqrt(correction * (scores @ scores)) / xx
    critical = stats.t.ppf(0.975, g - 1)
    means = d.groupby("woman_seat")[outcome].mean()
    return {
        "outcome": outcome,
        "coef": beta,
        "se": se,
        "lo": beta - critical * se,
        "hi": beta + critical * se,
        "p": 2 * stats.t.sf(abs(beta / se), g - 1),
        "n": len(d),
        "clusters": g,
        "strata": d[stratum].nunique(),
        "df": g - 1,
        "mean_open": means.loc[0],
        "mean_reserved": means.loc[1],
        "min_cluster_n": int(d.groupby(cluster).size().min()),
        "max_cluster_n": int(d.groupby(cluster).size().max()),
    }


def wild_cluster_p(data, outcome, draws=BOOTSTRAPS, seed=SEED):
    """Null-imposed Rademacher wild cluster-t test, clustered by district.

    Strata are nested in districts. Multiplying null residuals by a district
    sign preserves their zero stratum means, so the within fit is exact.
    """
    d, x, y, codes, correction = within_arrays(data, outcome, "district", "stratum")
    if d.groupby("stratum").district.nunique().gt(1).any():
        raise ValueError("Wild-bootstrap clusters must contain entire strata")
    score = np.bincount(codes, weights=x * y)
    information = np.bincount(codes, weights=x * x)
    xx = information.sum()
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(draws, len(score)))
    betas = signs @ score / xx
    scores = signs * score - betas[:, None] * information
    ses = np.sqrt(correction * (scores * scores).sum(axis=1)) / xx
    reference = estimate(data, outcome, cluster="district")
    observed = abs(reference["coef"] / reference["se"])
    extreme = np.count_nonzero(np.abs(betas / ses) >= observed)
    p = (extreme + 1) / (draws + 1)
    return {
        "outcome": outcome,
        "p_wild": p,
        "draws": draws,
        "seed": seed,
        "mc_se": np.sqrt(p * (1 - p) / draws),
    }


def compare_models(candidates, events):
    main = events.copy()
    women = events.copy()
    for outcome in OUTCOMES:
        women[outcome] = women["women_" + outcome]
    main["history_stratum"] = (
        main.stratum + "|" + main.female_reserved_2015.astype("string")
    )
    agreement = main[~main.reservation_conflict & main.reported_category_unique]
    no_young = aggregate_events(candidates[~candidates.young_pre_birth])
    untrimmed = aggregate_events(candidates, complete_only=False)
    specs = [
        ("gp_main", main, "block", "stratum"),
        ("district_se", main, "district", "stratum"),
        ("candidate_weighted", candidates[candidates.complete], "block", "stratum"),
        ("women_only", women, "block", "stratum"),
        ("source_agreement", agreement, "block", "stratum"),
        ("history_strata", main, "block", "history_stratum"),
        ("no_young_pre", no_young, "block", "stratum"),
        ("untrimmed_children", untrimmed, "block", "stratum"),
        ("at_least_two", main[main.n_complete.ge(2)], "block", "stratum"),
    ]
    rows = []
    for name, data, cluster, stratum in specs:
        for outcome in OUTCOMES:
            row = estimate(data, outcome, cluster, stratum)
            row.update(
                spec=name,
                cluster=cluster,
                unit="candidate" if name == "candidate_weighted" else "election",
            )
            rows.append(row)
    estimates = pd.DataFrame(rows)
    estimates["p_holm"] = np.nan
    mask = estimates.spec.eq("gp_main")
    estimates.loc[mask, "p_holm"] = multipletests(
        estimates.loc[mask, "p"], method="holm"
    )[1]
    wild = pd.DataFrame(wild_cluster_p(main, outcome) for outcome in OUTCOMES)
    diagnostics = []
    for outcome in [
        "n_candidates",
        "n_female",
        "female_share",
        "any_woman",
        "complete_share",
        "covariate_observed",
    ]:
        diagnostics.append(estimate(main, outcome))
    balance = pd.DataFrame(
        estimate(main, outcome)
        for outcome in ["log_population", "sc_share", "st_share", "literacy"]
    )
    influence = []
    for district in sorted(main.district.unique()):
        for outcome in OUTCOMES:
            row = estimate(main[main.district.ne(district)], outcome)
            row["excluded_district"] = district
            influence.append(row)
    return {
        "estimates": estimates,
        "wild_bootstrap": wild,
        "entry_diagnostics": pd.DataFrame(diagnostics),
        "balance": balance,
        "leave_district_out": pd.DataFrame(influence),
    }


def descriptive_tables(candidates, events):
    d = candidates[candidates.complete]
    distribution = []
    for variable in ["pre", "post", "total"]:
        count = d[variable].clip(upper=6).value_counts().reindex(range(7), fill_value=0)
        for children, n in count.items():
            distribution.append(
                {
                    "variable": variable,
                    "children": str(children) if children < 6 else "6+",
                    "n": int(n),
                    "share_pct": 100 * n / len(d),
                }
            )
    age = d.assign(
        age_group=pd.cut(
            d.age,
            [20, 30, 40, 50, 60, 100],
            labels=["21–30", "31–40", "41–50", "51–60", "61–100"],
        )
    )
    ages = age.groupby("age_group", observed=True).agg(
        n=("age", "size"),
        pre=("pre", "mean"),
        post=("post", "mean"),
        total=("total", "mean"),
    )
    coverage = (
        events.groupby("woman_seat", dropna=False)
        .agg(
            events=("event_key", "size"),
            candidate_records=("n_candidates", "sum"),
            complete_records=("n_complete", "sum"),
            conflict_events=("reservation_conflict", "sum"),
            covariate_events=("population", "count"),
            women_events=("women_age", "count"),
        )
        .reset_index()
    )
    joint = pd.crosstab(d.pre.clip(upper=4), d.post.clip(upper=4)).reindex(
        index=range(5), columns=range(5), fill_value=0
    )
    return {
        "distribution": pd.DataFrame(distribution),
        "age_profile": ages.reset_index(),
        "coverage": coverage,
        "children_joint": joint.rename_axis("pre_children").reset_index(),
    }
