"""Compare a model's result set with the gold result set.

Used by evaluate.py (classification of every run) and scripts/check_questions.py.
The comparison rules are part of the measuring instrument and are frozen with
the protocol:
- numbers are compared after rounding (ints and floats alike): to six decimals
  below 10 in absolute value (ratios, growth rates), otherwise to two decimals
  (amounts, counts);
- floating-point numbers also match if they differ by at most 0.0001 percent
  (RELATIVE_TOLERANCE), so that a number stored with less precision (for example
  CAST(... AS FLOAT), about seven digits) is not counted as wrong. Integers and
  decimals are exact and must match after rounding;
- timestamps at midnight are treated as dates; NULLs only match NULLs;
- column names are ignored; the prediction may contain extra columns, as long
  as some selection of its columns reproduces the gold columns exactly;
- row order only matters if the question asks for an ordering (order_matters).
"""
import datetime as dt
import decimal
import itertools
import math
from collections import Counter

# Numbers below this absolute value are compared with six decimals, larger ones with two.
SMALL_NUMBER = 10
# Largest relative difference at which a floating-point number still counts as equal (0.0001 percent).
RELATIVE_TOLERANCE = 1e-6


def _norm(value):
    """Normalise one cell value so that equal values compare equal.

    Args:
        value (Any): A cell value as returned by DuckDB (None, bool, int, float,
            Decimal, datetime, date, str, ...).

    Returns:
        Any: None for NULL; booleans unchanged; numbers as float rounded to six
        decimals below SMALL_NUMBER and to two decimals otherwise (-0.0 becomes
        0.0); datetimes at midnight as "YYYY-MM-DD", other datetimes as ISO
        string; dates as "YYYY-MM-DD"; everything else as a string without
        leading or trailing spaces.

    Note:
        Strings keep their case: "Books" and "BOOKS" are different values.
        A number and the same number as text (5 and "5") do not match.
    """
    if value is None:
        return None
    # bool must be checked before int, because True is also an int in Python
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float, decimal.Decimal)):
        number = float(value)
        # two decimals are too coarse for ratios: growth rates of 0.0053 and 0.0066 would both be 0.01
        decimals = 6 if abs(number) < SMALL_NUMBER else 2
        return round(number, decimals) + 0.0  # + 0.0 turns -0.0 into 0.0
    # datetime is a subclass of date, so it must be checked first
    if isinstance(value, dt.datetime):
        is_midnight = value.time() == dt.time(0)
        return value.date().isoformat() if is_midnight else value.isoformat()
    if isinstance(value, dt.date):
        return value.isoformat()
    return str(value).strip()


def _rows(rows, column_positions):
    """Normalise a result set, keeping only the selected columns in the given order.

    Args:
        rows (list[tuple]): Result rows.
        column_positions (Iterable[int]): Column positions to keep, in the order to keep them.

    Returns:
        list[tuple]: One tuple of normalised values (see _norm) per row.
    """
    return [tuple(_norm(row[position]) for position in column_positions) for row in rows]


def _is_number(value):
    """True for int, float, and Decimal, but not for bool."""
    return isinstance(value, (int, float, decimal.Decimal)) and not isinstance(value, bool)


def _numbers_equal(gold_value, pred_value):
    """Check whether two numbers count as equal.

    Args:
        gold_value (int | float | Decimal): Number of the gold result.
        pred_value (int | float | Decimal): Number of the prediction.

    Returns:
        bool: True if both are equal after rounding (see _norm), or if at least
        one of them is a floating-point number and they differ by at most
        RELATIVE_TOLERANCE. Two exact numbers (int, Decimal) only match after
        rounding, so counts and sums of amounts stay exact.
    """
    if _norm(gold_value) == _norm(pred_value):
        return True
    if not (isinstance(gold_value, float) or isinstance(pred_value, float)):
        return False
    return math.isclose(float(gold_value), float(pred_value), rel_tol=RELATIVE_TOLERANCE)


