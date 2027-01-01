"""Draw the random sample for the manual audit and compute the agreement afterwards.

Usage:
  uv run python scripts/audit.py draw       # after harness.evaluate, when all runs are complete
  uv run python scripts/audit.py sheet      # write only the sheet again; audit.csv stays as it is
  uv run python scripts/audit.py summary    # after filling in results/audit.csv

The rule is fixed in the freeze protocol (Section 6): per group of models and
automatic outcome, a fixed number of runs is drawn at random with the seed of
config/experiment.yaml: 15 per outcome for the primary models, 6 for the small
primary models, 2 for the secondary model. If an outcome occurs less often, all
its runs are taken.

draw writes two files:
- results/audit.csv: one row per run, to be filled in (manual_outcome, comment);
- results/audit_sheet.md: for every run the question, the answer of the model,
  the reference request for the semantic layer (if the question has one), the
  reference SQL, and both results on both databases.
The automatic outcome is not shown in either file and the runs are in random
order, so that the judgement is made independently of the script.

summary compares the manual with the automatic outcomes and writes
results/audit_result.csv (every run) and results/audit_summary.md (agreement).
"""

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

# make the harness package importable when the script is run directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness.compare import _norm  # noqa: E402
from harness.db import QueryError, run_query  # noqa: E402
from harness.metricflow import strip_logging_error  # noqa: E402
from harness.run_experiment import ROOT, load_config, load_questions, run_file  # noqa: E402

# runs per outcome for each group of models (freeze protocol, Section 6)
RUNS_PER_OUTCOME = {"primary": 15, "primary_small": 6, "secondary": 2}
OUTCOMES = ["correct", "silently_wrong", "error", "abstention"]
DATABASES = {"db_main": "main database", "db_perturbed": "perturbed database"}
AUDIT_PATH = ROOT / "results/audit.csv"
SHEET_PATH = ROOT / "results/audit_sheet.md"
RESULT_PATH = ROOT / "results/audit_result.csv"
SUMMARY_PATH = ROOT / "results/audit_summary.md"
# order of the fields of a request, so that the model's and the reference request can be compared line by line
REQUEST_FIELDS = [
    "metrics",
    "group_by",
    "where",
    "order_by",
    "limit",
    "start_time",
    "end_time",
]
MAX_ROWS = 50  # rows shown per result
MAX_TEXT = 2000  # characters shown of an answer without SQL


def read_table(path):
    """Read a CSV file into a list of dicts, also if Excel saved it (semicolons, other encoding)."""
    content = path.read_bytes()
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:  # Excel with German settings saves in Windows-1252
        text = content.decode("cp1252")
    header = text.split("\n", 1)[0]
    delimiter = ";" if header.count(";") > header.count(",") else ","
    return list(csv.DictReader(text.splitlines(keepends=True), delimiter=delimiter))


def write_table(path, rows, fields):
    """Write rows with semicolons and a UTF-8 mark, so that Excel with German settings shows columns."""
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file, fieldnames=fields, delimiter=";", extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)


def evaluated_runs(config):
    """Read results/evaluated.csv without the mock models."""
    path = ROOT / config["paths"]["evaluated"]
    if not path.exists():
        raise SystemExit(
            f"{path.name} not found: run 'uv run python -m harness.evaluate' first"
        )
    mock_aliases = {
        alias
        for alias, model in config["models"].items()
        if model["provider"] == "mock"
    }
    return [run for run in read_table(path) if run["model_alias"] not in mock_aliases]


def planned_runs(config, question_count):
    """Number of planned runs over all real models."""
    return sum(
        question_count
        * len(config["conditions"])
        * model.get("repetitions", config["repetitions"])
        for model in config["models"].values()
        if model["provider"] != "mock"
    )


def draw_sample(runs, seed):
    """Draw the runs of the audit.

    Args:
        runs (list[dict]): Rows of evaluated.csv.
        seed (int): Seed of the random generator.

    Returns:
        list[dict]: The drawn runs in random order. The same runs and the same
        seed always give the same sample, because the runs of each stratum are
        sorted by run_id before drawing.
    """
    generator = random.Random(seed)
    sample = []
    for role, wanted in RUNS_PER_OUTCOME.items():
        for outcome in OUTCOMES:
            stratum = sorted(
                (
                    run
                    for run in runs
                    if run["role"] == role and run["outcome"] == outcome
                ),
                key=lambda run: run["run_id"],
            )
            drawn = generator.sample(stratum, min(wanted, len(stratum)))
            sample += drawn
    generator.shuffle(sample)  # no hint at the outcome from the position
    return sample


