"""Build the context blocks that are inserted into the prompt templates.

- schema_ddl: CREATE TABLE statements of the six raw tables (conditions A and B)
- semantic_context: business definitions of the semantic layer as text (condition B)
- metricflow_catalog: metric and dimension names of the semantic layer (condition C)
- value_notes: the stored text values of the categorical dimensions (all conditions)

All four are built once per run of run_experiment.py from the main database
and dbt_project/models/semantic_layer.yml, so every question and model gets
exactly the same context.
"""

from pathlib import Path

import duckdb
import yaml

TABLES = ["store_sales", "date_dim", "item", "customer", "store", "promotion"]
# value notes: every value is listed for dimensions with at most MAX_LISTED_VALUES values;
# otherwise the case pattern and the EXAMPLE_VALUES alphabetically first values are shown
# (alphabetical, so that no example is chosen by hand)
MAX_LISTED_VALUES = 20
EXAMPLE_VALUES = 3


def schema_ddl(db_path, tables=TABLES, schema="main"):
    """Describe the raw tables as CREATE TABLE statements.

    Args:
        db_path (str | Path): Path of the main DuckDB file.
        tables (list[str], optional): Tables to describe. Defaults to TABLES
            (store_sales, date_dim, item, customer, store, promotion).
        schema (str, optional): Schema of the raw tables. Defaults to "main".

    Returns:
        str: One CREATE TABLE statement per table with column names and data
        types, in database column order, separated by blank lines.

    Note:
        No keys, comments, or example values are included. In condition A the
        model has to infer the joins from the column names; condition B adds
        the join paths in semantic_context. A missing table yields an empty
        CREATE TABLE statement instead of an error.
    """
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        statements = []
        for table in tables:
            # column names and types from DuckDB's catalog, in table order
            columns = connection.execute(
                "select column_name, data_type from duckdb_columns() "
                "where schema_name = ? and table_name = ? order by column_index",
                [schema, table],
            ).fetchall()
            column_lines = ",\n  ".join(
                f"{name} {data_type}" for name, data_type in columns
            )
            statements.append(f"CREATE TABLE {table} (\n  {column_lines}\n);")
        return "\n\n".join(statements)
    finally:
        connection.close()


def _load(sl_yaml):
    """Read and parse the semantic-layer YAML file.

    Args:
        sl_yaml (str | Path): Path of semantic_layer.yml.

    Returns:
        dict: The parsed YAML content.
    """
    return yaml.safe_load(Path(sl_yaml).read_text(encoding="utf-8"))