def _rows_equal_with_tolerance(gold_rows, pred_rows, order_matters):
    """Compare two result sets of the same shape cell by cell, numbers with tolerance.

    Args:
        gold_rows (list[tuple]): Rows of the gold result.
        pred_rows (list[tuple]): Rows of the prediction, reduced to the selected
            columns, in the same number as gold_rows.
        order_matters (bool): Compare the rows in the given order.

    Returns:
        bool: True if all cells match: numbers by _numbers_equal, everything
        else exactly after normalisation.

    Note:
        If the order does not matter, both sides are sorted first by their labels
        (all cells that are not numbers) and then by their numbers. Rows with
        different labels are therefore never compared with each other.
    """
    def labels(row):
        # numbers are replaced by a placeholder; the type name keeps the keys sortable (None, str, bool)
        return tuple(("number", "") if _is_number(value) else (type(_norm(value)).__name__, str(_norm(value)))
                     for value in row)

    def numbers(row):
        return tuple(float(value) for value in row if _is_number(value))

    if not order_matters:
        gold_rows = sorted(gold_rows, key=lambda row: (labels(row), numbers(row)))
        pred_rows = sorted(pred_rows, key=lambda row: (labels(row), numbers(row)))
    for gold_row, pred_row in zip(gold_rows, pred_rows):
        if labels(gold_row) != labels(pred_row):
            return False
        for gold_value, pred_value in zip(gold_row, pred_row):
            if _is_number(gold_value) and not _numbers_equal(gold_value, pred_value):
                return False
    return True


def results_match(gold_rows, pred_rows, order_matters=False, max_extra_cols=6):
    """Check whether a predicted result set reproduces the gold result set.

    The prediction matches if it has the same number of rows and some ordered
    selection of its columns equals the gold columns after normalisation, or
    within RELATIVE_TOLERANCE for floating-point numbers. Every
    possible selection is tried, so column names and column order do not matter,
    and up to max_extra_cols additional columns (for example an extra key or
    label column) are tolerated.

    Args:
        gold_rows (list[tuple]): Rows of the gold SQL on one database instance.
        pred_rows (list[tuple]): Rows of the model's SQL on the same instance.
        order_matters (bool, optional): Compare rows in order (for "top 5" or
            "sorted by" questions). If False, rows are compared as a multiset:
            order is ignored, but duplicates must occur equally often.
            Defaults to False.
        max_extra_cols (int, optional): Maximum number of columns the
            prediction may have beyond the gold columns. Defaults to 6.

    Returns:
        bool: True if the prediction matches the gold result, otherwise False.
        Two empty result sets match.

    Note:
        A prediction with fewer columns than the gold result never matches.
        The number of column selections grows quickly with extra columns
        (3 gold and 9 predicted columns: 504 selections), which is why
        max_extra_cols limits them.
    """
    # different numbers of rows can never match
    if len(gold_rows) != len(pred_rows):
        return False
    if not gold_rows:
        return True
    gold_column_count = len(gold_rows[0])
    pred_column_count = len(pred_rows[0])
    # too few columns, or so many extra columns that trying all selections would be too slow
    if pred_column_count < gold_column_count or pred_column_count - gold_column_count > max_extra_cols:
        return False
    gold = _rows(gold_rows, range(gold_column_count))
    # try every ordered selection of gold_column_count columns from the prediction
    for column_positions in itertools.permutations(range(pred_column_count), gold_column_count):
        pred = _rows(pred_rows, column_positions)
        if order_matters and pred == gold:
            return True
        # Counter compares the rows as a multiset: order ignored, duplicates counted
        if not order_matters and Counter(pred) == Counter(gold):
            return True
        # second chance: the same columns, floating-point numbers compared with tolerance
        selected = [tuple(row[position] for position in column_positions) for row in pred_rows]
        if _rows_equal_with_tolerance(gold_rows, selected, order_matters):
            return True
    return False
