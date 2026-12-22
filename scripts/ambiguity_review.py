"""Ambiguity review of the question set (Step 8 of the step-by-step guide).

Design: two model readers read all questions; several people each read a random
sample, stratified by complexity class. The samples do not overlap as long as
people x questions is at most the size of the question set; beyond that,
questions are read by a second (third, ...) person. No reader sees gold SQL,
reference requests, classes, or other metadata. The author compares
every reading with the gold SQL, decides which questions have a genuine second
reading, rewrites them, and reports the counts. Two deliberately unclear control
questions are mixed into every form; they show whether a reader notices
ambiguity at all, which matters most when no real ambiguity is found.

Usage (from the repository root):
  uv run python scripts/ambiguity_review.py forms --people 4 --questions 20   # forms and key file
  uv run python scripts/ambiguity_review.py models [--mock]    # model readers read the full form
  uv run python scripts/ambiguity_review.py merge              # one sheet for the author's decisions; repeat for late forms
  uv run python scripts/ambiguity_review.py summary            # counts, agreement, estimated share (also without people)
  uv run python scripts/ambiguity_review.py recheck Q12 Q30    # model readers read rewritten questions
  uv run python scripts/ambiguity_review.py posthoc            # after the runs: candidates for the sensitivity analysis

A second round after questions were rewritten: forms --force, models, merge, summary. The model
readers read only the rewritten questions again, and merge archives the first round.

Inputs: questions/questions.csv, questions/review_packet.md (instructions and
definitions: sent to the people, and the prompt of the model readers),
config/ambiguity_review.yaml (seed, people, sample size, model readers), .env (keys).
All outputs go to results/ambiguity_review/.
"""

import argparse
import csv
import json
import math
import random
import re
import shutil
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
# the columns the author fills in for every question in decisions.csv
DECISION_FIELDS = ["ambiguous", "pattern", "action", "note"]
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
    """Read config/ambiguity_review.yaml (seed, people, sample_size, batch_size, posthoc_threshold, readers)."""
    return yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))


def read_csv(path):
    """Read a CSV file into a list of dicts (empty list if the file does not exist)."""
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def read_edited_csv(path):
    """Read a CSV that was edited by hand; accepts comma or semicolon and UTF-8 or the Windows code page.

    Excel with German settings saves CSV files with semicolons and often not in
    UTF-8; such a form must not be lost or read as empty.
    """
    if not path.exists():
        return []
    content = path.read_bytes()
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("cp1252")
    header = text.split("\n", 1)[0]
    delimiter = ";" if header.count(";") > header.count(",") else ","
    return list(csv.DictReader(text.splitlines(keepends=True), delimiter=delimiter))


