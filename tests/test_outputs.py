import json
import re

import numpy as np
import pandas as pd
from pypdf import PdfReader

from quota_fertility.analysis import estimate
from quota_fertility.config import DERIVED, ROOT, TABS


def test_pinned_source_counts_and_election_conservation():
    c = pd.read_parquet(DERIVED / "candidates.parquet")
    e = pd.read_parquet(DERIVED / "events.parquet")
    summary = json.loads((TABS / "summary.json").read_text())
    assert len(c) == 67689
    assert len(e) == 11300
    assert c.source_id.is_unique and e.event_key.is_unique
    assert e.n_candidates.sum() == len(c)
    assert e.n_complete.sum() == c.complete.sum() == summary["complete_records"]
    assert c.complete.sum() == 67597
    assert summary["non_2020_general"] == 88
    assert c.woman_seat.isna().sum() == 153
    assert e.population.notna().sum() == 4706
    assert not any(
        "name" in field or "mobile" in field or "email" in field for field in c.columns
    )


def test_distribution_mass_and_joint_denominators():
    dist = pd.read_csv(TABS / "distribution.csv")
    summary = json.loads((TABS / "summary.json").read_text())
    for _, group in dist.groupby("variable"):
        assert group.n.sum() == summary["complete_records"]
        np.testing.assert_allclose(group.share_pct.sum(), 100)
        assert group.children.iloc[-1] == "6+"
    joint = pd.read_csv(TABS / "children_joint.csv")
    assert (
        joint.drop(columns="pre_children").to_numpy().sum()
        == summary["complete_records"]
    )


def test_published_estimate_recomputes_and_total_is_sum_of_components():
    e = pd.read_parquet(DERIVED / "events.parquet")
    estimates = pd.read_csv(TABS / "estimates.csv")
    main = estimates[estimates.spec.eq("gp_main")].set_index("outcome")
    result = estimate(e, "age")
    np.testing.assert_allclose(
        main.loc["age", ["coef", "se", "lo", "hi"]].to_numpy(float),
        [result[k] for k in ["coef", "se", "lo", "hi"]],
    )
    np.testing.assert_allclose(
        main.loc["total", "coef"], main.loc["pre", "coef"] + main.loc["post", "coef"]
    )
    assert (main.p_holm >= main.p).all()
    assert main.n.nunique() == 1
    assert np.isfinite(estimates[["coef", "se", "lo", "hi"]]).all().all()
    assert (estimates.lo <= estimates.coef).all() and (
        estimates.coef <= estimates.hi
    ).all()


def test_macros_and_manuscript_agree_with_machine_readable_estimates():
    macros = json.loads((TABS / "macro_values.json").read_text())
    summary = json.loads((TABS / "summary.json").read_text())
    assert macros["nCandidates"] == f'{summary["candidate_records"]:,}'
    main = (
        pd.read_csv(TABS / "estimates.csv")
        .query("spec == 'gp_main'")
        .set_index("outcome")
    )
    assert macros["AgeCoef"] == f'{main.loc["age", "coef"]:.2f}'
    assert macros["PostHi"] == f'{main.loc["post", "hi"]:.3f}'
    tex = (ROOT / "ms/main.tex").read_text()
    generated = (TABS / "macros.tex").read_text()
    for name in re.findall(r"\\newcommand\{\\([^}]+)\}", generated):
        assert "\\" + name in tex, name
    readme = (ROOT / "README.md").read_text()
    assert macros["nCandidates"] in readme and macros["AgeCoef"] in readme
    assert "{{ results }}" not in readme
    assert (
        readme.count("<!-- adjacent:start -->")
        == readme.count("<!-- adjacent:end -->")
        == 1
    )


def test_compiled_paper_has_resolved_citations_and_expected_exhibits():
    path = ROOT / "ms/main.pdf"
    assert path.is_file(), "Run make paper before the complete output tests"
    pages = PdfReader(path).pages
    text = "\n".join(p.extract_text() for p in pages)
    assert len(pages) >= 5
    assert "??" not in text
    for title in [
        "Candidate composition",
        "Predetermined Census",
        "Family Composition",
    ]:
        assert title in text
