"""Execute SQL on a DuckDB database read-only, with a time limit and a row limit.

Used for the gold SQL and for every model query. Read-only access protects the
data against statements such as DELETE and allows several processes to read
the same file at the same time.
"""

import threading

import duckdb


class QueryError(Exception):
    """Raised when a query fails, times out, or returns too many rows."""


def run_query(db_path, sql, timeout_s=30, max_rows=10000):
    """Execute one SQL statement read-only and return its result.

    Opens a new read-only connection for every call, so no state carries over
    between runs. A timer interrupts the query after timeout_s seconds.

    Args:
        db_path (str | Path): Path of the DuckDB file (main or perturbed instance).
        sql (str): The SQL statement.
        timeout_s (float, optional): Time limit in seconds. Defaults to 30.
        max_rows (int, optional): Maximum number of result rows. Defaults to 10000.

    Returns:
        tuple[list[str], list[tuple]]: Column names and result rows (empty
        lists for a statement without a result).

    Raises:
        QueryError: With "timeout after N s", "result exceeds N rows", or the
            first line of the DuckDB error message (for example a missing table
            or a syntax error).
    """
    connection = duckdb.connect(str(db_path), read_only=True)
    # the timer calls interrupt() on the connection if the query takes too long
    timer = threading.Timer(timeout_s, connection.interrupt)
    timer.start()
    try:
        cursor = connection.execute(sql)
        columns = (
            [description[0] for description in cursor.description]
            if cursor.description
            else []
        )
        # fetch one row more than allowed, to detect results that are too large
        rows = cursor.fetchmany(max_rows + 1)
        if len(rows) > max_rows:
            raise QueryError(f"result exceeds {max_rows} rows")
        return columns, rows
    except duckdb.InterruptException as exc:
        raise QueryError(f"timeout after {timeout_s} s") from exc
    except duckdb.Error as exc:
        # the first line of DuckDB's message is enough to classify the error
        raise QueryError(str(exc).splitlines()[0]) from exc
    finally:
        timer.cancel()
        connection.close()