def load_records(config, aliases):
    """Read the run records of the given models: run_id -> last successful record, as in evaluate.py."""
    records = {}
    for alias in aliases:
        for line in run_file(config, alias).read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if not record.get("api_error"):
                records[record["run_id"]] = record
    return records


def sort_key(row):
    """Sort key for display: first the labels, then the numbers, so that equal rows stand in the same place.

    The labels are ordered by length, not by column, because the model may return
    its columns in another order than the reference.
    """
    values = [_norm(value) for value in row]
    labels = sorted(
        (str(value) for value in values if not isinstance(value, float)),
        key=lambda label: (-len(label), label),
    )
    return labels, sorted(value for value in values if isinstance(value, float))


def result_text(database, sql, config, sort_rows):
    """Execute a query and return its result as a text table (or the error message).

    Args:
        database (str): Key of the database in the configuration paths.
        sql (str): The query.
        config (dict): Configuration (paths and execution limits).
        sort_rows (bool): Sort the rows for display (if the order does not count).

    Returns:
        list[str]: Lines of text.
    """
    execution = config["execution"]
    try:
        columns, rows = run_query(
            ROOT / config["paths"][database],
            sql,
            execution["timeout_s"],
            execution["max_rows"],
        )
    except QueryError as error:
        return [f"SQL error: {error}"]
    if sort_rows:
        rows = sorted(rows, key=sort_key)
    cells = [[str(name) for name in columns]] + [
        ["<empty>" if value is None else str(value) for value in row]
        for row in rows[:MAX_ROWS]
    ]
    widths = [
        max(len(line[position]) for line in cells) for position in range(len(columns))
    ]
    lines = [
        " | ".join(cell.ljust(width) for cell, width in zip(line, widths)).rstrip()
        for line in cells
    ]
    lines.insert(1, "-+-".join("-" * width for width in widths))
    if len(rows) > MAX_ROWS:
        lines.append(f"... {len(rows) - MAX_ROWS} more rows")
    return [f"{len(rows)} row(s)"] + lines


def request_text(request):
    """Write a semantic-layer request as JSON with the fields in a fixed order (see REQUEST_FIELDS)."""
    fields = [field for field in REQUEST_FIELDS if field in request]
    fields += [
        field for field in request if field not in REQUEST_FIELDS
    ]  # for example cannot_answer
    return "\n".join(
        ["{"]
        + [
            f"  {json.dumps(field)}: {json.dumps(request[field], ensure_ascii=False)}"
            + ("," if field != fields[-1] else "")
            for field in fields
        ]
        + ["}"]
    )


def sheet_entry(number, total, record, question, config):
    """Describe one run for the audit sheet, without its automatic outcome."""
    order_counts = question["order_matters"] == "1"
    lines = [
        f"## {number} of {total}: `{record['run_id']}`",
        "",
        f"**Question:** {question['question']}",
        "",
        f"- Answerable from the data: {'yes' if question['answerable'] == '1' else 'no, a refusal is correct'}",
        f"- Order of the rows counts: {'yes' if order_counts else 'no'}",
    ]
    if record.get("route") == "fallback_sql":
        lines.append("- Condition D used the fallback (SQL written by the model)")
    lines.append("")
    if record.get("request"):
        lines += [
            "**Request of the model:**",
            "",
            "```json",
            request_text(record["request"]),
            "```",
            "",
        ]
    elif record.get("sql"):
        lines += ["**SQL of the model:**", "", "```sql", record["sql"], "```", ""]
    if not record.get("sql") and not record.get("request"):
        lines += [
            "**Answer of the model (no SQL to execute):**",
            "",
            "````",
            (record.get("text") or "")[:MAX_TEXT],
            "````",
            "",
        ]
    if not record.get("sql") and record.get("compile_error"):
        lines += [f"**No SQL, compile error:** {record['compile_error']}", ""]
    if question["sl_request"]:
        lines += [
            "**Reference request (semantic layer):**",
            "",
            "```json",
            request_text(json.loads(question["sl_request"])),
            "```",
            "",
        ]
    elif question["answerable"] == "1":
        lines += [
            "**Reference request (semantic layer):** none, the question is outside the semantic layer",
            "",
        ]
    if question["answerable"] == "1":
        lines += ["**Reference SQL:**", "", "```sql", question["gold_sql"], "```", ""]
    for database, name in DATABASES.items():
        if not record.get("sql"):
            continue
        lines += [
            f"**Results on the {name}**"
            + ("" if order_counts else " (sorted for display)"),
            "",
            "```",
        ]
        if question["answerable"] == "1":
            lines += (
                ["REFERENCE: "]
                + result_text(database, question["gold_sql"], config, not order_counts)
                + [""]
            )
        model_sql = strip_logging_error(
            record["sql"]
        )  # correction of 2027-01-01, see results/protocol_changes.md
        lines += (
            ["MODEL: "]
            + result_text(database, model_sql, config, not order_counts)
            + ["```", ""]
        )
    return lines