def semantic_context(sl_yaml):
    """Render the semantic-layer definitions as plain text for condition B.

    The text lists every metric with its description and how it is computed,
    every dimension with the raw table and column it comes from, and the join
    paths from store_sales to the dimension tables. The model then writes SQL on
    the raw tables using these definitions.

    Args:
        sl_yaml (str | Path): Path of semantic_layer.yml.

    Returns:
        str: The definitions text, for example
        "- revenue: <description> [sum(ss_net_paid) on store_sales]",
        "- profit_margin: <description> [net_profit / revenue]",
        "- category -> item.i_category".

    Raises:
        KeyError: If the YAML does not have the expected structure (semantic
            models under "models" with "metrics" and "columns"; ratio, derived,
            and cumulative metrics in the top-level "metrics" list).

    Note:
        Table names are derived by removing the prefixes "dim_" and "fct_"
        from the dbt model names, so they match the raw tables. The join paths
        are fixed in the code, not read from the YAML.
    """
    semantic_layer = _load(sl_yaml)
    lines = [
        "Business definitions (semantic layer). Use them when writing SQL on the raw tables.",
        "",
    ]
    lines.append("Metrics:")
    # simple metrics are defined inside the semantic model (one aggregation of one column)
    for model in semantic_layer["models"]:
        for metric in model.get("metrics", []):
            table = model["name"].replace("fct_", "")
            expression = metric.get("expr", metric["name"])
            # count_distinct is MetricFlow's name, not a SQL function: in the pilot, models copied it into their SQL
            formula = (
                f"count(distinct {expression})"
                if metric["agg"] == "count_distinct"
                else f"{metric['agg']}({expression})"
            )
            lines.append(
                f"- {metric['name']}: {metric.get('description', '')} [{formula} on {table}]"
            )
    # ratio, derived and cumulative metrics are built from other metrics
    for metric in semantic_layer.get("metrics", []):
        if metric["type"] == "ratio":
            detail = f"{metric['numerator']} / {metric['denominator']}"
        elif metric["type"] == "derived":
            detail = (
                metric["expr"]
                + "; inputs: "
                + ", ".join(
                    input_metric["name"]
                    + (
                        f" shifted by {input_metric['offset_window']} as {input_metric['alias']}"
                        if "offset_window" in input_metric
                        else ""
                    )
                    for input_metric in metric["input_metrics"]
                )
            )
        else:  # cumulative
            detail = f"cumulative {metric['input_metric']}, grain to date: {metric.get('grain_to_date', '-')}"
        lines.append(f"- {metric['name']}: {metric.get('description', '')} [{detail}]")
    # each dimension with the raw table and column it comes from
    lines += ["", "Dimensions (business name -> table.column):"]
    for model in semantic_layer["models"]:
        table = model["name"].replace("dim_", "").replace("fct_", "")
        for column in model.get("columns", []):
            if "dimension" in column:
                dimension_name = column["dimension"].get("name", column["name"])
                lines.append(f"- {dimension_name} -> {table}.{column['name']}")
    lines += [
        "",
        "Join paths:",
        "- store_sales.ss_sold_date_sk = date_dim.d_date_sk (the sales date is date_dim.d_date)",
        "- store_sales.ss_item_sk = item.i_item_sk",
        "- store_sales.ss_customer_sk = customer.c_customer_sk",
        "- store_sales.ss_store_sk = store.s_store_sk",
        "- store_sales.ss_promo_sk = promotion.p_promo_sk",
    ]
    return "\n".join(lines)


def metricflow_catalog(sl_yaml):
    """List the metrics and dimensions the model may use in a semantic-layer request.

    Args:
        sl_yaml (str | Path): Path of semantic_layer.yml.

    Returns:
        tuple[str, list[str], list[str]]: The catalog text for the condition C
        prompt; the metric names; the dimension names. Dimension names have the
        form MetricFlow expects in group_by and filters, entity__dimension (for
        example item__category), plus metric_time__day/week/month/quarter/year.

    Note:
        Only categorical dimensions are listed. build_prompts uses only the
        text; the two name lists are available for checks.
    """
    semantic_layer = _load(sl_yaml)
    metric_names = []
    # the time dimension exists for every metric, at these grains
    dimension_names = [
        "metric_time__day",
        "metric_time__week",
        "metric_time__month",
        "metric_time__quarter",
        "metric_time__year",
    ]
    lines = ["Metrics:"]
    for model in semantic_layer["models"]:
        for metric in model.get("metrics", []):
            metric_names.append(metric["name"])
            lines.append(f"- {metric['name']}: {metric.get('description', '')}")
    for metric in semantic_layer.get("metrics", []):
        metric_names.append(metric["name"])
        lines.append(f"- {metric['name']}: {metric.get('description', '')}")
    lines += ["", "Dimensions (use these exact names in group_by and filters):"]
    lines += [f"- {name}" for name in dimension_names]
    for model in semantic_layer["models"]:
        # MetricFlow names a dimension after the primary entity of its model: entity__dimension
        primary_entity = next(
            (
                column["entity"]["name"]
                for column in model.get("columns", [])
                if column.get("entity", {}).get("type") == "primary"
            ),
            None,
        )
        for column in model.get("columns", []):
            if "dimension" in column and column["dimension"]["type"] == "categorical":
                name = f"{primary_entity}__{column['dimension'].get('name', column['name'])}"
                dimension_names.append(name)
                lines.append(f"- {name}")
    return "\n".join(lines), metric_names, dimension_names


