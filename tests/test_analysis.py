import numpy as np
import pandas as pd
import pytest
import statsmodels.formula.api as smf

from quota_fertility.analysis import estimate, estimation_sample, wild_cluster_p


def synthetic(seed=13, effect=2):
    rng = np.random.default_rng(seed)
    rows = []
    for district in range(10):
        for block in range(2):
            for caste in range(2):
                for seat in range(6):
                    z = seat % 2
                    rows.append(
                        {
                            "district": str(district),
                            "block": f"{district}|{block}",
                            "stratum": f"{district}|{block}|{caste}",
                            "woman_seat": z,
                            "age": 10
                            + district
                            + 3 * caste
                            + effect * z
                            + rng.normal(),
                        }
                    )
    return pd.DataFrame(rows)


@pytest.mark.parametrize("cluster", ["block", "district"])
def test_within_estimator_matches_full_statsmodels_dummy_regression(cluster):
    d = synthetic()
    ours = estimate(d, "age", cluster)
    fit = smf.ols("age ~ woman_seat + C(stratum)", data=d).fit(
        cov_type="cluster",
        cov_kwds={"groups": d[cluster], "use_correction": True, "df_correction": True},
        use_t=True,
    )
    np.testing.assert_allclose(
        [ours["coef"], ours["se"], ours["lo"], ours["hi"], ours["p"]],
        [
            fit.params["woman_seat"],
            fit.bse["woman_seat"],
            *fit.conf_int().loc["woman_seat"],
            fit.pvalues["woman_seat"],
        ],
        rtol=1e-10,
    )


def test_single_arm_strata_do_not_supply_fake_support():
    d = synthetic()
    added = d.iloc[:4].copy()
    added["stratum"] = "unsupported"
    added["woman_seat"] = 1
    added["age"] = 999
    both = pd.concat([d, added])
    assert len(estimation_sample(both, "age")) == len(d)
    assert estimate(both, "age")["coef"] == pytest.approx(estimate(d, "age")["coef"])


def test_planted_effect_is_recovered_and_interval_has_reasonable_coverage():
    covered = 0
    estimates = []
    for seed in range(100):
        result = estimate(synthetic(seed), "age")
        estimates.append(result["coef"])
        covered += result["lo"] <= 2 <= result["hi"]
    assert np.mean(estimates) == pytest.approx(2, abs=0.04)
    assert 87 <= covered <= 100


def test_bootstrap_is_seeded_and_uses_finite_draw_floor():
    d = synthetic(effect=0)
    one = wild_cluster_p(d, "age", draws=199, seed=99)
    two = wild_cluster_p(d, "age", draws=199, seed=99)
    assert one == two
    assert one["p_wild"] >= 1 / 200
    assert one["p_wild"] * 200 == pytest.approx(round(one["p_wild"] * 200))


def test_bootstrap_matches_brute_force_null_imposed_refits():
    d = synthetic(effect=0)
    n_draws, seed = 39, 11
    null_mean = d.groupby("stratum").age.transform("mean")
    null_residual = d.age - null_mean
    labels = sorted(d.district.unique())
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n_draws, len(labels)))
    observed = estimate(d, "age", "district")
    threshold = abs(observed["coef"] / observed["se"])
    extreme = 0
    for row in signs:
        boot = d.copy()
        boot["age"] = null_mean + null_residual * d.district.map(dict(zip(labels, row)))
        fitted = estimate(boot, "age", "district")
        extreme += abs(fitted["coef"] / fitted["se"]) >= threshold
    assert wild_cluster_p(d, "age", n_draws, seed)["p_wild"] == (extreme + 1) / (
        n_draws + 1
    )
