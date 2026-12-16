"""Statistical analysis of results/evaluated.csv.

Usage: uv run python analysis/analyze.py [--level majority|strict|run]

Unit of analysis: the question. Per model, condition and question the three
repetitions are combined into one binary value (default: majority, i.e. at
least 2 of 3 correct; sensitivity analyses: strict = 3 of 3, run = every run
as its own observation, descriptive only).

Models have a role in config/experiment.yaml:
- primary models: confirmatory tests; Holm correction over all planned
  contrasts of all primary models (one family);
- secondary models: the same tests, reported as exploratory, with a separate
  Holm adjustment that is only descriptive.

Costs are computed from the token counts and price_usd_per_mtok in the
configuration. Writes CSV tables and report_<level>.md to results/analysis/.
"""

import argparse
import math
from pathlib import Path

import pandas as pd
import yaml
from statsmodels.stats.contingency_tables import cochrans_q, mcnemar
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[1]
CONTRASTS = [
    ("B", "A"),
    ("C", "B"),
    ("C", "A"),
    ("D", "C"),
]  # planned contrasts (first vs second)
ROLE_ORDER = {"primary": 0, "secondary": 1}  # primary models first in all tables


def sort_by_role(column):
    """Sort key for DataFrame.sort_values: primary before secondary, other columns as they are."""
    return column.map(ROLE_ORDER) if column.name == "role" else column


def newcombe_paired(both_correct, only_first, only_second, neither, alpha=0.05):
    """Confidence interval for the difference of two paired proportions (Newcombe 1998, method 10).

    The questions are the pairs: each question was answered under both conditions.

    Args:
        both_correct (int): Questions correct under both conditions.
        only_first (int): Questions correct only under the first condition.
        only_second (int): Questions correct only under the second condition.
        neither (int): Questions correct under neither condition.
        alpha (float): 1 - confidence level. Defaults to 0.05 (95% interval).

    Returns:
        tuple[float, float, float]: Difference p1 - p2 (accuracy of the first
        minus the second condition, as a share between -1 and 1), lower and
        upper bound of the interval.
    """
    # short names as in Newcombe's paper, so the formula can be checked against it
    a, b, c, d = both_correct, only_first, only_second, neither
    n = a + b + c + d
    p1, p2 = (
        (a + b) / n,
        (a + c) / n,
    )  # accuracy under the first and the second condition
    # Wilson score intervals of the two single proportions
    lower1, upper1 = proportion_confint(a + b, n, alpha, method="wilson")
    lower2, upper2 = proportion_confint(a + c, n, alpha, method="wilson")
    # phi: correlation of the paired answers, with Newcombe's continuity correction
    denominator = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    numerator = a * d - b * c
    if numerator > 0:
        numerator = max(numerator - n / 2, 0)
    phi = numerator / denominator if denominator else 0.0
    # distances from the difference to the lower and the upper bound
    delta = math.sqrt(
        max(
            (p1 - lower1) ** 2
            - 2 * phi * (p1 - lower1) * (upper2 - p2)
            + (upper2 - p2) ** 2,
            0,
        )
    )
    epsilon = math.sqrt(
        max(
            (upper1 - p1) ** 2
            - 2 * phi * (upper1 - p1) * (p2 - lower2)
            + (p2 - lower2) ** 2,
            0,
        )
    )
    difference = p1 - p2
    return difference, max(difference - delta, -1), min(difference + epsilon, 1)


def question_level(runs, level):
    """Combine the repetitions into one correct/incorrect value per model, condition and question.

    Args:
        runs (pandas.DataFrame): Rows of evaluated.csv.
        level (str): "majority" (at least half of the repetitions correct)
            or "strict" (all repetitions correct).

    Returns:
        pandas.DataFrame: Index (model_alias, qid), one column per condition,
        values 1 or 0.

    Raises:
        ValueError: For any other level.
    """
    correct_by_question = runs.groupby(["model_alias", "condition", "qid"])["correct"]
    if level == "majority":
        combined = (correct_by_question.mean() >= 0.5).astype(int)
    elif level == "strict":
        combined = (correct_by_question.mean() == 1).astype(int)
    else:
        raise ValueError(level)
    return combined.unstack("condition")


