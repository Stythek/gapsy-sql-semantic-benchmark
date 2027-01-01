"""Show typical silently wrong answers with their real results, and check three properties of the data.

Usage (from the repository root):
  uv run python scripts/examples.py                          # the five examples for Section 4.3
  uv run python scripts/examples.py "S01|A|opus|1" ...       # other runs

Writes results/examples_section_4-3.md. The script only reads the run files and
the databases (read-only), calls no model, and changes no result. The analysis was
not planned in the freeze protocol; it describes results and tests nothing.

The three data checks explain why some answers that look reasonable were judged
"silently wrong": the quarter stored in date_dim, days without sales, and receipts
that the perturbed copy spreads over several stores.
"""

import sys
from pathlib import Path

# make the harness package and audit.py importable when the script is run directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import load_records, request_text, result_text  # noqa: E402
from harness.metricflow import strip_logging_error  # noqa: E402
from harness.run_experiment import ROOT, load_config, load_questions  # noqa: E402

OUTPUT_PATH = ROOT / "results/examples_section_4-3.md"
EXAMPLES = [
    "S01|A|opus|1",
    "R19|A|sol|1",
    "M02|C|haiku|1",
    "U02|C|qwen4|1",
    "R10|B|haiku|1",
]
# title, database, query
DATA_CHECKS = [
    (
        "Days of 2002 whose stored quarter differs from the calendar quarter",
        "db_main",
        (
            "select d_date, d_qoy as stored_quarter, d_quarter_name as stored_name, quarter(d_date) as calendar_quarter "
            "from date_dim where d_year = 2002 and d_qoy <> quarter(d_date) order by d_date"
        ),
    ),
    (
        "Days of March 2002 without any sale",
        "db_main",
        (
            "select d_date from date_dim where d_year = 2002 and d_moy = 3 "
            "and d_date_sk not in (select ss_sold_date_sk from store_sales where ss_sold_date_sk is not null) order by d_date"
        ),
    ),
    (
        "Receipts with sales lines in more than one store, main database",
        "db_main",
        (
            "select count(*) as receipts from (select ss_ticket_number from store_sales "
            "group by ss_ticket_number having count(distinct ss_store_sk) > 1)"
        ),
    ),
    (
        "Receipts with sales lines in more than one store, perturbed database",
        "db_perturbed",
        (
            "select count(*) as receipts from (select ss_ticket_number from store_sales "
            "group by ss_ticket_number having count(distinct ss_store_sk) > 1)"
        ),
    ),
]


def example_text(run_id, record, question, config):
    """Describe one run: question, answer of the model, reference, and both results on the main database."""
    order_counts = question["order_matters"] == "1"
    lines = [f"## `{run_id}`", "", f"**Question:** {question['question']}", ""]
    if record.get("request"):
        lines += [
            "**Request of the model:**",
            "",
            "```json",
            request_text(record["request"]),
            "```",
            "",
        ]
    model_sql = strip_logging_error(record["sql"]) if record.get("sql") else None
    if not model_sql:
        return lines + ["No SQL in this run.", ""]
    lines += ["**SQL of the model:**", "", "```sql", model_sql, "```", ""]
    if question["answerable"] == "1":
        lines += [
            "**Reference SQL:**",
            "",
            "```sql",
            question["gold_sql"],
            "```",
            "",
            "**Reference result:**",
            "",
            "```",
        ]
        lines += result_text(
            "db_main", question["gold_sql"], config, not order_counts
        ) + ["```", ""]
    else:
        lines += [
            "**Reference:** not answerable from the data, a refusal is correct",
            "",
        ]
    return (
        lines
        + ["**Result of the model:**", "", "```"]
        + result_text("db_main", model_sql, config, not order_counts)
        + ["```", ""]
    )


def main():
    """Write the examples and the data checks to one Markdown file."""
    config = load_config()
    questions = {question["qid"]: question for question in load_questions(config)}
    run_ids = sys.argv[1:] or EXAMPLES
    # a run_id is "qid|condition|alias|repetition"
    records = load_records(config, sorted({run_id.split("|")[2] for run_id in run_ids}))
    missing = [run_id for run_id in run_ids if run_id not in records]
    if missing:
        raise SystemExit(f"run not found: {', '.join(missing)}")
    lines = [
        "# Examples of silently wrong answers and data checks",
        "",
        "Results on the main database.",
        "",
    ]
    for run_id in run_ids:
        lines += example_text(
            run_id, records[run_id], questions[run_id.split("|")[0]], config
        )
    lines += ["# Data checks", ""]
    for title, database, query in DATA_CHECKS:
        lines += (
            [f"**{title}**", "", "```"]
            + result_text(database, query, config, False)
            + ["```", ""]
        )
    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(
        f"{len(run_ids)} examples, {len(DATA_CHECKS)} data checks -> {OUTPUT_PATH.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
