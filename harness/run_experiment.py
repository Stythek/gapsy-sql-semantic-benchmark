"""Run all (question x condition x model x repetition) combinations.

Usage:
  uv run python -m harness.run_experiment --models mock,mock2      # smoke test
  uv run python -m harness.run_experiment --models opus --qids S05,S12,M04  # pilot: only these questions
  uv run python -m harness.run_experiment --models primary --workers 4
  uv run python -m harness.run_experiment --models haiku --workers 4
  uv run python -m harness.run_experiment --models gemma --workers 1   # local model
  uv run python -m harness.run_experiment --models astra --workers 4   # optional model

--models takes aliases from config/experiment.yaml, or the keywords primary,
primary_small, secondary, optional and all (all = every planned model of the
three roles). Models marked "optional: true" in the configuration are only
run when named or selected with "optional"; the mock models are only run when
named.

A model entry may set its own "repetitions" (for example 1 for an optional
model); otherwise the global value applies. Raising it later adds only the
missing repetitions.

Runs are shuffled with a fixed seed and appended to results/runs_<model>.jsonl
(one file per model, so several models can run in separate terminals).
Already completed runs are skipped, so the script can be restarted after an
interruption, and runs with api_error are retried. The script only collects
answers (and compiles semantic-layer requests); evaluate.py executes the SQL.
"""
import argparse
import csv
import hashlib
import json
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import yaml
from dotenv import load_dotenv

from harness import context, llm, parse
from harness.metricflow import CompileError, compile_request

ROOT = Path(__file__).resolve().parents[1]  # repository root


def load_config():
    """Read the experiment configuration.

    Returns:
        dict: Content of config/experiment.yaml (paths, models, conditions,
        repetitions, seed, execution limits).
    """
    return yaml.safe_load((ROOT / "config/experiment.yaml").read_text(encoding="utf-8"))


