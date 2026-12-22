"""Ambiguity review of the question set (Step 8 of the step-by-step guide).

Design: two model readers read all questions; two people each read a different
random sample of 30 questions, stratified by complexity class. No reader sees
gold SQL, reference requests, classes, or other metadata. The author compares
every reading with the gold SQL, decides which questions have a genuine second
reading, rewrites them, and reports the counts. Two deliberately unclear control
questions are mixed into every form; they show whether a reader notices
ambiguity at all, which matters most when no real ambiguity is found.

Usage (from the repository root):
  uv run python scripts/ambiguity_review.py forms              # forms for the two people and the models, key file
  uv run python scripts/ambiguity_review.py models [--mock]    # model readers read the full form
  uv run python scripts/ambiguity_review.py merge [--force]    # one sheet for the author's decisions
  uv run python scripts/ambiguity_review.py summary            # counts, agreement, estimated share
  uv run python scripts/ambiguity_review.py recheck Q12 Q30    # model readers read rewritten questions
  uv run python scripts/ambiguity_review.py posthoc            # after the runs: candidates for the sensitivity analysis

Inputs: questions/questions.csv, questions/review_packet.md (instructions and
definitions: sent to the people, and the prompt of the model readers),
config/ambiguity_review.yaml (seed, sample size, model readers), .env (keys).
All outputs go to results/ambiguity_review/.
"""

import argparse
import csv
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import yaml
from dotenv import load_dotenv

# make the harness package importable when the script is run directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness.llm import call_model  # noqa: E402
from harness.run_experiment import ROOT, load_config, load_questions  # noqa: E402

OUTPUT_DIR = ROOT / "results/ambiguity_review"
PACKET_PATH = ROOT / "questions/review_packet.md"
CONFIG_PATH = ROOT / "config/ambiguity_review.yaml"
# the fields every reader fills in for every question
FIELDS = [
    "measured",
    "which_sales",
    "broken_down_by",
    "period",
    "expected_answer",
    "other_reading",
    "natural_wording",
]
# deliberately unclear questions in every form; they are not part of the question set
CONTROL_QUESTIONS = [
    (
        "C1",
        "What were the sales per store in 2001?",
    ),  # sales: revenue, pieces, or receipts?
    (
        "C2",
        "How did the Books category do in 2002 compared with before?",
    ),  # no measure, no comparison period
]
# filled-in examples at the top of every form and in the model prompt
EXAMPLES = [
    {
        "review_id": "Example 1",
        "question": "What was the revenue per item category in 2001?",
        "measured": "revenue",
        "which_sales": "all",
        "broken_down_by": "item category",
        "period": "calendar year 2001",
        "expected_answer": "a list, one row per category, one number each",
        "other_reading": "none",
        "natural_wording": "yes",
    },
    {
        "review_id": "Example 2",
        "question": "Which five brands sold the most in 2000?",
        "measured": "unclear: pieces or revenue",
        "which_sales": "all",
        "broken_down_by": "brand",
        "period": "2000",
        "expected_answer": "a ranking of five brands",
        "other_reading": '"the most" can mean most pieces or highest revenue',
        "natural_wording": 'yes, but say "the most pieces"',
    },
]
READER_TASK = """You are one of several readers in this review. Follow the instructions above exactly as a
human reader would: for each question, write down in plain words how you understand it. Do not
answer the questions, do not calculate anything, and do not write SQL.

Return exactly one JSON array in a ```json code block, with one object per question and these fields:
"review_id", "measured", "which_sales", "broken_down_by", "period", "expected_answer", "other_reading",
"natural_wording". Write "none" in "other_reading" if you see only one reasonable reading.

Two filled-in examples:
{examples}

Questions:
{questions}
"""


def load_review_config():
    """Read config/ambiguity_review.yaml (seed, sample_size, batch_size, posthoc_threshold, readers)."""
    return yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))