def _sql_literal(value):
    """Write a text value as an SQL string literal (single quotes doubled)."""
    return "'" + value.replace("'", "''") + "'"


def _describe_values(values):
    """Summarise the distinct values of one dimension in one line.

    Args:
        values (list[str]): Distinct non-NULL values, sorted.

    Returns:
        str: All values if there are at most MAX_LISTED_VALUES, for example
        "10 values: 'Books', 'Children', ...", otherwise the number of values,
        the case pattern, and the first EXAMPLE_VALUES values, for example
        "211 values, all upper case, for example 'AFGHANISTAN', ...".
    """
    literals = [_sql_literal(value) for value in values]
    if len(values) <= MAX_LISTED_VALUES:
        return f"{len(values)} values: " + ", ".join(literals)
    if all(value == value.upper() for value in values):
        case_pattern = "all upper case"
    elif all(value == value.lower() for value in values):
        case_pattern = "all lower case"
    else:
        case_pattern = "mixed case"
    return f"{len(values)} values, {case_pattern}, for example " + ", ".join(
        literals[:EXAMPLE_VALUES]
    )


def value_notes(db_path, sl_yaml, label="column"):
    """Describe the stored text values of every categorical dimension.

    Questions use everyday spelling ("customers born in Germany"), while the
    data store values such as 'GERMANY' or 'TN'. Without these notes a model
    would have to guess the spelling, and a wrong guess (an empty result) would
    count as an error that has nothing to do with the type of context. The notes
    contain the same values in every condition; only the name of each entry
    follows the interface of the condition.

    Args:
        db_path (str | Path): Path of the main DuckDB file. The values are read
            from the dbt views in schema sl, i.e. from the columns the semantic
            layer uses; the perturbed copy has the same sets of values.
        sl_yaml (str | Path): Path of semantic_layer.yml.
        label (str, optional): "column" names each entry table.column, as in
            the raw tables (conditions A and B, which write SQL); "dimension"
            names it entity__dimension (condition C, which writes requests).
            Defaults to "column".

    Returns:
        str: A heading and one line per categorical dimension, for example
        "- customer.c_birth_country: 211 values, all upper case, for example
        'AFGHANISTAN', 'ALAND ISLANDS', 'ALBANIA'".

    Raises:
        RuntimeError: If a dimension column cannot be read, usually because the
            dbt views are missing (run dbt build first).
    """
    if label not in ("column", "dimension"):
        raise ValueError("label must be 'column' or 'dimension'")
    semantic_layer = _load(sl_yaml)
    lines = [
        "Values in the data (text comparisons are case-sensitive; write values exactly as shown here):"
    ]
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        for model in semantic_layer["models"]:
            table = model["name"].replace("dim_", "").replace("fct_", "")
            primary_entity = next(
                (
                    column["entity"]["name"]
                    for column in model.get("columns", [])
                    if column.get("entity", {}).get("type") == "primary"
                ),
                None,
            )
            for column in model.get("columns", []):
                if (
                    "dimension" not in column
                    or column["dimension"]["type"] != "categorical"
                ):
                    continue
                try:
                    values = [
                        row[0]
                        for row in connection.execute(
                            f'select distinct cast("{column["name"]}" as varchar) from sl."{model["name"]}" '
                            f'where "{column["name"]}" is not null order by 1'
                        ).fetchall()
                    ]
                except duckdb.Error as error:
                    raise RuntimeError(
                        f"cannot read the values of {model['name']}.{column['name']}: {error}. "
                        "Run 'cd dbt_project && uv run dbt build' first."
                    ) from error
                if label == "column":
                    name = f"{table}.{column['name']}"
                else:
                    name = f"{primary_entity}__{column['dimension'].get('name', column['name'])}"
                lines.append(f"- {name}: {_describe_values(values)}")
    finally:
        connection.close()
    return "\n".join(lines)
