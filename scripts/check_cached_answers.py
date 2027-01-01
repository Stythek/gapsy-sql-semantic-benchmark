"""Check that every answer was generated anew and none came from a cache or from the pilot.

Usage: uv run python scripts/check_cached_answers.py --since 2026-12-30T08:00

Run it after the main runs and before the evaluation. --since is the start of
the main runs in UTC. The script only reads results/runs_<model>.jsonl and
prints one line per model:
- runs: successful runs;
- before_start: runs older than --since, for example from a pilot file that was
  not moved. Must be 0;
- no_tokens: runs without output tokens. A stored answer is not generated and
  therefore has none. Must be 0;
- fastest_s: shortest response time. A stored answer comes back almost at once,
  so a value below FAST_SECONDS is reported;
- repeated: calls whose prompt had already been sent (repetitions; the first
  step of D sends the prompt of C);
- identical: how many of them returned the same text with the same number of
  tokens as an earlier call. This alone is no sign of a cache: a model that is
  sure of its answer often writes the same SQL again;
- time_ratio: median response time of the identical answers divided by that of
  the first calls. Close to 1 means that they were generated; close to 0 would
  mean that they were stored.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

# make the harness package importable when the script is run directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness.run_experiment import load_config, run_file  # noqa: E402

FAST_SECONDS = 0.5  # the fastest of 1,280 pilot runs took 1.04 s
LOW_RATIO = (
    0.3  # identical answers this much faster than first calls would point to a cache
)


def summarise(records, since):
    """Compute the figures of one model.

    Args:
        records (list[dict]): Successful run records of the model.
        since (str): Start of the main runs (UTC, ISO format).

    Returns:
        dict: The columns described in the module docstring.
    """
    records = sorted(records, key=lambda record: record["timestamp"])
    earlier_answers, first_times, identical_times, repeated = (
        defaultdict(set),
        [],
        [],
        0,
    )
    for record in records:
        if record.get("route") == "fallback_sql":
            continue  # time and tokens are sums of two calls
        answer = (record["text"], record["output_tokens"])
        answers_to_prompt = earlier_answers[record["prompt_sha"]]
        if not answers_to_prompt:
            first_times.append(record["latency_s"])
        else:
            repeated += 1
            if answer in answers_to_prompt:
                identical_times.append(record["latency_s"])
        answers_to_prompt.add(answer)
    ratio = (
        round(median(identical_times) / median(first_times), 2)
        if identical_times and first_times
        else None
    )
    return {
        "runs": len(records),
        "before_start": sum(record["timestamp"] < since for record in records),
        "no_tokens": sum(not record.get("output_tokens") for record in records),
        "fastest_s": min(record["latency_s"] for record in records),
        "repeated": repeated,
        "identical": len(identical_times),
        "time_ratio": ratio,
    }


def main():
    """Command-line entry point: print one line per model and the conclusion."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--since",
        required=True,
        help="start of the main runs in UTC, for example 2026-12-30T08:00",
    )
    args = parser.parse_args()
    config = load_config()
    columns = [
        "runs",
        "before_start",
        "no_tokens",
        "fastest_s",
        "repeated",
        "identical",
        "time_ratio",
    ]
    print(f"{'model':8}" + "".join(f"{column:>14}" for column in columns))
    findings = []
    for alias, model in config["models"].items():
        path = run_file(config, alias)
        if model["provider"] == "mock" or not path.exists():
            continue
        records = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        records = [record for record in records if not record.get("api_error")]
        if not records:
            continue
        row = summarise(records, args.since)
        print(f"{alias:8}" + "".join(f"{str(row[column]):>14}" for column in columns))
        if (
            row["before_start"]
            or row["no_tokens"]
            or row["fastest_s"] < FAST_SECONDS
            or (row["time_ratio"] is not None and row["time_ratio"] < LOW_RATIO)
        ):
            findings.append(alias)
    print(
        f"look at: {', '.join(findings)}" if findings else "no sign of stored answers"
    )


if __name__ == "__main__":
    main()