def write_sheet(run_ids, questions, config):
    """Write the audit sheet.

    Args:
        run_ids (list[tuple[str, str]]): (number, run_id) of the drawn runs, in the order of audit.csv.
        questions (dict): Question id -> row of questions.csv.
        config (dict): Configuration.
    """
    # a run_id is "qid|condition|alias|repetition"
    records = load_records(
        config, sorted({run_id.split("|")[2] for _, run_id in run_ids})
    )
    if any(run_id not in records for _, run_id in run_ids):
        raise SystemExit(
            "the sample and the run files do not match: run 'uv run python -m harness.evaluate' again"
        )
    sheet = [
        "# Audit sheet",
        "",
        f"{len(run_ids)} runs, drawn with the seed {config['seed']}. Enter your judgement in "
        f"`{AUDIT_PATH.name}`: `correct`, `silently_wrong`, `error`, or `abstention`.",
        "",
    ]
    for number, run_id in run_ids:
        sheet += sheet_entry(
            number,
            len(run_ids),
            records[run_id],
            questions[run_id.split("|")[0]],
            config,
        )
    SHEET_PATH.write_text("\n".join(sheet), encoding="utf-8")


def command_draw(args, config):
    """Draw the sample and write the form and the sheet."""
    if (
        AUDIT_PATH.exists()
        and any(row.get("manual_outcome", "").strip() for row in read_table(AUDIT_PATH))
        and not args.force
    ):
        raise SystemExit(
            f"{AUDIT_PATH.name} already contains judgements; use --force to replace it"
        )
    questions = {question["qid"]: question for question in load_questions(config)}
    runs = evaluated_runs(config)
    planned = planned_runs(config, len(questions))
    if len(runs) != planned and not args.allow_incomplete:
        raise SystemExit(
            f"{len(runs):,} of {planned:,} planned runs are evaluated. The protocol allows the audit only "
            "when all runs are complete (for a test: --allow-incomplete)"
        )
    sample = draw_sample(runs, config["seed"])
    for role, wanted in RUNS_PER_OUTCOME.items():
        counts = Counter(run["outcome"] for run in sample if run["role"] == role)
        print(
            f"{role:14}"
            + ", ".join(
                f"{outcome} {counts[outcome]}"
                + ("" if counts[outcome] == wanted else f" (all; {wanted} planned)")
                for outcome in OUTCOMES
            )
        )
    rows = [
        {
            "number": number,
            "run_id": run["run_id"],
            "question": questions[run["qid"]]["question"],
            "manual_outcome": "",
            "comment": "",
        }
        for number, run in enumerate(sample, start=1)
    ]
    write_sheet([(row["number"], row["run_id"]) for row in rows], questions, config)
    write_table(
        AUDIT_PATH, rows, ["number", "run_id", "question", "manual_outcome", "comment"]
    )
    print(
        f"{len(sample)} runs -> {AUDIT_PATH.relative_to(ROOT)} (fill in), {SHEET_PATH.relative_to(ROOT)} (read)"
    )