def load_models():
    """Read the model entries from config/experiment.yaml.

    Returns:
        dict: Model alias -> entry (provider, model, role, prices, ...).
    """
    config = yaml.safe_load(
        (ROOT / "config/experiment.yaml").read_text(encoding="utf-8")
    )
    return config["models"]


def md(table, index=True):
    """Return a DataFrame as a Markdown table, or "(no data)" if it is empty."""
    return table.to_markdown(index=index) if len(table) else "(no data)"


def model_tests(runs, level):
    """Run the inferential tests for each model at question level.

    Per model: Cochran's Q over all conditions present (at least three), and
    for each planned contrast an exact McNemar test with the Newcombe interval
    of the accuracy difference. Holm's correction is applied to the McNemar
    p-values separately for each role (one family per role).

    Args:
        runs (pandas.DataFrame): Rows of evaluated.csv (without mock models).
        level (str): "majority" or "strict" (see question_level).

    Returns:
        pandas.DataFrame: One row per test with role, model, repetitions,
        test name, number of questions, the four cell counts and the
        difference with interval (McNemar only), statistic, p_raw, p_holm,
        and inference ("confirmatory" or "exploratory"). Empty if no test
        could be run.
    """
    tests = []
    for alias, model_runs in runs.groupby("model_alias"):
        role = model_runs["role"].iloc[0]
        repetition_count = int(model_runs["repetition"].nunique())
        # one row per question, one column per condition; drop conditions without data,
        # then questions with a missing condition (tests need complete pairs)
        wide = (
            question_level(model_runs, level)
            .loc[alias]
            .dropna(axis=1, how="all")
            .dropna()
        )
        conditions = [condition for condition in "ABCD" if condition in wide.columns]
        if len(conditions) >= 3:
            q_test = cochrans_q(wide[conditions].values)
            tests.append(
                {
                    "role": role,
                    "model": alias,
                    "repetitions": repetition_count,
                    "test": f"Cochran's Q ({','.join(conditions)})",
                    "n_questions": len(wide),
                    "statistic": q_test.statistic,
                    "p_raw": q_test.pvalue,
                }
            )
        for first, second in CONTRASTS:
            if first not in wide or second not in wide:
                continue
            first_correct, second_correct = wide[first], wide[second]
            # 2x2 table of the paired answers
            both_correct = int(((first_correct == 1) & (second_correct == 1)).sum())
            only_first = int(((first_correct == 1) & (second_correct == 0)).sum())
            only_second = int(((first_correct == 0) & (second_correct == 1)).sum())
            neither = int(((first_correct == 0) & (second_correct == 0)).sum())
            mcnemar_test = mcnemar(
                [[both_correct, only_first], [only_second, neither]], exact=True
            )
            difference, lower, upper = newcombe_paired(
                both_correct, only_first, only_second, neither
            )
            tests.append(
                {
                    "role": role,
                    "model": alias,
                    "repetitions": repetition_count,
                    "test": f"McNemar {first} vs {second}",
                    "n_questions": len(wide),
                    "a_both": both_correct,
                    "b_only_first": only_first,
                    "c_only_second": only_second,
                    "d_neither": neither,
                    "diff_pp": 100 * difference,
                    "ci_low_pp": 100 * lower,
                    "ci_high_pp": 100 * upper,
                    "statistic": mcnemar_test.statistic,
                    "p_raw": mcnemar_test.pvalue,
                }
            )
    results = pd.DataFrame(tests)
    if results.empty:
        return results
    results["p_holm"] = float("nan")
    for role in results[
        "role"
    ].unique():  # one Holm family per role; Cochran's Q is not adjusted
        family = results.test.str.startswith("McNemar") & (results.role == role)
        if family.any():
            results.loc[family, "p_holm"] = multipletests(
                results.loc[family, "p_raw"], method="holm"
            )[1]
    results["inference"] = (
        results["role"]
        .map({"primary": "confirmatory", "secondary": "exploratory"})
        .fillna("exploratory")
    )
    return results.sort_values(["role", "model"], key=sort_by_role)


