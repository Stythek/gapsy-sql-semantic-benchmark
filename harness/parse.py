"""Extract SQL, semantic-layer requests, and refusals from the text of a model answer.

The prompt templates ask for SQL in a ```sql block (conditions A and B), for a
JSON request in a ```json block (condition C), and for CANNOT_ANSWER or
{"cannot_answer": ...} when a question cannot be answered.
"""

import json
import re


def is_abstention(text):
    """Detect whether the model declined to answer.

    Args:
        text (str | None): Full answer text of the model.

    Returns:
        bool: True if the text contains CANNOT_ANSWER (upper case) or the JSON
        key "cannot_answer" in double quotes, otherwise False.

    Note:
        The marker counts wherever it appears: an answer that contains SQL and
        also mentions CANNOT_ANSWER is treated as an abstention, and its SQL is
        not executed.
    """
    return bool(re.search(r"CANNOT_ANSWER|\"cannot_answer\"", text or ""))


def extract_sql(text):
    """Extract the SQL query from a model answer.

    Args:
        text (str | None): Full answer text of the model.

    Returns:
        str | None: The content of the first ```sql code block (case-
        insensitive), without surrounding spaces and trailing semicolons. If
        there is none, the first code block without a language tag that starts
        with SELECT or WITH. None if neither exists.

    Note:
        SQL written without a code block is not recognised; the run then counts
        as an error ("no SQL in answer").
    """
    # first choice: a code block marked as sql
    match = re.search(r"```sql\s*(.*?)```", text or "", re.S | re.I)
    if match:
        return match.group(1).strip().rstrip(";")
    # fallback: an unmarked code block that starts like a query
    match = re.search(r"```\s*(select.*?|with.*?)```", text or "", re.S | re.I)
    return match.group(1).strip().rstrip(";") if match else None


def extract_request(text):
    """Extract the semantic-layer request (condition C) from a model answer.

    Args:
        text (str | None): Full answer text of the model.

    Returns:
        dict | None: The parsed JSON object from the first ```json code block,
        or from the whole text if there is no such block. None if the JSON is
        invalid or is not an object (for example a list).

    Note:
        JSON in a code block without the "json" tag is not found, because the
        whole text (with the ``` fences) is then not valid JSON.
    """
    match = re.search(r"```json\s*(.*?)```", text or "", re.S | re.I)
    raw_json = match.group(1) if match else text
    try:
        request = json.loads(raw_json)
    except (json.JSONDecodeError, TypeError):  # TypeError: text is None
        return None
    return request if isinstance(request, dict) else None