def read_csv(path):
    """Read a CSV file into a list of dicts (empty list if the file does not exist)."""
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_csv(path, rows, fields):
    """Write a list of dicts to a CSV file with the given columns."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def stratified_sizes(class_counts, sample_size):
    """Split a sample size over the classes in proportion to their size (largest remainder).

    Args:
        class_counts (dict[str, int]): Number of questions per class.
        sample_size (int): Total size of one sample.

    Returns:
        dict[str, int]: Questions per class in one sample. For 20/20/20/20/5/5
        questions and a sample of 30: 7/7/7/7/1/1. Ties in the remainder go to
        the larger class, then alphabetically.
    """
    total = sum(class_counts.values())
    sample_size = min(sample_size, total)
    quotas = {name: sample_size * count / total for name, count in class_counts.items()}
    sizes = {name: math.floor(quota) for name, quota in quotas.items()}
    missing = sample_size - sum(sizes.values())
    by_remainder = sorted(
        quotas,
        key=lambda name: (-(quotas[name] - sizes[name]), -class_counts[name], name),
    )
    for name in by_remainder[:missing]:
        sizes[name] += 1
    return sizes


def wilson_interval(successes, trials, z=1.96):
    """95 % Wilson interval for a proportion; returns (low, high), or (nan, nan) without trials."""
    if trials == 0:
        return float("nan"), float("nan")
    share = successes / trials
    denominator = 1 + z * z / trials
    centre = (share + z * z / (2 * trials)) / denominator
    margin = (
        z
        * math.sqrt(share * (1 - share) / trials + z * z / (4 * trials * trials))
        / denominator
    )
    return max(0.0, centre - margin), min(1.0, centre + margin)


def cmd_forms(args, review_config):
    """Create the key file, the full form for the model readers, and one form per person."""
    key_path = OUTPUT_DIR / "key.csv"
    if key_path.exists() and not args.force:
        raise SystemExit(
            f"{key_path} exists; answers refer to it. Use --force only to start the review again."
        )
    questions = load_questions(load_config())
    rng = random.Random(review_config["seed"])
    # one random order for all questions and the controls; review ids follow that order
    items = [
        (question["qid"], question["question"]) for question in questions
    ] + CONTROL_QUESTIONS
    rng.shuffle(items)
    review_ids = {
        qid: f"R{number:02d}" for number, (qid, _) in enumerate(items, start=1)
    }
    # two disjoint samples, stratified by class: the same number per class in both samples
    qids_by_class = defaultdict(list)
    for question in questions:
        qids_by_class[question["complexity_class"]].append(question["qid"])
    # never more than half of the questions per person, so that the two samples can be disjoint
    sizes = stratified_sizes(
        {name: len(qids) for name, qids in qids_by_class.items()},
        min(review_config["sample_size"], len(questions) // 2),
    )
    human_reader = {}
    for name in sorted(qids_by_class):
        pool = sorted(qids_by_class[name])
        rng.shuffle(pool)
        for qid in pool[: sizes[name]]:
            human_reader[qid] = "human_1"
        for qid in pool[sizes[name] : 2 * sizes[name]]:
            human_reader[qid] = "human_2"
    control_ids = {qid for qid, _ in CONTROL_QUESTIONS}
    key = [
        {
            "review_id": review_ids[qid],
            "qid": qid,
            "control": int(qid in control_ids),
            # the controls go to both people
            "human_reader": "both" if qid in control_ids else human_reader.get(qid, ""),
        }
        for qid, _ in sorted(items, key=lambda item: review_ids[item[0]])
    ]
    write_csv(key_path, key, ["review_id", "qid", "control", "human_reader"])
    text_by_qid = dict(items)
    form_fields = ["review_id", "question"] + FIELDS
    model_form = [
        {"review_id": entry["review_id"], "question": text_by_qid[entry["qid"]]}
        for entry in key
    ]
    write_csv(OUTPUT_DIR / "form_models.csv", model_form, form_fields)
    for person in ("human_1", "human_2"):
        rows = EXAMPLES + [
            {"review_id": entry["review_id"], "question": text_by_qid[entry["qid"]]}
            for entry in key
            if entry["human_reader"] in (person, "both")
        ]
        write_csv(OUTPUT_DIR / f"form_{person}.csv", rows, form_fields)
    counts = Counter(entry["human_reader"] for entry in key)
    print(
        f"key: {len(key)} entries ({len(control_ids)} controls); per person {counts['human_1']} and "
        f"{counts['human_2']} questions plus the controls; per class {sizes}"
    )
    print(
        f"send form_human_1.csv and form_human_2.csv with {PACKET_PATH.relative_to(ROOT)} to the two people; "
        "save their answers as answers_human_1.csv and answers_human_2.csv in the same folder"
    )


def reader_prompt(packet, batch):
    """Build the prompt of a model reader for one batch of (review_id, question) pairs."""
    examples = json.dumps(EXAMPLES, indent=1, ensure_ascii=False)
    lines = "\n".join(f"{review_id}: {question}" for review_id, question in batch)
    return (
        packet.strip() + "\n\n" + READER_TASK.format(examples=examples, questions=lines)
    )


def parse_reader_answer(text, expected_ids):
    """Extract the JSON objects of a model reader; returns {review_id: {field: value}} for the expected ids.

    Every object is read on its own, so that an answer that was cut off or has
    one invalid object loses only that object, not the whole batch.
    """
    decoder = json.JSONDecoder()
    objects = []
    position = text.find("{")
    while position != -1:
        try:
            item, end = decoder.raw_decode(text, position)
            # some models wrap the array, for example {"answers": [...]}: then look inside
            if isinstance(item, dict) and "review_id" in item:
                objects.append(item)
            else:
                end = position + 1
        except json.JSONDecodeError:
            end = position + 1
        position = text.find("{", end)
    answers = {}
    for item in objects:
        if (
            isinstance(item, dict)
            and str(item.get("review_id", "")).strip() in expected_ids
        ):
            answers[str(item["review_id"]).strip()] = {
                field: str(item.get(field, "")).strip() for field in FIELDS
            }
    return answers


def ask_once(alias, spec, packet, batch):
    """Send one batch to a model reader, keep the raw answer, and explain missing answers.

    Args:
        alias (str): Name of the reader in the configuration.
        spec (dict): Its configuration entry.
        packet (str): Text of the review packet.
        batch (list[tuple[str, str]]): (id, question text) pairs.

    Returns:
        tuple[dict, str | None]: The usable answers and the model that answered.
    """
    response = call_model(spec, reader_prompt(packet, batch))
    answers = parse_reader_answer(response["text"], {item_id for item_id, _ in batch})
    with open(OUTPUT_DIR / f"raw_{alias}.jsonl", "a", encoding="utf-8") as file:
        file.write(
            json.dumps(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(
                        timespec="seconds"
                    ),
                    "ids": [item_id for item_id, _ in batch],
                    **response,
                },
                ensure_ascii=False,
            )
            + "\n"
        )
    missing = [item_id for item_id, _ in batch if item_id not in answers]
    if missing:
        used, limit = (
            response.get("output_tokens") or 0,
            spec.get("params", {}).get("max_tokens"),
        )
        if limit and used >= 0.98 * limit:
            reason = f"cut off by max_tokens ({used} of {limit}, reasoning included): raise max_tokens or lower the effort"
        elif not response["text"].strip():
            reason = "the answer was empty"
        else:
            reason = "invalid JSON or missing questions"
        print(
            f"  {alias}: {len(missing)} of {len(batch)} answers missing: {reason} (see raw_{alias}.jsonl)"
        )
    return answers, response.get("model")


def mock_answers(batch):
    """Offline stand-in for the model readers (pipeline test only): flags the controls and a few others."""
    answers = {}
    for review_id, question in batch:
        unclear = (
            "sales per store" in question
            or "compared with before" in question
            or random.random() < 0.1
        )
        answers[review_id] = {
            "measured": "mock reading",
            "which_sales": "all",
            "broken_down_by": "-",
            "period": "-",
            "expected_answer": "-",
            "other_reading": "could also mean something else" if unclear else "none",
            "natural_wording": "yes",
        }
    return answers


def ask_readers(items, review_config, output_name, use_mock, id_field):
    """Let every model reader read the items in batches; append the answers to one CSV per reader.

    Args:
        items (list[tuple[str, str]]): (id, question text) pairs.
        review_config (dict): Content of config/ambiguity_review.yaml.
        output_name (str): File name pattern with {alias}, for example "answers_{alias}.csv".
        use_mock (bool): Use mock answers instead of the configured models.
        id_field (str): Name of the id column in the output ("review_id" or "qid").
    """
    packet = PACKET_PATH.read_text(encoding="utf-8")
    batch_size = review_config.get("batch_size", 10)
    for alias, spec in review_config["readers"].items():
        if not use_mock and "REPLACE" in str(spec.get("model", "")):
            raise SystemExit(
                f"set the model of reader {alias} in {CONFIG_PATH.relative_to(ROOT)} first"
            )
        path = OUTPUT_DIR / output_name.format(alias=alias)
        done = {row[id_field] for row in read_csv(path)}
        todo = [item for item in items if item[0] not in done]
        rows = read_csv(path)
        for start in range(0, len(todo), batch_size):
            batch = todo[start : start + batch_size]
            if use_mock:
                answers, served_model = mock_answers(batch), "mock"
            else:
                try:
                    answers, served_model = ask_once(alias, spec, packet, batch)
                    missing = [item for item in batch if item[0] not in answers]
                    if (
                        missing
                    ):  # one more attempt for the questions without a usable answer
                        answers.update(ask_once(alias, spec, packet, missing)[0])
                except Exception as error:  # wrong slug, no credit, rate limit: go on with the next reader
                    print(f"  {alias}: call failed: {error}")
                    break
            timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            for item_id, question in batch:
                if item_id in answers:
                    rows.append(
                        {
                            id_field: item_id,
                            "question": question,
                            **answers[item_id],
                            "model": served_model,
                            "timestamp": timestamp,
                        }
                    )
                else:
                    print(
                        f"  {alias}: no usable answer for {item_id}; run the command again"
                    )
            write_csv(
                path, rows, [id_field, "question"] + FIELDS + ["model", "timestamp"]
            )
            print(f"  {alias}: {len(rows)}/{len(done) + len(todo)} answered")


def cmd_models(args, review_config):
    """Model readers read the full form (all questions and the controls)."""
    form = read_csv(OUTPUT_DIR / "form_models.csv")
    if not form:
        raise SystemExit("run 'forms' first")
    ask_readers(
        [(row["review_id"], row["question"]) for row in form],
        review_config,
        "answers_{alias}.csv",
        args.mock,
        "review_id",
    )


def cmd_recheck(args, review_config):
    """Model readers read rewritten questions (current wording from questions.csv)."""
    questions = {
        question["qid"]: question["question"]
        for question in load_questions(load_config())
    }
    unknown = [qid for qid in args.qids if qid not in questions]
    if unknown:
        raise SystemExit(f"unknown qids: {', '.join(unknown)}")
    ask_readers(
        [(qid, questions[qid]) for qid in args.qids],
        review_config,
        "recheck_{alias}.csv",
        args.mock,
        "qid",
    )


def reading_text(answer):
    """Join the five reading fields of one answer into one cell."""
    labels = [
        ("measured", "measured"),
        ("which_sales", "which sales"),
        ("broken_down_by", "by"),
        ("period", "period"),
        ("expected_answer", "answer"),
    ]
    return "; ".join(f"{label}: {answer.get(field, '')}" for field, label in labels)


def cmd_merge(args, review_config):
    """Put every reading next to the gold SQL, with empty columns for the author's decisions."""
    path = OUTPUT_DIR / "decisions.csv"
    if path.exists() and not args.force:
        raise SystemExit(
            f"{path} exists and may contain your decisions; use --force to rebuild it"
        )
    key = read_csv(OUTPUT_DIR / "key.csv")
    if not key:
        raise SystemExit("run 'forms' first")
    questions = {
        question["qid"]: question for question in load_questions(load_config())
    }
    controls = dict(CONTROL_QUESTIONS)
    readers = ["human"] + list(review_config["readers"])
    # answers of the two people, kept apart because both read the controls
    person_answers = {}
    for person in ("human_1", "human_2"):
        person_rows = read_csv(OUTPUT_DIR / f"answers_{person}.csv")
        if not person_rows:
            print(f"note: answers_{person}.csv not found; its columns stay empty")
        person_answers[person] = {
            row["review_id"]: row
            for row in person_rows
            if not row["review_id"].startswith("Example")
        }
    answers = {}
    for alias in review_config["readers"]:
        answers[alias] = {
            row["review_id"]: row
            for row in read_csv(OUTPUT_DIR / f"answers_{alias}.csv")
        }
        if not answers[alias]:
            print(f"note: answers_{alias}.csv not found; its columns stay empty")
    rows = []
    for entry in key:
        qid = entry["qid"]
        question = questions.get(qid, {})
        # a control appears twice for the people: one row per person
        copies = ["", "#2"] if entry["control"] == "1" else [""]
        for copy in copies:
            row = {
                "review_id": entry["review_id"] + copy,
                "qid": qid,
                "control": entry["control"],
                "complexity_class": question.get("complexity_class", "control"),
                "question": question.get("question", controls.get(qid, "")),
                "gold_sql": question.get(
                    "gold_sql", "(control question: deliberately unclear)"
                ),
                "sl_request": question.get("sl_request", ""),
                "human_reader": entry["human_reader"]
                if entry["control"] == "0"
                else ("human_1" if copy == "" else "human_2"),
            }
            for reader in readers:
                if reader == "human":
                    answer = person_answers.get(row["human_reader"], {}).get(
                        entry["review_id"]
                    )
                else:
                    # the models read each control once: only the first copy gets their answer
                    answer = None if copy else answers[reader].get(entry["review_id"])
                row[f"{reader}_reading"] = reading_text(answer) if answer else ""
                row[f"{reader}_other"] = (
                    answer.get("other_reading", "") if answer else ""
                )
                row[f"{reader}_natural"] = (
                    answer.get("natural_wording", "") if answer else ""
                )
                row[f"{reader}_flag"] = ""
            row.update({"ambiguous": "", "pattern": "", "action": "", "note": ""})
            rows.append(row)
    fields = [
        "review_id",
        "qid",
        "control",
        "complexity_class",
        "question",
        "gold_sql",
        "sl_request",
        "human_reader",
    ]
    for reader in readers:
        fields += [
            f"{reader}_reading",
            f"{reader}_other",
            f"{reader}_natural",
            f"{reader}_flag",
        ]
    fields += ["ambiguous", "pattern", "action", "note"]
    write_csv(path, rows, fields)
    print(
        f"wrote {path.relative_to(ROOT)}: fill <reader>_flag (1 = the reading differs from the gold SQL or names a "
        "plausible other reading, else 0) and, for every question, ambiguous (1 = genuine second reading), "
        "pattern, action"
    )


