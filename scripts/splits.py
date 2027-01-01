"""Exploratory splits: accuracy per condition by properties of the questions.

Usage: uv run python analysis/splits.py [--level majority|strict]

Planned in the freeze protocol (Section 7.5) and descriptive only: no tests.
The 80 questions inside the semantic layer are divided in three ways:
- question_origin: who wrote the question (ai_candidate, ai_adapted, own).
  Questions drafted by an AI model may favour models of the same family;
- wording: the question uses the business term (label) or a paraphrase.
  Business terms may favour condition C, because they match the metric names;
- revenue_term: the answer needs the definition of "revenue", because the
  question names it or a ratio built on it (yes), or not (no). Questions that
  say "paid" describe the amount in plain words and count as "no".

The accuracy per question and the differences between the conditions are
computed exactly as in analyze.py (condition_effects). Reads
results/evaluated.csv and questions/questions.csv; writes splits_<level>.csv
and report_splits_<level>.md to results/analysis/.
"""

import argparse
import re

import pandas as pd
from analyze import ROOT, condition_effects, load_config, md

# column of the revenue definition; "paid" (or "pay") names the amount without the term "revenue"
REVENUE_COLUMN = "ss_net_paid"
PLAIN_WORDS = re.compile(r"\b(paid|pay)\b", re.IGNORECASE)
SPLITS = ["question_origin", "wording", "revenue_term"]


def needs_revenue_term(question):
    """Tell whether a question can only be answered with the definition of "revenue".

    Args:
        question (pandas.Series): One row of questions.csv.

    Returns:
        str: "yes" if the gold SQL uses the revenue column and the question
        does not describe the amount as "paid", otherwise "no".
    """
    uses_column = REVENUE_COLUMN in str(question["gold_sql"])
    return (
        "yes" if uses_column and not PLAIN_WORDS.search(question["question"]) else "no"
    )


def main():
    """Command-line entry point: write the split tables for the chosen level."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--level", default="majority", choices=["majority", "strict"])
    args = parser.parse_args()
    config = load_config()
    questions = pd.read_csv(ROOT / config["paths"]["questions"], encoding="utf-8-sig")
    questions["revenue_term"] = questions.apply(needs_revenue_term, axis=1)
    runs = pd.read_csv(ROOT / config["paths"]["evaluated"])
    # as in analyze.py: smoke-test runs only count if nothing else exists, and only in-scope questions
    mock_aliases = [
        alias
        for alias, model in config["models"].items()
        if model.get("provider") == "mock"
    ]
    if (~runs.model_alias.isin(mock_aliases)).any():
        runs = runs[~runs.model_alias.isin(mock_aliases)]
    runs = runs[runs.in_sl == 1].merge(
        questions[["qid"] + SPLITS], on="qid", how="left", validate="many_to_one"
    )

    tables = []
    for split in SPLITS:
        for group, group_runs in runs.groupby(split):
            effects = condition_effects(group_runs, args.level)
            # the rows "(mean of role)" have no number of questions of their own
            effects["n_questions"] = group_runs.qid.nunique()
            effects.insert(0, "group", group)
            effects.insert(0, "split", split)
            tables.append(effects)
    result = pd.concat(tables, ignore_index=True)
    output_dir = ROOT / "results/analysis"
    output_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_dir / f"splits_{args.level}.csv", index=False)
    report = [
        f"# Splits by properties of the questions (level: {args.level})",
        "",
        "Descriptive, no tests. Accuracy = share of the in-scope questions of the group; diff = difference "
        "in percentage points. The groups are small and contain different questions, so a difference between "
        "two groups can also come from their difficulty. Compare the differences between the conditions "
        "(for example diff_C-B_pp), not the accuracies.",
        "",
    ]
    for split in SPLITS:
        report += [
            f"## {split}",
            "",
            md(
                result[result.split == split].drop(columns="split").round(3),
                index=False,
            ),
            "",
        ]
    (output_dir / f"report_splits_{args.level}.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    print("\n".join(report))


if __name__ == "__main__":
    main()
