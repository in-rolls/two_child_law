"""Figures, tables, and repeated prose values from the same analytical outputs."""

import json
import re

import matplotlib.pyplot as plt
import numpy as np

from .config import BOOTSTRAPS, COLORS, FIGS, OUTCOMES, ROOT, SEED, TABS


def theme():
    plt.switch_backend("Agg")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.labelsize": 10,
            "axes.titlesize": 11,
            "savefig.dpi": 180,
            "pdf.fonttype": 42,
            "axes.axisbelow": True,
        }
    )


def save_figure(fig, name):
    for extension in ["pdf", "png"]:
        fig.savefig(FIGS / f"{name}.{extension}", bbox_inches="tight")
    plt.close(fig)


def figures(tables):
    theme()
    dist = tables["distribution"]
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.9), sharey=True, layout="constrained")
    for ax, variable, title in zip(
        axes, ["pre", "post"], ["Before the cutoff", "After the cutoff"]
    ):
        x = dist[dist.variable.eq(variable)]
        ax.bar(
            x.children, x.share_pct, color=COLORS[int(variable == "post")], width=0.72
        )
        ax.set(xlabel="Recorded children", title=title, ylim=(0, 80))
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Candidate records (%)")
    save_figure(fig, "children_distribution")
    profile = tables["age_profile"]
    fig, ax = plt.subplots(figsize=(6.7, 3.1), layout="constrained")
    ax.plot(
        profile.age_group, profile.pre, "o-", color=COLORS[0], label="Before cutoff"
    )
    ax.plot(
        profile.age_group, profile.post, "o-", color=COLORS[1], label="After cutoff"
    )
    ax.set(
        xlabel="Recorded candidate age (years)",
        ylabel="Mean recorded children",
        ylim=(0, None),
    )
    ax.legend(frameon=False, ncols=2, loc="upper left")
    save_figure(fig, "age_profile")
    estimates = tables["estimates"]
    fig, axes = plt.subplots(1, 4, figsize=(8, 3.0), layout="constrained")
    specs = [
        "gp_main",
        "candidate_weighted",
        "women_only",
        "source_agreement",
        "history_strata",
    ]
    labels = [
        "Equal election weights",
        "Candidate weights",
        "Women candidates",
        "Sources agree",
        "Within quota history",
    ]
    for ax, (outcome, (title, unit)) in zip(axes, OUTCOMES.items()):
        x = estimates[estimates.outcome.eq(outcome)].set_index("spec").loc[specs]
        y = np.arange(len(x))[::-1]
        ax.errorbar(
            x.coef,
            y,
            xerr=np.vstack([x.coef - x.lo, x.hi - x.coef]),
            fmt="o",
            color=COLORS[1],
            capsize=2,
            markersize=4,
        )
        ax.axvline(0, lw=0.8, color="#999999")
        ax.set(
            xlabel=unit,
            title={
                "age": "Age",
                "pre": "Before cutoff",
                "post": "After cutoff",
                "total": "Total children",
            }[outcome],
            yticks=y,
        )
        ax.set_yticklabels(labels if ax is axes[0] else [])
        ax.set_ylim(-0.6, len(x) - 0.4)
    save_figure(fig, "quota_comparisons")


def tex_escape(value):
    return str(value).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


def latex_table(path, headings, rows):
    lines = [
        r"\begin{tabular}{l" + "r" * (len(headings) - 1) + "}",
        r"\toprule",
        " & ".join(tex_escape(h) for h in headings) + r" \\",
        r"\midrule",
    ]
    for row in rows:
        lines.append(" & ".join(tex_escape(v) for v in row) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}"])
    (TABS / path).write_text("\n".join(lines) + "\n")


def interval(row, scale=1):
    digits = 3 if row.outcome in {"pre", "post", "total"} else 2
    return (
        f"{scale * row.coef:.{digits}f} "
        f"[{scale * row.lo:.{digits}f}, {scale * row.hi:.{digits}f}]"
    )


def p_text(value):
    return "$<0.0001$" if value < 0.0001 else f"{value:.4f}"