def cmd_summary(args, review_config):
    """Count flags and decisions, compare people with models, and estimate the share of ambiguous questions."""
    rows = read_csv(OUTPUT_DIR / "decisions.csv")
    if not rows:
        raise SystemExit("run 'merge' and fill in decisions.csv first")
    models = list(review_config["readers"])
    readers = ["human"] + models
    problems = []
    for row in rows:
        for reader in readers:
            if row[f"{reader}_reading"] and row[f"{reader}_flag"] not in ("0", "1"):
                problems.append(f"{row['review_id']} {reader}_flag")
        if row["control"] == "0" and row["ambiguous"] not in ("0", "1"):
            problems.append(f"{row['review_id']} ambiguous")
    if problems:
        raise SystemExit(
            "decisions missing (0 or 1 expected): "
            + ", ".join(problems[:20])
            + (" ..." if len(problems) > 20 else "")
        )
    questions = [row for row in rows if row["control"] == "0"]
    control_rows = [row for row in rows if row["control"] == "1"]
    lines = [
        "# Ambiguity review: summary",
        "",
        f"Questions: {len(questions)}; model readers: {', '.join(models)}; "
        f"people: two disjoint stratified random samples (seed {review_config['seed']}).",
        "",
        "## Readers",
        "",
        "| Reader | Questions read | Flags | Controls noticed |",
        "|---|---:|---:|---:|",
    ]
    # the two people share the human_* columns; human_reader tells them apart
    reader_views = [(person, "human", person) for person in ("human_1", "human_2")] + [
        (alias, alias, None) for alias in models
    ]
    for label, columns, person in reader_views:

        def belongs(row):
            return row[f"{columns}_reading"] and (
                person is None or row["human_reader"] == person
            )

        read = [row for row in questions if belongs(row)]
        flags = sum(row[f"{columns}_flag"] == "1" for row in read)
        controls_read = [row for row in control_rows if belongs(row)]
        noticed = sum(row[f"{columns}_flag"] == "1" for row in controls_read)
        lines.append(
            f"| {label} | {len(read)} | {flags} | {noticed} of {len(controls_read)} |"
        )
    ambiguous = [row for row in questions if row["ambiguous"] == "1"]
    by_class = Counter(row["complexity_class"] for row in ambiguous)
    patterns = Counter(row["pattern"] or "(no pattern given)" for row in ambiguous)
    lines += [
        "",
        "## Decisions",
        "",
        f"Questions with a genuine second reading (rewritten): {len(ambiguous)} of {len(questions)}",
        "",
        "Per class: "
        + (
            ", ".join(f"{name} {count}" for name, count in sorted(by_class.items()))
            or "none"
        ),
        "",
        "Patterns: "
        + (
            ", ".join(f"{name} ({count})" for name, count in patterns.most_common())
            or "none"
        ),
        "",
        "Questions reworded for naturalness only: "
        + str(
            sum(
                row["ambiguous"] == "0"
                and row["action"].strip().lower().startswith("reword")
                for row in questions
            )
        ),
    ]
    sampled = [
        row for row in questions if row["human_reader"] in ("human_1", "human_2")
    ]
    found = sum(row["ambiguous"] == "1" for row in sampled)
    low, high = wilson_interval(found, len(sampled))
    lines += [
        "",
        "## Estimated share of ambiguous questions (random human samples)",
        "",
        f"{found} of {len(sampled)} sampled questions had a genuine second reading "
        f"({100 * found / len(sampled) if sampled else float('nan'):.1f} %, 95 % Wilson interval "
        f"{100 * low:.1f} to {100 * high:.1f} %).",
    ]
    lines += [
        "",
        "## People and model readers on the sampled questions",
        "",
        "| Model reader | both flag | only person | only model | neither | ambiguous questions found by the model |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for model in models + ["any model"]:

        def model_flag(row):
            if model == "any model":
                return any(row[f"{alias}_flag"] == "1" for alias in models)
            return row[f"{model}_flag"] == "1"

        table = Counter((row["human_flag"] == "1", model_flag(row)) for row in sampled)
        detected = sum(model_flag(row) for row in sampled if row["ambiguous"] == "1")
        lines.append(
            f"| {model} | {table[(True, True)]} | {table[(True, False)]} | {table[(False, True)]} | "
            f"{table[(False, False)]} | {detected} of {found} |"
        )
    text = "\n".join(lines) + "\n"
    (OUTPUT_DIR / "summary.md").write_text(text, encoding="utf-8")
    print(text)


def cmd_posthoc(args, review_config):
    """After the runs: list questions that most runs answered silently wrong, for a manual check."""
    runs = read_csv(ROOT / "results/evaluated.csv")
    if not runs:
        raise SystemExit("results/evaluated.csv not found; run harness.evaluate first")
    models = load_config()["models"]
    mock_aliases = {
        alias for alias, model in models.items() if model.get("provider") == "mock"
    }
    if any(
        run["model_alias"] not in mock_aliases for run in runs
    ):  # smoke-test runs only if nothing else exists
        runs = [run for run in runs if run["model_alias"] not in mock_aliases]
    questions = {
        question["qid"]: question for question in load_questions(load_config())
    }
    outcomes = defaultdict(list)
    for run in runs:
        if run["answerable"] == "1":
            outcomes[run["qid"]].append(run["outcome"])
    threshold = review_config.get("posthoc_threshold", 0.5)
    candidates = []
    for qid, qid_outcomes in sorted(outcomes.items()):
        share = qid_outcomes.count("silently_wrong") / len(qid_outcomes)
        if share >= threshold:
            candidates.append(
                {
                    "qid": qid,
                    "complexity_class": questions.get(qid, {}).get(
                        "complexity_class", ""
                    ),
                    "question": questions.get(qid, {}).get("question", ""),
                    "runs": len(qid_outcomes),
                    "silently_wrong_share": f"{share:.2f}",
                    "alternative_reading": "",
                    "note": "",
                }
            )
    path = OUTPUT_DIR / "posthoc_candidates.csv"
    write_csv(
        path,
        candidates,
        [
            "qid",
            "complexity_class",
            "question",
            "runs",
            "silently_wrong_share",
            "alternative_reading",
            "note",
        ],
    )
    print(
        f"{len(candidates)} questions with at least {threshold:.0%} silently wrong runs -> {path.relative_to(ROOT)}"
    )
    print(
        "look at their wrong answers; set alternative_reading = 1 where a genuine second reading explains them, "
        "else 0; then: uv run python analysis/analyze.py --exclude results/ambiguity_review/posthoc_candidates.csv"
    )


def main():
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("forms").add_argument("--force", action="store_true")
    commands.add_parser("models").add_argument("--mock", action="store_true")
    commands.add_parser("merge").add_argument("--force", action="store_true")
    commands.add_parser("summary")
    recheck = commands.add_parser("recheck")
    recheck.add_argument("qids", nargs="+")
    recheck.add_argument("--mock", action="store_true")
    commands.add_parser("posthoc")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")  # API keys of the model readers
    review_config = load_review_config()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    {
        "forms": cmd_forms,
        "models": cmd_models,
        "merge": cmd_merge,
        "summary": cmd_summary,
        "recheck": cmd_recheck,
        "posthoc": cmd_posthoc,
    }[args.command](args, review_config)


if __name__ == "__main__":
    main()