def main():
    """Command-line entry point: write the tables and the report for the chosen level.

    Options:
        --level: "majority" (default), "strict", or "run" (descriptive only,
            no tests).
        --input: Evaluated runs. Defaults to results/evaluated.csv.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--level", default="majority", choices=["majority", "strict", "run"]
    )
    parser.add_argument("--input", default=str(ROOT / "results/evaluated.csv"))
    args = parser.parse_args()
    output_dir = ROOT / "results/analysis"
    output_dir.mkdir(parents=True, exist_ok=True)
    models = load_models()
    runs = pd.read_csv(args.input)
    mock_aliases = [
        alias for alias, model in models.items() if model.get("provider") == "mock"
    ]
    # smoke-test runs never enter the real analysis (unless only mock runs exist)
    if (~runs.model_alias.isin(mock_aliases)).any():
        runs = runs[~runs.model_alias.isin(mock_aliases)].copy()
    if "role" not in runs or runs["role"].isna().any():
        runs["role"] = runs["model_alias"].map(
            lambda alias: models.get(alias, {}).get("role", "secondary")
        )
    # cost per run = tokens / 1 million x list price per million tokens
    prices = {
        alias: model.get("price_usd_per_mtok", {"input": 0, "output": 0})
        for alias, model in models.items()
    }
    runs["cost_usd"] = [
        (run.input_tokens or 0) / 1e6 * prices.get(run.model_alias, {}).get("input", 0)
        + (run.output_tokens or 0)
        / 1e6
        * prices.get(run.model_alias, {}).get("output", 0)
        for run in runs.fillna({"input_tokens": 0, "output_tokens": 0}).itertuples()
    ]
    report = [
        f"# Analysis report (level: {args.level})",
        "",
        "Primary models: confirmatory analysis. Secondary models: exploratory analysis.",
        "",
    ]

    # 1 Descriptive: run-level accuracy with Wilson CI, tokens, latency, cost
    rows = []
    for (role, alias, condition), group in runs.groupby(
        ["role", "model_alias", "condition"]
    ):
        correct_count, run_count = int(group.correct.sum()), len(group)
        lower, upper = proportion_confint(correct_count, run_count, method="wilson")
        rows.append(
            {
                "role": role,
                "model": alias,
                "condition": condition,
                "repetitions": int(group.repetition.nunique()),
                "runs": run_count,
                "correct": correct_count,
                "accuracy": correct_count / run_count,
                "ci_low": lower,
                "ci_high": upper,
                "mean_input_tokens": group.input_tokens.mean(),
                "mean_output_tokens": group.output_tokens.mean(),
                "mean_latency_s": group.latency_s.mean(),
                "cost_usd": group.cost_usd.sum(),
            }
        )
    accuracy = pd.DataFrame(rows).sort_values(
        ["role", "model", "condition"], key=sort_by_role
    )
    accuracy.to_csv(output_dir / "accuracy_runs.csv", index=False)
    report += [
        "## Run-level accuracy (Wilson 95% CI), tokens, latency, cost",
        "",
        md(accuracy.round(3), index=False),
        "",
    ]

    cost = (
        runs.groupby(["role", "model_alias"])
        .agg(
            runs=("run_id", "count"),
            cost_usd=("cost_usd", "sum"),
            mean_cost_per_run=("cost_usd", "mean"),
        )
        .round(4)
    )
    cost.to_csv(output_dir / "cost.csv")
    report += [
        "## Cost per model (list prices from the configuration)",
        "",
        md(cost),
        "",
    ]

    # Model identity: the returned id should start with the requested id (dated snapshots
    # and Ollama digests are fine); anything else points to rerouting or a wrong model id.
    # served_by lists the hosts that answered (OpenRouter); more than one host means
    # the routing was not fixed.
    if "model" in runs:
        id_ok = [
            str(returned).startswith(str(requested))
            for returned, requested in zip(runs["model"], runs["model_requested"])
        ]
        identity = (
            runs.assign(id_ok=id_ok)
            .groupby(["role", "model_alias"])
            .agg(
                returned_ids=(
                    "model",
                    lambda ids: ", ".join(sorted(map(str, ids.dropna().unique()))),
                ),
                runs_with_other_id=("id_ok", lambda ok: int((~ok).sum())),
            )
        )
        if (
            "served_by" in runs
        ):  # host that answered, reported by routing services (OpenRouter)
            identity["served_by"] = runs.groupby(["role", "model_alias"]).served_by.agg(
                lambda hosts: ", ".join(
                    f"{host} ({count})"
                    for host, count in hosts.dropna().value_counts().items()
                )
            )
        identity.to_csv(output_dir / "model_ids.csv")
        report += ["## Returned model identifiers", "", md(identity), ""]

    distribution = pd.crosstab(
        [runs.role, runs.model_alias, runs.condition], runs.outcome, normalize="index"
    ).round(3)
    distribution.to_csv(output_dir / "outcome_distribution.csv")
    report += ["## Outcome distribution (share of runs)", "", md(distribution), ""]

    by_class = runs.pivot_table(
        index=["role", "model_alias", "complexity_class"],
        columns="condition",
        values="correct",
        aggfunc="mean",
    ).round(3)
    by_class.to_csv(output_dir / "accuracy_by_class.csv")
    report += ["## Accuracy by complexity class (run level)", "", md(by_class), ""]

    # Comparable accuracy across models with different numbers of repetitions
    # (e.g. an optional model with one repetition): repetition 1 of every model.
    repetition_counts = runs.groupby("model_alias").repetition.nunique()
    if repetition_counts.nunique() > 1:
        first_repetition = (
            runs[runs.repetition == 1]
            .pivot_table(
                index=["role", "model_alias"],
                columns="condition",
                values="correct",
                aggfunc="mean",
            )
            .round(3)
        )
        first_repetition.to_csv(output_dir / "accuracy_rep1.csv")
        report += [
            "## Accuracy in repetition 1 only (comparable across models with different numbers "
            "of repetitions; descriptive)",
            "",
            md(first_repetition),
            "",
        ]

    # 2 Stability across repetitions (only models with more than one repetition):
    # share of questions whose outcome is the same in every repetition
    repeated_models = repetition_counts[repetition_counts > 1].index
    same_outcome = (
        runs[runs.model_alias.isin(repeated_models)]
        .groupby(["role", "model_alias", "condition", "qid"])
        .outcome.nunique()
        == 1
    )
    stability = (
        same_outcome.groupby(["role", "model_alias", "condition"])
        .mean()
        .rename("share_identical_outcomes")
        .round(3)
    )
    stability.to_csv(output_dir / "stability.csv")
    report += [
        "## Stability (share of questions with the same outcome in all repetitions)",
        "",
        md(stability.to_frame()),
        "",
    ]
    single_run_models = sorted(repetition_counts[repetition_counts == 1].index)
    if single_run_models:
        report += [
            f"Models with one repetition ({', '.join(single_run_models)}): no stability measure; at question "
            "level, majority and strict both equal the single run.",
            "",
        ]

    # 3 Router (condition D): how often the semantic layer answered, and how often it fell back
    router_runs = runs[runs.condition == "D"]
    if len(router_runs):
        scope = router_runs.in_sl.map(
            {1: "in semantic layer", 0: "not in semantic layer"}
        )
        router = pd.crosstab(
            [router_runs.role, router_runs.model_alias, scope],
            router_runs.route.fillna("none"),
        )
        router.to_csv(output_dir / "router.csv")
        report += ["## Router decisions in condition D (runs)", "", md(router), ""]

    if args.level == "run":
        (output_dir / "report_run.md").write_text("\n".join(report), encoding="utf-8")
        print("descriptive run-level analysis written")
        return

    # 4 Inferential: question level, separately for primary and secondary models
    tests = model_tests(runs, args.level)
    tests.to_csv(output_dir / f"tests_{args.level}.csv", index=False)
    for role, title, note in [
        (
            "primary",
            "Primary models: confirmatory tests",
            "Exact McNemar contrasts, Holm-corrected over all contrasts of the primary models (one family). "
            "diff_pp = accuracy of the first minus the second condition, with Newcombe 95% CI.",
        ),
        (
            "secondary",
            "Secondary models: exploratory tests",
            "Same tests for the secondary models (including an optional model if it was run). p_holm is "
            "adjusted within the secondary models only and is descriptive: these results generate "
            "hypotheses, they do not test them. See the column repetitions: a model with one repetition is "
            "tested on single runs.",
        ),
    ]:
        role_tests = tests[tests.role == role] if len(tests) else tests
        report += [
            f"## {title}",
            "",
            note,
            "",
            md(role_tests.round(4), index=False),
            "",
        ]
    (output_dir / f"report_{args.level}.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    print("\n".join(report))


if __name__ == "__main__":
    main()