def latex_tables(tables, metrics):
    latex_table(
        "sample.tex",
        ["Stage", "Records"],
        [
            ["Deposited candidate collection", f'{metrics["raw_records"]:,}'],
            ["General-election records, all phases", f'{metrics["general_records"]:,}'],
            ["Canonical 2020 records", f'{metrics["candidate_records"]:,}'],
            [
                "Complete, plausibility-screened records",
                f'{metrics["complete_records"]:,}',
            ],
            ["GP election events", f'{metrics["events"]:,}'],
            [
                "Events with known primary reservation",
                f'{metrics["known_reservation_events"]:,}',
            ],
            ["Events with Census population", f'{metrics["covariate_events"]:,}'],
        ],
    )
    est = tables["estimates"]
    main = est[est.spec.eq("gp_main")]
    latex_table(
        "main_estimates.tex",
        ["Outcome", "Non-quota mean", "Quota mean", "Difference [95% CI]", "GPs"],
        [
            [
                OUTCOMES[r.outcome][0],
                f"{r.mean_open:.2f}",
                f"{r.mean_reserved:.2f}",
                interval(r),
                f"{r.n:,}",
            ]
            for r in main.itertuples()
        ],
    )
    diagnostics = tables["entry_diagnostics"]
    names = {
        "n_candidates": ("Candidate records", 1),
        "n_female": ("Female candidate records", 1),
        "female_share": ("Female share (pp)", 100),
        "any_woman": ("Any woman candidate (pp)", 100),
        "complete_share": ("Complete records (pp)", 100),
        "covariate_observed": ("Census linkage (pp)", 100),
    }
    latex_table(
        "entry.tex",
        ["Outcome", "Difference [95% CI]", "GPs"],
        [
            [names[r.outcome][0], interval(r, names[r.outcome][1]), f"{r.n:,}"]
            for r in diagnostics.itertuples()
        ],
    )
    names = {
        "log_population": "Log population",
        "sc_share": "Scheduled Caste share (pp)",
        "st_share": "Scheduled Tribe share (pp)",
        "literacy": "Literacy, age 7+ (pp)",
    }
    latex_table(
        "balance.tex",
        ["Census 2001 measure", "Difference [95% CI]", "GPs"],
        [
            [names[r.outcome], interval(r), f"{r.n:,}"]
            for r in tables["balance"].itertuples()
        ],
    )
    specs = {
        "gp_main": "Equal election weights",
        "district_se": "District-clustered intervals",
        "candidate_weighted": "Candidate weights",
        "women_only": "Women candidates",
        "source_agreement": "Reservation sources agree",
        "history_strata": "Within 2015 quota history",
        "no_young_pre": "Exclude young/pre-cutoff flags",
        "untrimmed_children": "No upper child-count screen",
        "at_least_two": "At least two complete records",
    }
    for outcome in OUTCOMES:
        rows = est[est.outcome.eq(outcome)]
        latex_table(
            f"sensitivity_{outcome}.tex",
            ["Specification", "Difference [95% CI]", "N", "Clusters"],
            [
                [specs[r.spec], interval(r), f"{r.n:,}", r.clusters]
                for r in rows.itertuples()
            ],
        )
    wild = tables["wild_bootstrap"].set_index("outcome")
    latex_table(
        "inference.tex",
        ["Outcome", "Block t p", "Holm p", "District wild p"],
        [
            [
                OUTCOMES[r.outcome][0],
                p_text(r.p),
                p_text(r.p_holm),
                p_text(wild.loc[r.outcome, "p_wild"]),
            ]
            for r in main.itertuples()
        ],
    )
    (TABS / "style.tex").write_text(
        r"\newcommand{\TableStyle}{\small\renewcommand{\arraystretch}{1.15}}" + "\n"
    )


def write_macros(metrics, tables):
    values = {
        "nCandidates": f'{metrics["candidate_records"]:,}',
        "nComplete": f'{metrics["complete_records"]:,}',
        "nEvents": f'{metrics["events"]:,}',
        "nCovariates": f'{metrics["covariate_events"]:,}',
        "pctPostThree": f'{metrics["post_three_plus_pct"]:.2f}',
        "pctMixedLarge": f'{metrics["mixed_large_family_pct"]:.2f}',
        "nConflicts": f'{metrics["conflict_events"]:,}',
        "nPrimaryMissing": str(metrics["missing_reservation_events"]),
        "nUnderage": str(metrics["under_21"]),
        "nYoungPre": str(metrics["young_pre_birth"]),
        "nBadKey": str(metrics["ambiguous_key"]),
        "nInvalidChildren": str(metrics["invalid_children"]),
        "nGeneralNext": str(metrics["non_2020_general"]),
    }
    main = tables["estimates"].query("spec == 'gp_main'").set_index("outcome")
    for outcome in OUTCOMES:
        r = main.loc[outcome]
        prefix = outcome.title()
        digits = 2 if outcome == "age" else 3
        for key in ["coef", "lo", "hi"]:
            values[prefix + key.title()] = f"{r[key]:.{digits}f}"
    values["nMain"] = f'{int(main.loc["age", "n"]):,}'
    values["nClusters"] = str(int(main.loc["age", "clusters"]))
    values["nStrata"] = f'{int(main.loc["age", "strata"]):,}'
    values["nWild"] = f"{BOOTSTRAPS:,}"
    values["bootstrapSeed"] = str(SEED)
    (TABS / "macros.tex").write_text(
        "\n".join("\\newcommand{\\" + k + "}{" + v + "}" for k, v in values.items())
        + "\n"
    )
    (TABS / "macro_values.json").write_text(json.dumps(values, indent=2) + "\n")


def write_readme(metrics, tables):
    path = ROOT / "README.md"
    original = path.read_text()
    adjacent = re.search(
        r"<!-- adjacent:start -->.*?<!-- adjacent:end -->", original, re.S
    )
    main = tables["estimates"].query("spec == 'gp_main'").set_index("outcome")
    age, post = main.loc["age"], main.loc["post"]
    summary = (
        f'The analysis covers **{metrics["candidate_records"]:,} candidate records in '
        f'{metrics["events"]:,} GP election events** from the two 2020 phases. '
        f'{metrics["complete_records"]:,} records meet the common '
        "plausibility screen.\n\n"
        f'Only {metrics["post_three_plus_pct"]:.2f}% of those records report more than '
        "two children after the cutoff. This is a recorded family-size pattern; "
        "it is not an estimate of the law’s effect or a count of "
        "legally ineligible candidates.\n\n"
        f"Within district–samiti–caste strata, women-reserved elections have a "
        f'{abs(age.coef):.2f}-year {"lower" if age.coef < 0 else "higher"} '
        "mean candidate age "
        f"(difference {age.coef:.2f}; 95% CI {age.lo:.2f} to {age.hi:.2f}) and "
        f"{post.coef:.2f} more recorded post-cutoff children per candidate "
        f"(95% CI {post.lo:.2f} to {post.hi:.2f}), giving each election equal weight. "
        "The estimates describe conditional composition differences. "
        "They do not establish changes in individual fertility or political entry."
    )
    template = (ROOT / "docs/README.md.in").read_text()
    rendered = template.replace("{{ results }}", summary)
    rendered += (
        "\n"
        + (
            adjacent.group()
            if adjacent
            else "<!-- adjacent:start -->\n\n<!-- adjacent:end -->"
        )
        + "\n"
    )
    path.write_text(rendered)