def command_sheet(args, config):
    """Write the sheet again for the sample in audit.csv, without touching audit.csv."""
    if not AUDIT_PATH.exists():
        raise SystemExit(f"{AUDIT_PATH.name} not found: run 'draw' first")
    rows = read_table(AUDIT_PATH)
    write_sheet(
        [(row["number"], row["run_id"]) for row in rows],
        {question["qid"]: question for question in load_questions(config)},
        config,
    )
    print(
        f"{len(rows)} runs -> {SHEET_PATH.relative_to(ROOT)}; {AUDIT_PATH.name} is unchanged"
    )


def command_summary(args, config):
    """Compare the manual with the automatic outcomes."""
    runs = {run["run_id"]: run for run in evaluated_runs(config)}
    if not AUDIT_PATH.exists():
        raise SystemExit(f"{AUDIT_PATH.name} not found: run 'draw' first")
    rows, problems = [], []
    for row in read_table(AUDIT_PATH):
        manual = row["manual_outcome"].strip().lower().replace(" ", "_")
        if manual not in OUTCOMES:
            problems.append(f"{row['number']} ({manual or 'empty'})")
            continue
        run = runs[row["run_id"]]
        rows.append(
            {
                **row,
                "manual_outcome": manual,
                "role": run["role"],
                "automatic_outcome": run["outcome"],
                "agree": int(manual == run["outcome"]),
            }
        )
    if problems:
        raise SystemExit(
            f"{len(problems)} rows without a valid manual_outcome ({', '.join(OUTCOMES)}): "
            f"{', '.join(problems[:10])}" + (" ..." if len(problems) > 10 else "")
        )
    fields = [
        "number",
        "run_id",
        "role",
        "automatic_outcome",
        "manual_outcome",
        "agree",
        "comment",
    ]
    write_table(RESULT_PATH, rows, fields)

    population = Counter((run["role"], run["outcome"]) for run in runs.values())
    audited, agreeing = defaultdict(int), defaultdict(int)
    for row in rows:
        audited[row["role"], row["automatic_outcome"]] += 1
        agreeing[row["role"], row["automatic_outcome"]] += row["agree"]
    total = sum(row["agree"] for row in rows)
    report = [
        "# Manual audit",
        "",
        f"Agreement: {total} of {len(rows)} audited runs ({total / len(rows):.1%}).",
        "",
        "| Group | Automatic outcome | Runs in total | Audited | Agree |",
        "|---|---|---:|---:|---:|",
    ]
    estimates = []
    for role in RUNS_PER_OUTCOME:
        strata = [outcome for outcome in OUTCOMES if audited[role, outcome]]
        for outcome in strata:
            report.append(
                f"| {role} | {outcome} | {population[role, outcome]:,} | {audited[role, outcome]} | "
                f"{agreeing[role, outcome]} |"
            )
        if strata:
            # rare outcomes are over-represented in the sample, so each outcome gets its real share of the runs
            size = sum(population[role, outcome] for outcome in strata)
            share = sum(
                population[role, outcome]
                / size
                * agreeing[role, outcome]
                / audited[role, outcome]
                for outcome in strata
            )
            estimates.append(f"- {role}: {share:.1%}")
    report += [
        "",
        "Estimated share of right automatic outcomes among all runs (each outcome weighted by how often "
        "it occurs, because rare outcomes are over-represented in the sample):",
        "",
    ] + estimates
    different = [row for row in rows if not row["agree"]]
    report += ["", f"## Disagreements ({len(different)})", ""]
    report += [
        f"- {row['number']}: `{row['run_id']}`, automatic {row['automatic_outcome']}, manual "
        f"{row['manual_outcome']}. {row['comment'].strip()}"
        for row in different
    ] or ["None."]
    SUMMARY_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))


def main():
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    draw = commands.add_parser("draw", help="draw the sample")
    draw.add_argument(
        "--force",
        action="store_true",
        help="replace an audit.csv that already contains judgements",
    )
    draw.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="only for tests: not all runs are complete",
    )
    commands.add_parser(
        "sheet", help="write only the sheet again, audit.csv stays as it is"
    )
    commands.add_parser("summary", help="compute the agreement")
    args = parser.parse_args()
    {"draw": command_draw, "sheet": command_sheet, "summary": command_summary}[
        args.command
    ](args, load_config())


if __name__ == "__main__":
    main()