def write_csv(path, rows, fields):
    """Write a list of dicts to a CSV file with the given columns."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def plain_text(text):
    """Letters and digits only: ignores changes a spreadsheet program can make to quotes, spaces, and umlauts."""
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def names_other_reading(text):
    """True if a reader named another reading, False for "none", "-", or an empty field."""
    return (
        re.match(
            r"(none\b|no other\b|n/?a\b|keine?\b|nein\b|no$|[^a-z0-9]*$)",
            (text or "").strip().lower(),
        )
        is None
    )


def draw_samples(qids_by_class, people, sample_size, rng):
    """Draw one stratified random sample per person, with as little overlap as possible.

    All questions are put into one circular sequence in which the classes are
    spread evenly and the order within a class is random. Every person gets the
    next sample_size questions of the sequence. So each sample has the classes in
    about the proportion of the whole set, no person gets a question twice, and
    the number of people per question differs by at most one: no question is read
    twice before every question has been read once.

    Args:
        qids_by_class (dict[str, list[str]]): Question ids per complexity class.
        people (int): Number of people.
        sample_size (int): Questions per person (at most the number of questions).
        rng (random.Random): Seeded generator.

    Returns:
        dict[str, list[str]]: {"human_1": [qid, ...], ...}.
    """
    positions = []
    for name in sorted(qids_by_class):
        pool = sorted(qids_by_class[name])
        rng.shuffle(pool)
        offset = rng.random()  # random start per class, equal distances after it
        positions += [
            ((index + offset) / len(pool), name, qid) for index, qid in enumerate(pool)
        ]
    sequence = [qid for _, _, qid in sorted(positions)]
    return {
        f"human_{person + 1}": [
            sequence[(person * sample_size + step) % len(sequence)]
            for step in range(sample_size)
        ]
        for person in range(people)
    }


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
            f"{key_path} exists; answers refer to it. Use --force to create new forms."
        )
    returned = sorted(path.name for path in OUTPUT_DIR.glob("answers_human_*.csv"))
    if returned:  # the new forms contain other questions per person
        raise SystemExit(
            f"answers of people exist ({', '.join(returned)}); move them away before creating new forms"
        )
    questions = load_questions(load_config())
    people = review_config.get("people", 2) if args.people is None else args.people
    sample_size = (
        review_config.get("sample_size", 30)
        if args.questions is None
        else args.questions
    )
    if people < 1 or not 1 <= sample_size <= len(questions):
        raise SystemExit(
            f"--people must be at least 1 and --questions between 1 and {len(questions)}"
        )
    rng = random.Random(review_config["seed"])
    # one random order for all questions and the controls; review ids follow that order. This comes
    # before the samples are drawn, so the ids do not depend on the number of people or questions
    items = [
        (question["qid"], question["question"]) for question in questions
    ] + CONTROL_QUESTIONS
    rng.shuffle(items)
    review_ids = {
        qid: f"R{number:02d}" for number, (qid, _) in enumerate(items, start=1)
    }
    qids_by_class = defaultdict(list)
    for question in questions:
        qids_by_class[question["complexity_class"]].append(question["qid"])
    samples = draw_samples(qids_by_class, people, sample_size, rng)
    control_ids = {qid for qid, _ in CONTROL_QUESTIONS}
    key = [
        {
            "review_id": review_ids[qid],
            "qid": qid,
            "control": int(qid in control_ids),
            "human_reader": " ".join(
                person
                for person, qids in samples.items()
                if qid in control_ids or qid in qids
            ),
        }  # the controls go to everybody
        for qid, _ in items
    ]
    text_by_qid = dict(items)
    form_fields = ["review_id", "question"] + FIELDS
    model_form = [
        {"review_id": entry["review_id"], "question": text_by_qid[entry["qid"]]}
        for entry in key
    ]
    report_model_answers(model_form, review_config)
    write_csv(key_path, key, ["review_id", "qid", "control", "human_reader"])
    write_csv(OUTPUT_DIR / "form_models.csv", model_form, form_fields)
    for old_form in OUTPUT_DIR.glob(
        "form_human_*.csv"
    ):  # forms of an earlier call with more people
        old_form.unlink()
    for person in samples:
        rows = EXAMPLES + [
            {"review_id": entry["review_id"], "question": text_by_qid[entry["qid"]]}
            for entry in key
            if person in entry["human_reader"].split()
        ]
        write_csv(OUTPUT_DIR / f"form_{person}.csv", rows, form_fields)
    readings = Counter(qid for qids in samples.values() for qid in qids)
    times = Counter(readings.values())
    print(
        f"key: {len(key)} entries ({len(control_ids)} controls); {people} people x {sample_size} questions "
        "plus the controls"
    )
    print(
        f"questions read by a person if every form comes back: {len(readings)} of {len(questions)} ("
        + ", ".join(f"{count} by {number}" for number, count in sorted(times.items()))
        + ")"
    )
    class_of = {question["qid"]: question["complexity_class"] for question in questions}
    for person, qids in samples.items():
        per_class = Counter(class_of[qid] for qid in qids)
        print(
            f"  {person}: "
            + ", ".join(f"{name} {per_class[name]}" for name in qids_by_class)
        )
    print(
        f"send each form_human_<n>.csv with {PACKET_PATH.relative_to(ROOT)} to one person; save the returned form "
        "as answers_human_<n>.csv in the same folder"
    )


def report_model_answers(model_form, review_config):
    """Say whether finished answers of the model readers still belong to the ids and wordings of the new form."""
    current = {row["review_id"]: row["question"] for row in model_form}
    for alias in review_config["readers"]:
        answers = read_csv(OUTPUT_DIR / f"answers_{alias}.csv")
        if not answers:
            continue
        changed = [
            row["review_id"]
            for row in answers
            if current.get(row["review_id"]) != row["question"]
        ]
        if changed:
            print(
                f"{alias}: {len(changed)} of {len(answers)} finished answers belong to an earlier wording "
                f"({', '.join(changed[:8])}{' ...' if len(changed) > 8 else ''}); run 'models': it reads only "
                "these questions again"
            )
        else:
            print(
                f"{alias}: all {len(answers)} finished answers stay valid (same ids and wording)"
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
        wording = dict(items)
        finished = read_csv(path)
        # an answer counts only for the wording that was read; a reworded question is read again
        outdated = [
            row
            for row in finished
            if wording.get(row[id_field], row["question"]) != row["question"]
        ]
        rows = [row for row in finished if row not in outdated]
        fields = [id_field, "question"] + FIELDS + ["model", "timestamp"]
        if outdated:
            archive = path.with_name(f"{path.stem}_earlier_wording.csv")
            write_csv(archive, read_csv(archive) + outdated, fields)
            write_csv(path, rows, fields)
            print(
                f"  {alias}: {len(outdated)} answers belong to an earlier wording -> {archive.name}; "
                "reading these questions again"
            )
        done = {row[id_field] for row in rows}
        todo = [item for item in items if item[0] not in done]
        if not todo:
            print(f"  {alias}: all {len(items)} questions already answered")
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
            write_csv(path, rows, fields)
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


def natural_order(name):
    """Sort key that puts human_10 after human_2."""
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", name)]


def returned_forms(form_texts):
    """Read all returned forms (answers_human_<n>.csv) and check them against the form that was sent.

    Args:
        form_texts (dict[str, str]): {review_id: question text} of the current forms.

    Returns:
        dict[str, dict[str, dict]]: {person: {review_id: answer}}; rows without any entry are left out,
        because an empty row means "not read", not "nothing found".
    """
    people = {}
    for path in sorted(
        OUTPUT_DIR.glob("answers_human_*.csv"),
        key=lambda path: natural_order(path.stem),
    ):
        person = path.stem.removeprefix("answers_")
        rows = [
            row
            for row in read_edited_csv(path)
            if not (row.get("review_id") or "").startswith("Example")
        ]
        if not rows or "review_id" not in rows[0] or "measured" not in rows[0]:
            raise SystemExit(
                f"{path.name}: the columns review_id, question, measured, ... were not found"
            )
        read, empty, wrong = {}, [], []
        for row in rows:
            review_id = (row["review_id"] or "").strip()
            if not review_id:
                continue
            if not any((row.get(field) or "").strip() for field in FIELDS):
                empty.append(review_id)
            elif review_id not in form_texts or plain_text(
                row.get("question")
            ) != plain_text(form_texts[review_id]):
                wrong.append(review_id)
            else:
                read[review_id] = row
        people[person] = read
        print(
            f"{person}: {len(read)} answers"
            + (f"; {len(empty)} rows left empty" if empty else "")
        )
        if wrong:
            print(
                f"  WARNING {person}: {len(wrong)} answers ignored, id or question text does not match the form: "
                + ", ".join(wrong)
            )
    return people


def slot_names(count):
    """Names of the column groups for the first, second, ... person who read a question."""
    ordinals = ["", "second_", "third_"]
    return [
        (ordinals[number] if number < len(ordinals) else f"{number + 1}th_") + "human"
        for number in range(count)
    ]


def cmd_merge(args, review_config):
    """Put every reading next to the gold SQL, with empty columns for the author's decisions.

    Can be repeated when a form comes back late: flags and decisions already
    entered are kept as long as the reading and the wording they refer to are the
    same. If questions were reworded since the last merge, the earlier sheet and
    summary are archived as one round (decisions_round1.csv, summary_round1.md).
    """
    path = OUTPUT_DIR / "decisions.csv"
    key = read_csv(OUTPUT_DIR / "key.csv")
    if not key:
        raise SystemExit("run 'forms' first")
    form_texts = {
        row["review_id"]: row["question"]
        for row in read_csv(OUTPUT_DIR / "form_models.csv")
    }
    questions = {
        question["qid"]: question for question in load_questions(load_config())
    }
    people = returned_forms(form_texts)
    sent = sorted(
        {person for entry in key for person in entry["human_reader"].split()}
        - {"both"},
        key=natural_order,
    )
    missing_forms = [person for person in sent if person not in people]
    if missing_forms:
        print(
            f"note: no answers from {', '.join(missing_forms)}; their questions count as not read by them"
        )
    answers = {}
    for alias in review_config["readers"]:
        finished = read_csv(OUTPUT_DIR / f"answers_{alias}.csv")
        if not finished:
            print(f"note: answers_{alias}.csv not found; its columns stay empty")
            continue
        # a reading belongs to the wording that was read, never to a later one
        answers[alias] = {
            row["review_id"]: row
            for row in finished
            if form_texts.get(row["review_id"]) == row["question"]
        }
        others = sum(
            names_other_reading(row["other_reading"]) for row in answers[alias].values()
        )
        print(
            f"{alias}: {len(answers[alias])} of {len(key)} readings, {others} of them name another reading"
        )
        if len(answers[alias]) < len(key):
            print(
                f"  {len(key) - len(answers[alias])} questions have no answer for the current wording: run 'models' "
                "(it reads only these)"
            )
    existing = read_edited_csv(path)
    archive_round(existing, form_texts)
    previous = [] if args.force else existing
    kept_flags, kept_decisions = previous_entries(
        previous, list(review_config["readers"])
    )
    if path.exists():
        shutil.copy(path, OUTPUT_DIR / "decisions_backup.csv")

    def reading_columns(prefix, answer, review_id, reader):
        """The columns of one reader; keeps an earlier flag if the reading is unchanged."""
        reading = reading_text(answer) if answer else ""
        other = (answer or {}).get("other_reading", "")
        return {
            f"{prefix}_reading": reading,
            f"{prefix}_other": other,
            f"{prefix}_natural": (answer or {}).get("natural_wording", ""),
            f"{prefix}_names_other": int(names_other_reading(other)) if answer else "",
            f"{prefix}_flag": kept_flags.get(
                (review_id, reader, plain_text(reading)), ""
            )
            if answer
            else "",
        }

    readers_of = {
        entry["review_id"]: [
            person for person in people if entry["review_id"] in people[person]
        ]
        for entry in key
    }
    slots = slot_names(
        max(
            [1]
            + [
                len(readers_of[entry["review_id"]])
                for entry in key
                if entry["control"] == "0"
            ]
        )
    )
    rows = []
    for entry in key:
        review_id, qid = entry["review_id"], entry["qid"]
        question = questions.get(qid, {})
        if entry["control"] == "0" and question.get("question") != form_texts.get(
            review_id
        ):
            print(
                f"note: {qid} ({review_id}) was reworded after the forms were created; the sheet shows the wording read"
            )
        # a question is one row with one column group per person; a control is one row per person
        groups = (
            [readers_of[review_id]]
            if entry["control"] == "0"
            else [[person] for person in readers_of[review_id]] or [[]]
        )
        for number, group in enumerate(groups, start=1):
            row = {
                "review_id": review_id + (f"#{number}" if number > 1 else ""),
                "qid": qid,
                "control": entry["control"],
                "complexity_class": question.get("complexity_class", "control"),
                "question": form_texts.get(review_id, ""),
                "gold_sql": question.get(
                    "gold_sql", "(control question: deliberately unclear)"
                ),
                "sl_request": question.get("sl_request", ""),
            }
            for slot, person in zip(slots, group + [None] * len(slots)):
                row[f"{slot}_reader"] = person or ""
                row.update(
                    reading_columns(
                        slot,
                        people[person][review_id] if person else None,
                        review_id,
                        person,
                    )
                )
            for alias in review_config["readers"]:
                # the models read each control once: only the first copy gets their answer
                row.update(
                    reading_columns(
                        alias,
                        answers[alias].get(review_id) if number == 1 else None,
                        review_id,
                        alias,
                    )
                )
            decision_id = (
                review_id,
                group[0] if entry["control"] == "1" and group else "",
                plain_text(row["question"]),
            )
            row.update(
                kept_decisions.get(decision_id, dict.fromkeys(DECISION_FIELDS, ""))
            )
            rows.append(row)
    fields = [
        "review_id",
        "qid",
        "control",
        "complexity_class",
        "question",
        "gold_sql",
        "sl_request",
    ]
    for slot in slots:
        fields += [
            f"{slot}_{part}"
            for part in ("reader", "reading", "other", "natural", "names_other", "flag")
        ]
    for alias in review_config["readers"]:
        fields += [
            f"{alias}_{part}"
            for part in ("reading", "other", "natural", "names_other", "flag")
        ]
    write_csv(path, rows, fields + DECISION_FIELDS)
    write_overview(rows, list(review_config["readers"]))
    if any(kept_flags.values()) or any(
        value for entry in kept_decisions.values() for value in entry.values()
    ):
        print(
            "kept the flags and decisions already entered (earlier version: decisions_backup.csv)"
        )
    print(
        f"wrote {path.relative_to(ROOT)} (all readings) and overview.md (only the questions with another reading)"
    )
    flags, decisions = missing_entries(rows, list(review_config["readers"]))
    if flags or decisions:
        print(
            f"next, by hand: {len(flags)} flags and {len(decisions)} decisions are still empty. Column <reader>_flag: "
            "1 = the reading differs from the gold SQL or names a plausible other reading, else 0. Column ambiguous: "
            "1 = genuine second reading, else 0; then pattern and action. The script cannot decide this"
        )


def archive_round(rows, form_texts):
    """Keep the decisions and the summary of a finished round when questions were reworded since then.

    Args:
        rows (list[dict]): Rows of the existing decisions.csv.
        form_texts (dict[str, str]): {review_id: question text} of the current forms.
    """
    reworded = {
        row["qid"]
        for row in rows
        if plain_text(row["question"])
        != plain_text(form_texts.get(row["review_id"].split("#")[0]))
    }
    if not reworded:
        return
    number = len(list(OUTPUT_DIR.glob("decisions_round*.csv"))) + 1
    shutil.copy(
        OUTPUT_DIR / "decisions.csv", OUTPUT_DIR / f"decisions_round{number}.csv"
    )
    if (OUTPUT_DIR / "summary.md").exists():
        shutil.move(OUTPUT_DIR / "summary.md", OUTPUT_DIR / f"summary_round{number}.md")
    print(
        f"{len(reworded)} questions were reworded since the last merge: earlier sheet kept as "
        f"decisions_round{number}.csv; these questions need new flags and decisions"
    )


def write_overview(rows, aliases):
    """Write overview.md: the questions for which at least one reader named another reading, side by side."""
    lines = [
        "# Questions for which a reader named another reading",
        "",
        "Written by `ambiguity_review.py merge`. Another reading is a hint, not a decision: check whether the "
        "words of the question really allow it.",
        "",
    ]
    count = 0
    for row in rows:
        named = [
            (row[f"{slot}_reader"], slot)
            for slot in human_slots(row)
            if row[f"{slot}_names_other"] == 1
        ]
        named += [
            (alias, alias) for alias in aliases if row[f"{alias}_names_other"] == 1
        ]
        if named:
            count += 1
            lines += [f"**{row['review_id']} / {row['qid']}:** {row['question']}", ""]
            lines += [
                f"- {reader}: {row[f'{prefix}_other']}" for reader, prefix in named
            ] + [""]
    lines.insert(4, f"{count} of {len(rows)} rows (controls included).\n")
    (OUTPUT_DIR / "overview.md").write_text("\n".join(lines), encoding="utf-8")


def missing_entries(rows, aliases):
    """Flags and decisions the author still has to enter, as two lists of names such as "R01 human_flag"."""
    flags = [
        f"{row['review_id']} {reader}_flag"
        for row in rows
        for reader in human_slots(row) + aliases
        if row[f"{reader}_reading"] and row[f"{reader}_flag"] not in ("0", "1")
    ]
    decisions = [
        f"{row['review_id']} ambiguous"
        for row in rows
        if row["control"] == "0" and row["ambiguous"] not in ("0", "1")
    ]
    return flags, decisions


def previous_entries(rows, aliases):
    """Collect the flags and decisions of an earlier decisions.csv.

    Returns:
        tuple[dict, dict]: {(review_id, reader, reading): flag} and
        {(review_id, person or "", question): decision columns}; the person is only used for the
        controls, and readings and questions are compared without punctuation and spaces.
    """
    flags, decisions = {}, {}
    for row in rows:
        review_id = row["review_id"].split("#")[0]
        for slot in human_slots(row):
            flags[
                (review_id, row[f"{slot}_reader"], plain_text(row[f"{slot}_reading"]))
            ] = row[f"{slot}_flag"]
        for alias in aliases:
            if f"{alias}_reading" in row:
                flags[(review_id, alias, plain_text(row[f"{alias}_reading"]))] = row[
                    f"{alias}_flag"
                ]
        person = row["human_reader"] if row["control"] == "1" else ""
        decisions[(review_id, person, plain_text(row["question"]))] = {
            field: row.get(field) or "" for field in DECISION_FIELDS
        }
    return flags, decisions


def human_slots(row):
    """Column groups of the people in a row of decisions.csv ("human", "second_human", ...)."""
    return [
        column.removesuffix("_reader")
        for column in row
        if column and column.endswith("human_reader")
    ]


def human_flags(row):
    """Flags of all people who read the question of this row, as {person: "0" or "1"}."""
    return {
        row[f"{slot}_reader"]: row[f"{slot}_flag"]
        for slot in human_slots(row)
        if row[f"{slot}_reading"]
    }


def cmd_summary(args, review_config):
    """Count flags and decisions, compare people with models, and estimate the share of ambiguous questions."""
    rows = read_edited_csv(OUTPUT_DIR / "decisions.csv")
    if not rows:
        raise SystemExit("run 'merge' and fill in decisions.csv first")
    models = list(review_config["readers"])
    flags, decisions = missing_entries(rows, models)
    if flags or decisions:
        readings = ", ".join(
            f"{alias} {sum(bool(row[f'{alias}_reading']) for row in rows)}"
            for alias in models
        )
        missing = flags + decisions
        raise SystemExit(
            f"The readings are complete in decisions.csv ({readings}), but your own entries are not: "
            f"{len(flags)} flags and {len(decisions)} values in 'ambiguous' are missing (0 or 1).\n"
            "First missing: "
            + ", ".join(missing[:6])
            + (" ..." if len(missing) > 6 else "")
            + "\noverview.md lists the questions for which a reader named another reading."
        )
    questions = [row for row in rows if row["control"] == "0"]
    control_rows = [row for row in rows if row["control"] == "1"]
    sent = {
        person
        for entry in read_csv(OUTPUT_DIR / "key.csv")
        for person in entry["human_reader"].split()
    } - {"both"}
    people = sorted(
        {person for row in rows for person in human_flags(row)}, key=natural_order
    )
    not_returned = sorted(sent - set(people), key=natural_order)
    lines = [
        "# Ambiguity review: summary",
        "",
        f"Questions: {len(questions)}; model readers: {', '.join(models)}; forms for people: {len(sent)} sent, "
        f"{len(people)} returned"
        + (f" (not returned: {', '.join(not_returned)})" if not_returned else "")
        + f"; stratified random samples, seed {review_config['seed']}.",
        "",
        "## Readers",
        "",
        "| Reader | Questions read | Flags | Controls noticed |",
        "|---|---:|---:|---:|",
    ]
    for reader in people + models:

        def flag_of(row):
            """Flag of this reader, or None if the reader did not read the row."""
            if reader in models:
                return row[f"{reader}_flag"] if row[f"{reader}_reading"] else None
            return human_flags(row).get(reader)

        flags = [flag_of(row) for row in questions if flag_of(row) is not None]
        controls = [flag_of(row) for row in control_rows if flag_of(row) is not None]
        lines.append(
            f"| {reader} | {len(flags)} | {flags.count('1')} | {controls.count('1')} of {len(controls)} |"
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
        "Questions reworded without a second reading (clarity, naturalness): "
        + str(
            sum(
                row["ambiguous"] == "0"
                and row["action"].strip().lower().startswith("reword")
                for row in questions
            )
        ),
    ]
    lines += earlier_rounds()
    # only questions a person really read: a form that was not returned must not count as "nothing found";
    # a question read by several people counts once
    sampled = [row for row in questions if human_flags(row)]
    if not sampled:
        lines += [
            "",
            "No form of a person has come back yet. The share of ambiguous questions and the comparison of "
            "people and models follow after the next `merge`.",
        ]
        return write_summary(lines)
    found = sum(row["ambiguous"] == "1" for row in sampled)
    low, high = wilson_interval(found, len(sampled))
    lines += [
        "",
        "## Share of ambiguous questions among the questions read by a person",
        "",
        f"{found} of {len(sampled)} different questions had a genuine second reading "
        f"({100 * found / len(sampled):.1f} %"
        + (
            f", 95 % Wilson interval {100 * low:.1f} to {100 * high:.1f} %)."
            if len(sampled) < len(questions)
            else "). Every question was read by at least one person, so this is a count, not an estimate from a "
            "sample; no interval is needed."
        ),
    ]
    several = [
        list(human_flags(row).values())
        for row in questions
        if len(human_flags(row)) > 1
    ]
    if several:
        same = sum(len(set(flags)) == 1 for flags in several)
        lines += [
            "",
            "## Agreement between people (questions read by more than one person)",
            "",
            "| Questions | all flag | none flags | they differ | same result |",
            "|---:|---:|---:|---:|---:|",
            f"| {len(several)} | {sum(set(flags) == {'1'} for flags in several)} | "
            f"{sum(set(flags) == {'0'} for flags in several)} | {len(several) - same} | "
            f"{100 * same / len(several):.0f} % |",
        ]
    lines += [
        "",
        "## People and model readers on the questions read by a person",
        "",
        "A question counts as flagged by a person if at least one person's reading was flagged.",
        "",
        "| Model reader | both flag | only person | only model | neither | ambiguous questions found by the model |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for model in models + ["any model"]:

        def model_flag(row):
            if model == "any model":
                return any(row[f"{alias}_flag"] == "1" for alias in models)
            return row[f"{model}_flag"] == "1"

        table = Counter(
            ("1" in human_flags(row).values(), model_flag(row)) for row in sampled
        )
        detected = sum(model_flag(row) for row in sampled if row["ambiguous"] == "1")
        lines.append(
            f"| {model} | {table[(True, True)]} | {table[(True, False)]} | {table[(False, True)]} | "
            f"{table[(False, False)]} | {detected} of {found} |"
        )
    return write_summary(lines)


def earlier_rounds():
    """Lines on the rounds before the questions were reworded (decisions_round1.csv, ...)."""
    lines = []
    for path in sorted(
        OUTPUT_DIR.glob("decisions_round*.csv"),
        key=lambda path: natural_order(path.stem),
    ):
        rows = [row for row in read_edited_csv(path) if row["control"] == "0"]
        rewritten = sum(row["ambiguous"] == "1" for row in rows)
        reworded = sum(
            row["ambiguous"] == "0"
            and row["action"].strip().lower().startswith("reword")
            for row in rows
        )
        lines.append(
            f"- {path.stem}: {rewritten} of {len(rows)} questions had a genuine second reading and were "
            f"rewritten; {reworded} more were reworded without one"
        )
    return ["", "Earlier rounds (previous wordings):", ""] + lines if lines else []


def write_summary(lines):
    """Save and print the summary."""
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
    forms = commands.add_parser("forms")
    forms.add_argument(
        "--people",
        type=int,
        help="number of people (default: people in the configuration, or 2)",
    )
    forms.add_argument(
        "--questions",
        type=int,
        help="questions per form (default: sample_size in the configuration)",
    )
    forms.add_argument("--force", action="store_true", help="replace existing forms")
    commands.add_parser("models").add_argument("--mock", action="store_true")
    commands.add_parser("merge").add_argument(
        "--force",
        action="store_true",
        help="drop the flags and decisions already entered",
    )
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
