"""Statistical analysis of results/evaluated.csv.

Usage: uv run python analysis/analyze.py [--level majority|strict|run]

Unit of analysis: the question. Per model, condition and question the three
repetitions are combined into one binary value (default: majority, i.e. at
least 2 of 3 correct; sensitivity analyses: strict = 3 of 3, run = every run
as its own observation, descriptive only).

Models have a role in config/experiment.yaml. Each role is one family for
Holm's correction:
- primary: the main model of each vendor; confirmatory accuracy tests of
  H1 to H3 and H5 (family 1);
- primary_small: the small, low-cost models; confirmatory accuracy test of
  H6a, that the condition differences also hold for such models (family 2,
  corrected separately from family 1);
- secondary: exploratory models (for example the optional GPT-6.2 Astra); the
  same tests, with a Holm adjustment that is only descriptive.

Silent errors: an exact McNemar test on "silently wrong, yes or no" for
C vs A and C vs B per model, with its own Holm family per role, so that it
does not weaken the accuracy tests: family 3 for the primary models (H4) and
family 4 for the small primary models (H6b), both confirmatory; exploratory
for the secondary models.

The tests and the two following tables use the questions inside the
semantic layer (in_sl = 1), as planned: the coverage-gap and unanswerable
questions are analysed descriptively (outcome distribution, accuracy by
class, router table).

Further question-level tables (descriptive or exploratory): accuracy and
condition differences per model with the mean of each role (does the
semantic layer help small models more?), and the cross-model comparisons
named in analysis.cross_comparisons of the configuration (can a small model
with the semantic layer reach a large model without it?).

Costs are computed from the token counts and price_usd_per_mtok in the
configuration. Writes CSV tables and report_<level>.md to results/analysis/.

Sensitivity analysis (planned in the freeze protocol): --exclude FILE repeats
everything without the listed questions (column qid; if the file has a column
alternative_reading, only the rows with 1, as in
results/ambiguity_review/posthoc_candidates.csv). The results go to
results/analysis/sensitivity/ and are descriptive: every inference label reads
"sensitivity (descriptive)", because the confirmatory tests are those on all
80 questions.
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
CONTRASTS = [("B", "A"), ("C", "B"), ("C", "A"), ("D", "C")]  # planned contrasts (first vs second)
SILENT_CONTRASTS = [("C", "A"), ("C", "B")]  # H4: does C produce fewer silently wrong answers?
ROLE_ORDER = {"primary": 0, "primary_small": 1, "secondary": 2}  # order of the roles in all tables
# what the tests of each role are used for; any other role is exploratory
INFERENCE = {"primary": "confirmatory (H1-H3, H5)", "primary_small": "confirmatory (H6a)", "secondary": "exploratory"}
# the silent-error tests: family 3 (H4) for the primary models, family 4 (H6b) for the small primary models
SILENT_INFERENCE = {"primary": "confirmatory (H4)", "primary_small": "confirmatory (H6b)"}


def sort_by_role(column):
    """Sort key for DataFrame.sort_values: roles in ROLE_ORDER, other columns as they are."""
    return column.map(ROLE_ORDER).fillna(len(ROLE_ORDER)) if column.name == "role" else column


def paired_counts(first_correct, second_correct):
    """Count the four cells of the 2x2 table of two paired series of 0/1 outcomes.

    Args:
        first_correct (pandas.Series): 1 = correct, 0 = not correct, one value per question.
        second_correct (pandas.Series): The same questions under the second condition.

    Returns:
        tuple[int, int, int, int]: (both correct, only the first correct,
        only the second correct, neither correct).
    """
    both_correct = int(((first_correct == 1) & (second_correct == 1)).sum())
    only_first = int(((first_correct == 1) & (second_correct == 0)).sum())
    only_second = int(((first_correct == 0) & (second_correct == 1)).sum())
    neither = int(((first_correct == 0) & (second_correct == 0)).sum())
    return both_correct, only_first, only_second, neither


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
    p1, p2 = (a + b) / n, (a + c) / n  # accuracy under the first and the second condition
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
    delta = math.sqrt(max((p1 - lower1) ** 2 - 2 * phi * (p1 - lower1) * (upper2 - p2) + (upper2 - p2) ** 2, 0))
    epsilon = math.sqrt(max((upper1 - p1) ** 2 - 2 * phi * (upper1 - p1) * (p2 - lower2) + (p2 - lower2) ** 2, 0))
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


def silent_error_level(runs, level):
    """Combine the repetitions into one "silently wrong" value per model, condition and question.

    Args:
        runs (pandas.DataFrame): Rows of evaluated.csv.
        level (str): "majority" (silently wrong in at least half of the
            repetitions) or "strict" (silently wrong in at least one
            repetition: the cautious reading for an error, as "all
            repetitions correct" is for correctness).

    Returns:
        pandas.DataFrame: Index (model_alias, qid), one column per condition,
        values 1 (silently wrong) or 0.

    Raises:
        ValueError: For any other level.
    """
    silently_wrong = (runs["outcome"] == "silently_wrong").astype(int)
    by_question = silently_wrong.groupby([runs["model_alias"], runs["condition"], runs["qid"]])
    if level == "majority":
        combined = (by_question.mean() >= 0.5).astype(int)
    elif level == "strict":
        combined = (by_question.max() == 1).astype(int)
    else:
        raise ValueError(level)
    return combined.unstack("condition")


def load_config():
    """Read config/experiment.yaml.

    Returns:
        dict: The whole configuration (models, analysis settings, ...).
    """
    return yaml.safe_load((ROOT / "config/experiment.yaml").read_text(encoding="utf-8"))


def load_models():
    """Read the model entries from config/experiment.yaml.

    Returns:
        dict: Model alias -> entry (provider, model, role, prices, ...).
    """
    return load_config()["models"]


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
        wide = question_level(model_runs, level).loc[alias].dropna(axis=1, how="all").dropna()
        conditions = [condition for condition in "ABCD" if condition in wide.columns]
        if len(conditions) >= 3:
            q_test = cochrans_q(wide[conditions].values)
            tests.append({"role": role, "model": alias, "repetitions": repetition_count,
                          "test": f"Cochran's Q ({','.join(conditions)})",
                          "n_questions": len(wide), "statistic": q_test.statistic, "p_raw": q_test.pvalue})
        for first, second in CONTRASTS:
            if first not in wide or second not in wide:
                continue
            # 2x2 table of the paired answers
            both_correct, only_first, only_second, neither = paired_counts(wide[first], wide[second])
            mcnemar_test = mcnemar([[both_correct, only_first], [only_second, neither]], exact=True)
            difference, lower, upper = newcombe_paired(both_correct, only_first, only_second, neither)
            tests.append({"role": role, "model": alias, "repetitions": repetition_count,
                          "test": f"McNemar {first} vs {second}",
                          "n_questions": len(wide), "a_both": both_correct, "b_only_first": only_first,
                          "c_only_second": only_second, "d_neither": neither, "diff_pp": 100 * difference,
                          "ci_low_pp": 100 * lower, "ci_high_pp": 100 * upper,
                          "statistic": mcnemar_test.statistic, "p_raw": mcnemar_test.pvalue})
    results = pd.DataFrame(tests)
    if results.empty:
        return results
    results["p_holm"] = float("nan")
    for role in results["role"].unique():  # one Holm family per role; Cochran's Q is not adjusted
        family = results.test.str.startswith("McNemar") & (results.role == role)
        if family.any():
            results.loc[family, "p_holm"] = multipletests(results.loc[family, "p_raw"], method="holm")[1]
    results["inference"] = results["role"].map(INFERENCE).fillna("exploratory")
    return results.sort_values(["role", "model"], key=sort_by_role)


def silent_error_tests(runs, level):
    """Test H4 per model: does condition C produce fewer silently wrong answers than A and B?

    For each model, the exact McNemar test on "silently wrong, yes or no" for
    C vs A and C vs B (question level), with the Newcombe interval of the
    difference in the share of silently wrong answers. Holm's correction is
    applied separately for each role: family 3 for the primary models
    (confirmatory, H4), family 4 for the small primary models (confirmatory,
    H6b); descriptive for the secondary models.

    Args:
        runs (pandas.DataFrame): Rows of evaluated.csv (without mock models).
        level (str): "majority" or "strict" (see silent_error_level).

    Returns:
        pandas.DataFrame: One row per test with role, model, repetitions,
        test, n_questions, the four cells (1 = silently wrong: a both,
        b only the first condition, c only the second, d neither), rate_first
        and rate_second (shares of silently wrong answers), diff_pp (first
        minus second; negative = fewer silent errors under the first
        condition) with interval, statistic, p_raw, p_holm, and inference.
        Empty if no test could be run.
    """
    tests = []
    for alias, model_runs in runs.groupby("model_alias"):
        role = model_runs["role"].iloc[0]
        wide = silent_error_level(model_runs, level).loc[alias].dropna(axis=1, how="all").dropna()
        for first, second in SILENT_CONTRASTS:
            if first not in wide or second not in wide:
                continue
            # 2x2 table; here 1 means "silently wrong"
            both, only_first, only_second, neither = paired_counts(wide[first], wide[second])
            mcnemar_test = mcnemar([[both, only_first], [only_second, neither]], exact=True)
            difference, lower, upper = newcombe_paired(both, only_first, only_second, neither)
            tests.append({"role": role, "model": alias, "repetitions": int(model_runs["repetition"].nunique()),
                          "test": f"McNemar silently wrong {first} vs {second}", "n_questions": len(wide),
                          "a_both": both, "b_only_first": only_first, "c_only_second": only_second,
                          "d_neither": neither, "rate_first": wide[first].mean(), "rate_second": wide[second].mean(),
                          "diff_pp": 100 * difference, "ci_low_pp": 100 * lower, "ci_high_pp": 100 * upper,
                          "statistic": mcnemar_test.statistic, "p_raw": mcnemar_test.pvalue})
    results = pd.DataFrame(tests)
    if results.empty:
        return results
    results["p_holm"] = float("nan")
    for role in results["role"].unique():  # one Holm family per role, separate from the accuracy tests
        family = results.role == role
        results.loc[family, "p_holm"] = multipletests(results.loc[family, "p_raw"], method="holm")[1]
    results["inference"] = results["role"].map(SILENT_INFERENCE).fillna("exploratory")
    return results.sort_values(["role", "model"], key=sort_by_role)


def condition_effects(runs, level):
    """Accuracy per condition and the planned differences, per model and as the mean of each role.

    Descriptive answer to the question whether the semantic layer helps the
    small models more than the large ones: compare the differences of the
    role means (for example C-A of primary_small against C-A of primary).
    The intervals of the single-model differences are in the test table.

    Args:
        runs (pandas.DataFrame): Rows of evaluated.csv (without mock models).
        level (str): "majority" or "strict" (see question_level).

    Returns:
        pandas.DataFrame: One row per model and one "(mean of role)" row per
        role: accuracy under A to D (share of questions) and the differences
        B-A, C-B, C-A, D-C in percentage points. Each model weighs the same in
        a role mean. Empty if there are no runs.
    """
    rows = []
    for alias, model_runs in runs.groupby("model_alias"):
        wide = question_level(model_runs, level).loc[alias].dropna(axis=1, how="all").dropna()
        row = {"role": model_runs["role"].iloc[0], "model": alias, "n_questions": len(wide)}
        for condition in "ABCD":
            if condition in wide:
                row[f"accuracy_{condition}"] = wide[condition].mean()
        for first, second in CONTRASTS:
            if first in wide and second in wide:
                row[f"diff_{first}-{second}_pp"] = 100 * (wide[first].mean() - wide[second].mean())
        rows.append(row)
    table = pd.DataFrame(rows)
    if table.empty:
        return table
    means = table.drop(columns=["model", "n_questions"]).groupby("role").mean().reset_index()
    means["model"] = "(mean of role)"
    table = pd.concat([table, means], ignore_index=True)
    table["is_mean"] = table["model"] == "(mean of role)"  # the mean row comes after the models of its role
    table = table.sort_values(["role", "is_mean", "model"], key=sort_by_role).drop(columns="is_mean")
    return table[["role", "model", "n_questions"] + [column for column in table.columns
                                                      if column not in ("role", "model", "n_questions")]]


def cross_comparisons(runs, level, pairs):
    """Compare two model-condition pairs on the same questions (exploratory).

    Example: Haiku under condition C against Opus under condition A answers
    the practical question whether a small model with the semantic layer
    reaches a large model without it. The test is the exact McNemar test on
    the questions both runs answered; the difference has a Newcombe interval.

    Args:
        runs (pandas.DataFrame): Rows of evaluated.csv (without mock models).
        level (str): "majority" or "strict" (see question_level).
        pairs (list[list[str]]): Entries [model, condition, model, condition]
            from analysis.cross_comparisons in the configuration.

    Returns:
        pandas.DataFrame: One row per comparison whose models and conditions
        are in the data: counts, difference in percentage points with
        interval, statistic, p_raw, and p_holm (adjusted over these
        comparisons; descriptive only). Comparisons without data are skipped.
    """
    rows = []
    for first_model, first_condition, second_model, second_condition in pairs:
        if first_model not in set(runs.model_alias) or second_model not in set(runs.model_alias):
            continue
        first = question_level(runs[runs.model_alias == first_model], level).loc[first_model]
        second = question_level(runs[runs.model_alias == second_model], level).loc[second_model]
        if first_condition not in first or second_condition not in second:
            continue
        # keep only questions with a result in both model-condition pairs
        paired = pd.concat([first[first_condition], second[second_condition]], axis=1,
                           keys=["first", "second"]).dropna()
        both_correct, only_first, only_second, neither = paired_counts(paired["first"], paired["second"])
        mcnemar_test = mcnemar([[both_correct, only_first], [only_second, neither]], exact=True)
        difference, lower, upper = newcombe_paired(both_correct, only_first, only_second, neither)
        rows.append({"comparison": f"{first_model} {first_condition} vs {second_model} {second_condition}",
                     "n_questions": len(paired), "accuracy_first": paired["first"].mean(),
                     "accuracy_second": paired["second"].mean(), "a_both": both_correct,
                     "b_only_first": only_first, "c_only_second": only_second, "d_neither": neither,
                     "diff_pp": 100 * difference, "ci_low_pp": 100 * lower, "ci_high_pp": 100 * upper,
                     "statistic": mcnemar_test.statistic, "p_raw": mcnemar_test.pvalue})
    table = pd.DataFrame(rows)
    if not table.empty:
        table["p_holm"] = multipletests(table["p_raw"], method="holm")[1]
    return table


def main():
    """Command-line entry point: write the tables and the report for the chosen level.

    Options:
        --level: "majority" (default), "strict", or "run" (descriptive only,
            no tests).
        --input: Evaluated runs. Defaults to results/evaluated.csv.
        --exclude: CSV with the questions to leave out (sensitivity analysis;
            see the module docstring). Output then goes to
            results/analysis/sensitivity/.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--level", default="majority", choices=["majority", "strict", "run"])
    parser.add_argument("--input", default=str(ROOT / "results/evaluated.csv"))
    parser.add_argument("--exclude", default=None,
                        help="CSV of questions to leave out (sensitivity analysis, descriptive)")
    args = parser.parse_args()
    output_dir = ROOT / "results/analysis"
    excluded_qids = []
    if args.exclude:
        exclusions = pd.read_csv(args.exclude, dtype=str)
        if "alternative_reading" in exclusions:
            exclusions = exclusions[exclusions.alternative_reading.str.strip() == "1"]
        excluded_qids = sorted(exclusions.qid.dropna().unique())
        output_dir = output_dir / "sensitivity"
        # nothing in a sensitivity analysis is confirmatory
        for labels in (INFERENCE, SILENT_INFERENCE):
            for role in labels:
                labels[role] = "sensitivity (descriptive)"
    output_dir.mkdir(parents=True, exist_ok=True)
    config = load_config()
    models = config["models"]
    runs = pd.read_csv(args.input)
    if excluded_qids:
        runs = runs[~runs.qid.isin(excluded_qids)].copy()
    mock_aliases = [alias for alias, model in models.items() if model.get("provider") == "mock"]
    # smoke-test runs never enter the real analysis (unless only mock runs exist)
    if (~runs.model_alias.isin(mock_aliases)).any():
        runs = runs[~runs.model_alias.isin(mock_aliases)].copy()
    if "role" not in runs or runs["role"].isna().any():
        runs["role"] = runs["model_alias"].map(lambda alias: models.get(alias, {}).get("role", "secondary"))
    # cost per run = tokens / 1 million x list price per million tokens
    prices = {alias: model.get("price_usd_per_mtok", {"input": 0, "output": 0}) for alias, model in models.items()}
    runs["cost_usd"] = [(run.input_tokens or 0) / 1e6 * prices.get(run.model_alias, {}).get("input", 0)
                        + (run.output_tokens or 0) / 1e6 * prices.get(run.model_alias, {}).get("output", 0)
                        for run in runs.fillna({"input_tokens": 0, "output_tokens": 0}).itertuples()]
    report = [f"# Analysis report (level: {args.level})", "",
              "Primary models: confirmatory accuracy tests of H1 to H3 and H5 (family 1) and silent-error tests "
              "of H4 (family 3). Small primary models: confirmatory accuracy test of H6a (family 2) and silent-error test of H6b (family 4). Secondary models: "
              "exploratory analysis.", ""]
    if args.exclude:
        report[0] += " - SENSITIVITY ANALYSIS"
        report += [f"Sensitivity analysis (descriptive): {len(excluded_qids)} questions left out because a second "
                   f"reading explains their wrong answers: {', '.join(excluded_qids) or 'none'}. Compare with the "
                   "confirmatory results in results/analysis/.", ""]

    # 1 Descriptive: run-level accuracy with Wilson CI, tokens, latency, cost
    rows = []
    for (role, alias, condition), group in runs.groupby(["role", "model_alias", "condition"]):
        correct_count, run_count = int(group.correct.sum()), len(group)
        lower, upper = proportion_confint(correct_count, run_count, method="wilson")
        rows.append({"role": role, "model": alias, "condition": condition,
                     "repetitions": int(group.repetition.nunique()),
                     "runs": run_count, "correct": correct_count,
                     "accuracy": correct_count / run_count, "ci_low": lower, "ci_high": upper,
                     "mean_input_tokens": group.input_tokens.mean(), "mean_output_tokens": group.output_tokens.mean(),
                     "mean_latency_s": group.latency_s.mean(), "cost_usd": group.cost_usd.sum()})
    accuracy = pd.DataFrame(rows).sort_values(["role", "model", "condition"], key=sort_by_role)
    accuracy.to_csv(output_dir / "accuracy_runs.csv", index=False)
    report += ["## Run-level accuracy (Wilson 95% CI), tokens, latency, cost", "",
               md(accuracy.round(3), index=False), ""]

    cost = runs.groupby(["role", "model_alias"]).agg(runs=("run_id", "count"), cost_usd=("cost_usd", "sum"),
                                                      mean_cost_per_run=("cost_usd", "mean")).round(4)
    cost.to_csv(output_dir / "cost.csv")
    report += ["## Cost per model (list prices from the configuration)", "", md(cost), ""]

    # Model identity: the returned id should start with the requested id (dated snapshots
    # and Ollama digests are fine); anything else points to rerouting or a wrong model id.
    # served_by lists the hosts that answered (OpenRouter); more than one host means
    # the routing was not fixed.
    if "model" in runs:
        id_ok = [str(returned).startswith(str(requested))
                 for returned, requested in zip(runs["model"], runs["model_requested"])]
        identity = runs.assign(id_ok=id_ok).groupby(["role", "model_alias"]).agg(
            returned_ids=("model", lambda ids: ", ".join(sorted(map(str, ids.dropna().unique())))),
            runs_with_other_id=("id_ok", lambda ok: int((~ok).sum())))
        if "served_by" in runs:  # host that answered, reported by routing services (OpenRouter)
            identity["served_by"] = runs.groupby(["role", "model_alias"]).served_by.agg(
                lambda hosts: ", ".join(f"{host} ({count})" for host, count in hosts.dropna().value_counts().items()))
        identity.to_csv(output_dir / "model_ids.csv")
        report += ["## Returned model identifiers", "", md(identity), ""]

    distribution = pd.crosstab([runs.role, runs.model_alias, runs.condition], runs.outcome,
                               normalize="index").round(3)
    distribution.to_csv(output_dir / "outcome_distribution.csv")
    report += ["## Outcome distribution (share of runs)", "", md(distribution), ""]

    by_class = runs.pivot_table(index=["role", "model_alias", "complexity_class"], columns="condition",
                                values="correct", aggfunc="mean").round(3)
    by_class.to_csv(output_dir / "accuracy_by_class.csv")
    report += ["## Accuracy by complexity class (run level)", "", md(by_class), ""]

    # Comparable accuracy across models with different numbers of repetitions
    # (e.g. an optional model with one repetition): repetition 1 of every model.
    repetition_counts = runs.groupby("model_alias").repetition.nunique()
    if repetition_counts.nunique() > 1:
        first_repetition = runs[runs.repetition == 1].pivot_table(
            index=["role", "model_alias"], columns="condition", values="correct", aggfunc="mean").round(3)
        first_repetition.to_csv(output_dir / "accuracy_rep1.csv")
        report += ["## Accuracy in repetition 1 only (comparable across models with different numbers "
                   "of repetitions; descriptive)", "", md(first_repetition), ""]

    # 2 Stability across repetitions (only models with more than one repetition):
    # share of questions whose outcome is the same in every repetition
    repeated_models = repetition_counts[repetition_counts > 1].index
    same_outcome = runs[runs.model_alias.isin(repeated_models)].groupby(
        ["role", "model_alias", "condition", "qid"]).outcome.nunique() == 1
    stability = same_outcome.groupby(["role", "model_alias", "condition"]).mean() \
        .rename("share_identical_outcomes").round(3)
    stability.to_csv(output_dir / "stability.csv")
    report += ["## Stability (share of questions with the same outcome in all repetitions)", "",
               md(stability.to_frame()), ""]
    single_run_models = sorted(repetition_counts[repetition_counts == 1].index)
    if single_run_models:
        report += [f"Models with one repetition ({', '.join(single_run_models)}): no stability measure; at question "
                   "level, majority and strict both equal the single run.", ""]

    # 3 Router (condition D): how often the semantic layer answered, and how often it fell back
    router_runs = runs[runs.condition == "D"]
    if len(router_runs):
        scope = router_runs.in_sl.map({1: "in semantic layer", 0: "not in semantic layer"})
        router = pd.crosstab([router_runs.role, router_runs.model_alias, scope], router_runs.route.fillna("none"))
        router.to_csv(output_dir / "router.csv")
        report += ["## Router decisions in condition D (runs)", "", md(router), ""]

    if args.level == "run":
        (output_dir / "report_run.md").write_text("\n".join(report), encoding="utf-8")
        print("descriptive run-level analysis written")
        return

    # 4 Inferential: question level, one Holm family per role. As planned, the tests use the
    # questions inside the semantic layer only; the 10 others are analysed descriptively above.
    in_scope = runs[runs.in_sl == 1]
    report += [f"Tests and the following tables: the {in_scope.qid.nunique()} questions inside the semantic "
               "layer (in_sl = 1); coverage-gap and unanswerable questions are described above.", ""]
    tests = model_tests(in_scope, args.level)
    tests.to_csv(output_dir / f"tests_{args.level}.csv", index=False)
    for role, title, note in [
            ("primary", "Family 1, primary models: confirmatory accuracy tests of H1 to H3 and H5",
             "Exact McNemar contrasts, Holm-corrected over all contrasts of the primary models (one family). "
             "diff_pp = accuracy of the first minus the second condition, with Newcombe 95% CI."),
            ("primary_small", "Family 2, small primary models: confirmatory accuracy test of H6a",
             "The same contrasts for the small, low-cost models, Holm-corrected within this family only "
             "(separately from family 1). They show whether the condition differences also hold for such "
             "models; whether they are larger than for the primary models is answered descriptively below."),
            ("secondary", "Secondary models: exploratory tests",
             "Same tests for the secondary models (including an optional model if it was run). p_holm is "
             "adjusted within the secondary models only and is descriptive: these results generate "
             "hypotheses, they do not test them. See the column repetitions: a model with one repetition is "
             "tested on single runs.")]:
        role_tests = tests[tests.role == role] if len(tests) else tests
        names = ", ".join(sorted(role_tests.model.unique())) if len(role_tests) else "none"
        report += [f"## {title}", "", f"Models: {names}. {note}", "", md(role_tests.round(4), index=False), ""]

    # 4b Silent errors (H4): McNemar on "silently wrong, yes or no", own Holm family per role
    silent = silent_error_tests(in_scope, args.level)
    silent.to_csv(output_dir / f"silent_errors_{args.level}.csv", index=False)
    rule = ("in at least half of the repetitions" if args.level == "majority"
            else "in at least one repetition")
    report += ["## Families 3 and 4, silent errors: confirmatory tests of H4 (primary models) and H6b "
               "(small primary models)", "",
               f"A question counts as silently wrong for a model and condition if it was silently wrong {rule}. "
               "Exact McNemar tests for C vs A and C vs B on this yes/no value; the cells count questions "
               "(1 = silently wrong). rate_first and rate_second are the shares of silently wrong answers; "
               "diff_pp < 0 means fewer silent errors under the first condition, as H4 and H6b predict. "
               "Holm-corrected per role, separately from the accuracy tests: family 3 for the primary models "
               "(H4), family 4 for the small primary models (H6b); descriptive for the secondary models.", "",
               md(silent.round(4), index=False), ""]

    # 5 Descriptive: condition effects per model and role mean (do small models gain more?)
    effects = condition_effects(in_scope, args.level)
    effects.to_csv(output_dir / f"effects_by_model_{args.level}.csv", index=False)
    report += ["## Condition effects by model and role (question level, descriptive)", "",
               "Accuracy per condition and the differences in percentage points. The rows \"(mean of role)\" "
               "average the models of a role with equal weight; comparing them (for example diff_C-A_pp of "
               "primary_small against primary) shows whether the semantic layer helps the small models more. "
               "No test: the intervals per model are in the test tables above.", "",
               md(effects.round(3), index=False), ""]

    # 6 Exploratory: planned comparisons across models (small model with layer vs large model without)
    pairs = (config.get("analysis") or {}).get("cross_comparisons") or []
    cross = cross_comparisons(in_scope, args.level, pairs)
    cross.to_csv(output_dir / f"cross_comparisons_{args.level}.csv", index=False)
    report += ["## Planned comparisons across models (exploratory)", "",
               "Pairs from analysis.cross_comparisons in the configuration, compared on the same questions "
               "with the exact McNemar test. diff_pp = accuracy of the first minus the second pair. p_holm is "
               "adjusted over these comparisons and is descriptive.", "",
               md(cross.round(4), index=False), ""]
    (output_dir / f"report_{args.level}.md").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
