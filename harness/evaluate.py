"""Execute the collected SQL on both database instances and classify each run.

Usage: uv run python -m harness.evaluate

Outcome per run:
  correct        answerable question: result matches gold on BOTH instances;
                 unanswerable question: the model abstained
  silently_wrong a result was returned, but it is wrong (on at least one
                 instance), or an unanswerable question was answered
  error          no SQL extracted, semantic-layer compile error, or SQL error
  abstention     the model declined an answerable question

Writes results/evaluated.csv with one row per run; analysis/analyze.py reads
this file. The evaluation can be repeated at any time and always re-evaluates
all runs.
"""

import csv
import json

from harness.compare import results_match
from harness.db import QueryError, run_query
from harness.metricflow import strip_logging_error
from harness.run_experiment import ROOT, load_config, load_questions

DATABASES = ("db_main", "db_perturbed")  # keys of the two instances in config paths


def gold_results(questions, config):
    """Execute the gold SQL of every answerable question on both instances.

    Uses the same time and row limits as the model queries ("execution" in
    the configuration).

    Args:
        questions (Iterable[dict]): Question rows.
        config (dict): Configuration (uses the database paths and execution).

    Returns:
        dict[str, tuple[list[tuple], list[tuple]]]: Question id -> (gold rows
        on the main instance, gold rows on the perturbed instance).
        Unanswerable questions are not included.

    Raises:
        QueryError: If a gold query fails. The evaluation then stops, which is
            why check_questions.py must report no problems before the runs.
    """
    execution = config["execution"]
    gold = {}
    for question in questions:
        if question["answerable"] == "1":
            gold[question["qid"]] = tuple(
                run_query(
                    ROOT / config["paths"][database],
                    question["gold_sql"],
                    execution["timeout_s"],
                    execution["max_rows"],
                )[1]
                for database in DATABASES
            )
    return gold


def classify(record, question, gold, config):
    """Determine the outcome of one run.

    Decision order:
    1. Abstained: "correct" for an unanswerable question, "abstention" otherwise.
    2. No SQL: "error" (the MetricFlow compile error, or "no SQL in answer").
    3. Execute on the main instance, then the perturbed instance. A failing
       query gives "error" (with the instance and message). For an unanswerable
       question, a query that runs gives "silently_wrong" (it was answered).
    4. Compare with the gold result on each instance: both match gives
       "correct"; otherwise "silently_wrong" ("main ok, perturbed wrong" if
       only the perturbed instance differs, else "wrong result").

    Args:
        record (dict): One run record from runs_<model>.jsonl.
        question (dict): The question row.
        gold (dict): Gold results from gold_results.
        config (dict): Configuration (uses execution.timeout_s, execution.max_rows,
            and the database paths).

    Returns:
        tuple[str, str | None]: The outcome and a short explanation
        (None for correct answers to answerable questions).

    Note:
        "main ok, perturbed wrong" marks queries that were correct only by
        coincidence on the main data; the second instance exists to catch them.
    """
    execution = config["execution"]
    answerable = question["answerable"] == "1"
    # 1 refusal: right for unanswerable questions, a failure otherwise
    if record.get("abstained"):
        return ("correct" if not answerable else "abstention"), None
    # 2 nothing to execute
    if not record.get("sql"):
        return "error", record.get("compile_error") or "no SQL in answer"
    # 3 and 4: execute and compare, main instance first
    # correction of 2027-01-01, see results/protocol_changes.md
    sql = strip_logging_error(record["sql"])
    matches = []
    for database in DATABASES:
        try:
            _, rows = run_query(
                ROOT / config["paths"][database],
                sql,
                execution["timeout_s"],
                execution["max_rows"],
            )
        except QueryError as exc:
            return "error", f"{database}: {exc}"
        if not answerable:
            return "silently_wrong", "answered an unanswerable question"
        gold_rows = gold[question["qid"]][DATABASES.index(database)]
        matches.append(
            results_match(
                gold_rows, rows, order_matters=question["order_matters"] == "1"
            )
        )
    if all(matches):
        return "correct", None
    return "silently_wrong", (
        "main ok, perturbed wrong" if matches[0] else "wrong result"
    )


def main():
    """Command-line entry point: classify all runs and write results/evaluated.csv.

    Reads every run file matching paths.runs. For each run id, the last record
    without api_error counts. Writes one row per run with the question
    attributes (complexity class, answerable, in_sl), model data (alias, role,
    requested and returned model, serving host), route, outcome, correct (1/0),
    explanation, tokens, and latency.
    """
    config = load_config()
    questions = {question["qid"]: question for question in load_questions(config)}
    gold = gold_results(questions.values(), config)
    runs = {}
    run_file_pattern = config["paths"]["runs"].format(model="*")
    for path in sorted(ROOT.glob(run_file_pattern)):
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if not record.get("api_error"):
                runs[record["run_id"]] = (
                    record  # the last successful record per run counts
                )
    output_path = ROOT / config["paths"]["evaluated"]
    fields = [
        "run_id",
        "qid",
        "complexity_class",
        "answerable",
        "in_sl",
        "condition",
        "model_alias",
        "role",
        "model_requested",
        "model",
        "served_by",
        "repetition",
        "route",
        "outcome",
        "correct",
        "detail",
        "input_tokens",
        "output_tokens",
        "reasoning_tokens",
        "latency_s",
    ]
    with output_path.open("w", newline="", encoding="utf-8") as file:
        # extrasaction="ignore": fields of the run record that are not listed are left out
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for record in runs.values():
            question = questions[record["qid"]]
            outcome, detail = classify(record, question, gold, config)
            # role from the current configuration; from the record if the model is no longer configured
            role = (
                config["models"]
                .get(record["model_alias"], {})
                .get("role", record.get("role", ""))
            )
            writer.writerow(
                {
                    **record,
                    "role": role,
                    "complexity_class": question["complexity_class"],
                    "answerable": question["answerable"],
                    "in_sl": question["in_sl"],
                    "outcome": outcome,
                    "correct": int(outcome == "correct"),
                    "detail": detail,
                    "route": record.get("route", ""),
                }
            )
    print(f"{len(runs)} runs evaluated -> {output_path}")


if __name__ == "__main__":
    main()
