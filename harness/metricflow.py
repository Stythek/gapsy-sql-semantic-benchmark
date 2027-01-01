"""Compile a semantic-layer request (JSON from the model) into SQL with the MetricFlow CLI.

Runs "mf query ... --explain", which prints the SQL that MetricFlow would execute
without executing it. The harness then runs this SQL itself on both database
instances, exactly like the SQL of conditions A and B.
"""

import os
import re
import subprocess

# colour codes that the CLI prints; removed before the output is parsed
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
# first line of the text that Python's logging module prints if it cannot write or rename a log file
LOGGING_ERROR = "--- Logging error ---"


class CompileError(Exception):
    """Raised when a request cannot be compiled (unknown metric or dimension, invalid filter, timeout)."""


def strip_logging_error(sql):
    """Cut off a logging error message that was saved behind compiled SQL.

    Until 2027-01-01, compile_request read the normal and the error output of
    MetricFlow together. If MetricFlow could not rename its log file (on Windows,
    while a parallel run has it open), the error message ended up behind the
    complete SQL. See results/protocol_changes.md.

    Args:
        sql (str): SQL of a run record.

    Returns:
        str: The SQL without the message; unchanged if there is none.
    """
    return sql.split(LOGGING_ERROR, 1)[0].strip() if LOGGING_ERROR in sql else sql


def compile_request(request, dbt_dir, compile_db, timeout_s=120):
    """Compile one semantic-layer request into SQL.

    Translates the request into command-line options of "mf query --explain"
    and runs it as a separate process in the dbt project folder.

    Args:
        request (dict): The request with "metrics" (list, required) and
            optionally "group_by" (list), "where" (list of filter expressions),
            "order_by" (list), "limit" (int), "start_time" and "end_time".
            Other keys are ignored.
        dbt_dir (Path): The dbt project folder (dbt_project/).
        compile_db (Path): Database file passed to dbt as SLB_DB_PATH; the main
            instance.
        timeout_s (float, optional): Time limit for the MetricFlow process in
            seconds. Defaults to 120.

    Returns:
        str: The generated SQL. It refers to the catalog "tpcds", so it runs
        unchanged on both instances, because both files are named tpcds.duckdb.

    Raises:
        CompileError: If the request has no metrics, MetricFlow times out,
            exits with an error, or prints no SQL. The message is MetricFlow's
            "Message:" line or the last 300 characters of its output.

    Note:
        The mf command must be on the PATH, which uv run ensures. Every call
        starts a new process and takes a few seconds.
    """
    if not request.get("metrics"):
        raise CompileError("request without metrics")
    # translate the JSON request into command-line options
    command = ["mf", "query", "--metrics", ",".join(request["metrics"]), "--explain"]
    if request.get("group_by"):
        command += ["--group-by", ",".join(request["group_by"])]
    for where_filter in request.get("where") or []:  # one --where per filter
        command += ["--where", where_filter]
    if request.get("order_by"):
        command += ["--order", ",".join(request["order_by"])]
    if request.get("limit"):
        command += ["--limit", str(int(request["limit"]))]
    if request.get("start_time"):
        command += ["--start-time", str(request["start_time"])]
    if request.get("end_time"):
        command += ["--end-time", str(request["end_time"])]
    # dbt reads the database path from SLB_DB_PATH (see dbt_project/profiles.yml);
    # UTF-8 is forced because MetricFlow prints emoji, which fail in Windows consoles
    environment = dict(
        os.environ,
        SLB_DB_PATH=str(compile_db),
        DBT_PROFILES_DIR=str(dbt_dir),
        PYTHONUTF8="1",
        PYTHONIOENCODING="utf-8",
    )
    try:
        process = subprocess.run(
            command,
            cwd=dbt_dir,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired as exc:
        raise CompileError("MetricFlow timeout") from exc
    printed = ANSI.sub("", process.stdout)
    output = printed + ANSI.sub("", process.stderr)  # both only for error messages
    # the SQL follows the line "SQL (remove --explain to see data ...)"
    if process.returncode != 0 or "SQL (remove --explain" not in printed:
        message = re.search(r"Message:\s*\n\s*(.+)", output)
        raise CompileError(
            message.group(1).strip() if message else output.strip()[-300:]
        )
    sql = printed.split("SQL (remove --explain", 1)[1].split("\n", 1)[1]
    return sql.strip()