def load_questions(config):
    """Read the question set.

    Args:
        config (dict): Configuration (uses paths.questions).

    Returns:
        list[dict]: One dict per row of questions.csv, in file order. All
        values are strings (for example answerable is "1" or "0").
    """
    with open(ROOT / config["paths"]["questions"], newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def build_prompts(config):
    """Prepare the prompt builders for conditions A, B, and C.

    Builds the context blocks once (schema and value notes from the main
    database, definitions and catalog from the semantic layer) and reads
    prompts/condition_A.md, _B.md and _C.md. The value notes contain the same
    values in every condition; A and B name them by table.column, C by the
    dimension name of the semantic layer.

    Args:
        config (dict): Configuration (uses paths.db_main and paths.semantic_yaml).

    Returns:
        dict[str, Callable[[str], str]]: For each of "A", "B", "C" a function
        that takes the question text and returns the complete prompt. Condition
        D uses the C and B builders.

    Note:
        The templates are filled with str.format, so literal curly braces in a
        template (for example a JSON example) must be written as {{ and }}.
    """
    paths = config["paths"]
    # the context blocks are the same for every question and model
    schema = context.schema_ddl(ROOT / paths["db_main"])
    semantic = context.semantic_context(ROOT / paths["semantic_yaml"])
    catalog, _, _ = context.metricflow_catalog(ROOT / paths["semantic_yaml"])
    values_by_column = context.value_notes(ROOT / paths["db_main"], ROOT / paths["semantic_yaml"], label="column")
    values_by_dimension = context.value_notes(ROOT / paths["db_main"], ROOT / paths["semantic_yaml"],
                                              label="dimension")
    templates = {condition: (ROOT / f"prompts/condition_{condition}.md").read_text(encoding="utf-8")
                 for condition in "ABC"}
    return {
        "A": lambda question: templates["A"].format(schema=schema, values=values_by_column, question=question),
        "B": lambda question: templates["B"].format(schema=schema, semantic=semantic, values=values_by_column,
                                                    question=question),
        "C": lambda question: templates["C"].format(catalog=catalog, values=values_by_dimension,
                                                    question=question),
    }


def run_sql_condition(condition, question, spec, prompts, mock_answers):
    """Ask the model for SQL under condition A or B.

    Args:
        condition (str): "A" or "B".
        question (dict): The question row.
        spec (dict): Model entry from the configuration.
        prompts (dict): Prompt builders from build_prompts.
        mock_answers (dict): Mock answers (only used by the mock provider).

    Returns:
        dict: The provider output (see llm.call_model) plus "prompt_sha" (the
        first 12 characters of the SHA-256 hash of the prompt, which shows that
        identical prompts were sent), "latency_s" (duration of the model call),
        "abstained" (bool), and "sql" (extracted SQL, or None if the model
        abstained or no SQL was found).
    """
    prompt = prompts[condition](question["question"])
    start = time.time()
    output = llm.call_model(spec, prompt, mock_answers, question["qid"])
    record = {"prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:12],
              "latency_s": round(time.time() - start, 2), **output}
    record["abstained"] = parse.is_abstention(output["text"])
    # SQL of an abstaining answer is ignored
    record["sql"] = None if record["abstained"] else parse.extract_sql(output["text"])
    return record


def run_sl_condition(question, spec, prompts, mock_answers, config):
    """Ask the model for a semantic-layer request (condition C) and compile it into SQL.

    Args:
        question (dict): The question row.
        spec (dict): Model entry from the configuration.
        prompts (dict): Prompt builders from build_prompts.
        mock_answers (dict): Mock answers (only used by the mock provider).
        config (dict): Configuration (uses paths.dbt_dir and paths.db_main).

    Returns:
        dict: As run_sql_condition, plus "request" (the parsed JSON or None)
        and "compile_error" (MetricFlow's message or None). "sql" is the
        compiled SQL; it is None if the model abstained, gave no parsable
        request, or the request did not compile.

    Note:
        latency_s covers only the model call, not the MetricFlow compilation.
    """
    prompt = prompts["C"](question["question"])
    start = time.time()
    output = llm.call_model(spec, prompt, mock_answers, question["qid"])
    record = {"prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:12],
              "latency_s": round(time.time() - start, 2), **output}
    request = parse.extract_request(output["text"])
    record["request"] = request
    record["abstained"] = parse.is_abstention(output["text"])
    record["sql"], record["compile_error"] = None, None
    if request and not record["abstained"]:
        try:
            record["sql"] = compile_request(request, ROOT / config["paths"]["dbt_dir"],
                                            ROOT / config["paths"]["db_main"])
        except CompileError as exc:
            record["compile_error"] = str(exc)  # counted as "error" by evaluate.py
    return record


def run_one(condition, question, spec, prompts, mock_answers, config):
    """Run one question under one condition, including the router logic of condition D.

    Condition D first runs condition C. If C produced SQL, that result is used
    (route "semantic_layer"). Otherwise, because the model abstained, gave no
    parsable request, or the request did not compile, it falls back to condition
    B (route "fallback_sql") and keeps a summary of the first attempt.

    Args:
        condition (str): "A", "B", "C", or "D".
        question (dict): The question row.
        spec (dict): Model entry from the configuration.
        prompts (dict): Prompt builders from build_prompts.
        mock_answers (dict): Mock answers (only used by the mock provider).
        config (dict): Configuration.

    Returns:
        dict: The run record of the condition. For a D fallback: the B record
        with "route", "first_attempt" (text, request, compile_error,
        abstained, served_by of the C attempt), and tokens, reasoning tokens
        and latency summed over both attempts.

    Note:
        The fallback depends only on whether C produced SQL. If the compiled
        SQL later fails or gives a wrong result in evaluate.py, there is no
        fallback, because D decides before execution, as a deployed router would.
    """
    if condition in ("A", "B"):
        return run_sql_condition(condition, question, spec, prompts, mock_answers)
    if condition == "C":
        return run_sl_condition(question, spec, prompts, mock_answers, config)
    # D: semantic layer first; fall back to B if the layer cannot serve the question
    first = run_sl_condition(question, spec, prompts, mock_answers, config)
    if first["sql"]:
        first["route"] = "semantic_layer"
        return first
    second = run_sql_condition("B", question, spec, prompts, mock_answers)
    second["route"] = "fallback_sql"
    # keep what the semantic-layer attempt returned, for the router analysis
    second["first_attempt"] = {key: first.get(key)
                               for key in ("text", "request", "compile_error", "abstained", "served_by")}
    # tokens and latency of both attempts count for the run
    second["input_tokens"] = (first["input_tokens"] or 0) + (second["input_tokens"] or 0)
    second["output_tokens"] = (first["output_tokens"] or 0) + (second["output_tokens"] or 0)
    if first.get("reasoning_tokens") is not None or second.get("reasoning_tokens") is not None:
        second["reasoning_tokens"] = (first.get("reasoning_tokens") or 0) + (second.get("reasoning_tokens") or 0)
    second["latency_s"] = round(first["latency_s"] + second["latency_s"], 2)
    return second


def expand_models(argument, config):
    """Translate the --models argument into a list of model aliases.

    Args:
        argument (str): Comma-separated aliases and/or keywords: "primary",
            "primary_small", "secondary", "optional", "all".
        config (dict): Configuration (uses models with role, provider, optional).

    Returns:
        list[str]: Model aliases in the given order, without duplicates.
        "primary", "primary_small" and "secondary" select the planned
        (non-optional) models of that role; "all" = all planned models; "optional" = models with
        optional: true. Mock models are only included when named.

    Raises:
        SystemExit: For an unknown alias or keyword.
    """
    real_models = {alias: model for alias, model in config["models"].items() if model["provider"] != "mock"}
    planned_models = {alias: model for alias, model in real_models.items() if not model.get("optional")}
    aliases = []
    for item in argument.split(","):
        item = item.strip()
        if item in ("primary", "primary_small", "secondary"):
            aliases += [alias for alias, model in planned_models.items() if model.get("role") == item]
        elif item == "optional":
            aliases += [alias for alias, model in real_models.items() if model.get("optional")]
        elif item == "all":
            aliases += list(planned_models)
        elif item in config["models"]:
            aliases.append(item)
        else:
            raise SystemExit(f"unknown model alias or keyword: {item}")
    return list(dict.fromkeys(aliases))  # remove duplicates, keep the order


def run_file(config, alias):
    """Return the path of a model's run file.

    Args:
        config (dict): Configuration (uses paths.runs, for example
            "results/runs_{model}.jsonl").
        alias (str): Model alias.

    Returns:
        Path: For example results/runs_opus.jsonl.
    """
    return ROOT / config["paths"]["runs"].format(model=alias)


def completed_runs(path):
    """Collect the ids of runs that already have a successful record.

    Args:
        path (Path): A model's run file.

    Returns:
        set[str]: run_id values ("qid|condition|alias|repetition") of all
        records without api_error. Empty if the file does not exist.
    """
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if not record.get("api_error"):
                done.add(record["run_id"])
    return done


def main():
    """Command-line entry point: plan, shuffle, and execute the runs, appending one JSON line per run.

    Options:
        --models (required): Aliases or keywords (see expand_models).
        --conditions: Comma-separated subset of A, B, C, D. Defaults to the
            conditions in the configuration.
        --qids: Comma-separated question ids, for example the pilot questions.
            Defaults to all questions.
        --limit: Only the first N questions of questions.csv (quick tests).
        --workers: Number of parallel requests. Defaults to 1.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", required=True,
                        help="comma-separated aliases, or primary / primary_small / secondary / optional / all")
    parser.add_argument("--conditions", default=None)
    parser.add_argument("--qids", default=None, help="only these questions, for example S05,S12,M04 (pilot)")
    parser.add_argument("--limit", type=int, default=None, help="only the first N questions (quick tests)")
    parser.add_argument("--workers", type=int, default=1, help="parallel requests (mind the rate limits)")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")  # API keys
    config = load_config()
    questions = load_questions(config)
    if args.qids:
        wanted = [qid.strip() for qid in args.qids.split(",")]
        unknown = sorted(set(wanted) - {question["qid"] for question in questions})
        if unknown:  # a typing error must not silently shrink the pilot
            raise SystemExit(f"unknown question id(s): {', '.join(unknown)}")
        questions = [question for question in questions if question["qid"] in wanted]
    questions = questions[: args.limit]
    conditions = args.conditions.split(",") if args.conditions else config["conditions"]
    aliases = expand_models(args.models, config)
    prompts = build_prompts(config)
    # answers of the mock model: gold SQL and reference request of every question
    mock_answers = {question["qid"]: (question["gold_sql"],
                                      json.loads(question["sl_request"]) if question["sl_request"] else None)
                    for question in questions}

    # all combinations; a model may have its own number of repetitions
    repetitions = {alias: config["models"][alias].get("repetitions", config["repetitions"]) for alias in aliases}
    jobs = [(question["qid"], condition, alias, repetition)
            for question in questions for condition in conditions
            for alias in aliases for repetition in range(1, repetitions[alias] + 1)]
    # a fixed seed gives the same random order on every start
    random.Random(config["seed"]).shuffle(jobs)
    files, done = {}, set()
    for alias in aliases:
        path = run_file(config, alias)
        path.parent.mkdir(parents=True, exist_ok=True)
        done |= completed_runs(path)
        files[alias] = path.open("a", encoding="utf-8")  # append: earlier runs are kept
    questions_by_id = {question["qid"]: question for question in questions}
    # a job's run_id is "qid|condition|alias|repetition"; skip the ones already done
    todo = [job for job in jobs if "|".join(map(str, job)) not in done]
    print(f"models: {', '.join(aliases)}; {len(jobs)} runs planned, {len(todo)} to do")
    lock, counter = threading.Lock(), [0]  # shared by the worker threads

    def work(job):
        """Execute one job and append its record to the model's run file (thread-safe).

        Args:
            job (tuple[str, str, str, int]): (question id, condition, model
                alias, repetition).

        Note:
            Any exception (network, rate limit, provider error) is stored as
            "api_error" (at most 500 characters) instead of stopping the
            script; such records count as not done and are retried on the next
            start. Records are written immediately (flush), so an interruption
            loses at most the runs in progress.
        """
        question_id, condition, alias, repetition = job
        spec = config["models"][alias]
        record = {"run_id": f"{question_id}|{condition}|{alias}|{repetition}", "qid": question_id,
                  "condition": condition, "model_alias": alias, "role": spec.get("role", ""),
                  "model_requested": spec["model"], "repetition": repetition,
                  "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        try:
            record.update(run_one(condition, questions_by_id[question_id], spec, prompts, mock_answers, config))
        except Exception as exc:  # network, rate limit, provider error: logged, retried on restart
            record["api_error"] = f"{type(exc).__name__}: {exc}"[:500]
        with lock:  # one thread writes at a time
            files[alias].write(json.dumps(record, default=str) + "\n")
            files[alias].flush()
            counter[0] += 1
            if counter[0] % 25 == 0 or counter[0] == len(todo):
                print(f"{counter[0]}/{len(todo)}", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work, todo))
    for file in files.values():
        file.close()
    # Count the planned runs that still have no successful record. Failed attempts that
    # were retried successfully stay in the files but no longer count.
    done = set()
    for alias in aliases:
        done |= completed_runs(run_file(config, alias))
    missing = sum(1 for job in jobs if "|".join(map(str, job)) not in done)
    if missing:
        print(f"{missing} of {len(jobs)} planned run(s) still without a successful answer (api_error): "
              "run the same command again to retry them")
    else:
        print(f"all {len(jobs)} planned runs complete")


if __name__ == "__main__":
    main()
