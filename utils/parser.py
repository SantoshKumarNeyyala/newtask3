import re


JOIN_PATTERN = re.compile(
    r"""
    (?P<join_type>INNER\s+JOIN|LEFT\s+JOIN|RIGHT\s+JOIN|FULL\s+JOIN|JOIN)
    \s+
    (?P<table>\w+)
    (?:\s+(?P<alias>\w+))?
    \s+ON\s+
    (?P<condition>.*?)
    (?=
        \s+(?:INNER\s+JOIN|LEFT\s+JOIN|RIGHT\s+JOIN|FULL\s+JOIN|JOIN|WHERE|GROUP\s+BY|ORDER\s+BY|HAVING)\b
        |$
    )
    """,
    re.IGNORECASE | re.VERBOSE | re.DOTALL
)

FROM_PATTERN = re.compile(
    r"""
    FROM
    \s+
    (?P<table>\w+)
    (?:\s+(?P<alias>\w+))?
    """,
    re.IGNORECASE | re.VERBOSE
)

SELECT_PATTERN = re.compile(
    r"""
    SELECT
    \s+
    (?P<columns>.*?)
    \s+
    FROM
    """,
    re.IGNORECASE | re.VERBOSE | re.DOTALL
)

WHERE_PATTERN = re.compile(
    r"""
    WHERE
    \s+
    (?P<condition>.*?)
    (?=
        \s+(?:GROUP\s+BY|ORDER\s+BY|HAVING)\b
        |$
    )
    """,
    re.IGNORECASE | re.VERBOSE | re.DOTALL
)

GROUP_BY_PATTERN = re.compile(
    r"""
    GROUP\s+BY
    \s+
    (?P<columns>.*?)
    (?=
        \s+(?:HAVING|ORDER\s+BY)\b
        |$
    )
    """,
    re.IGNORECASE | re.VERBOSE | re.DOTALL
)

HAVING_PATTERN = re.compile(
    r"""
    HAVING
    \s+
    (?P<condition>.*?)
    (?=
        \s+(?:ORDER\s+BY)\b
        |$
    )
    """,
    re.IGNORECASE | re.VERBOSE | re.DOTALL
)

ORDER_BY_PATTERN = re.compile(
    r"""
    ORDER\s+BY
    \s+
    (?P<columns>.*?)
    $
    """,
    re.IGNORECASE | re.VERBOSE | re.DOTALL
)


def clean_sql(sql: str) -> str:
    sql = sql.strip().rstrip(";")
    sql = re.sub(r"\s+", " ", sql)
    return sql


def split_csv_like(text: str):
    if not text:
        return []
    return [item.strip() for item in text.split(",") if item.strip()]


def validate_query(query: str):
    """
    Validate that the query is a safe SELECT query.
    Handles multiline SQL properly.
    """
    cleaned = query.strip()

    if not cleaned:
        return False, "Query cannot be empty."

    # normalize whitespace (new lines, tabs, multiple spaces)
    normalized = re.sub(r"\s+", " ", cleaned).strip()
    lowered = normalized.lower()

    if not lowered.startswith("select"):
        return False, "Only SELECT queries are allowed."

    blocked_keywords = [
        "insert", "update", "delete", "drop",
        "alter", "truncate", "create", "exec", "merge"
    ]

    for keyword in blocked_keywords:
        if re.search(rf"\b{keyword}\b", lowered):
            return False, f"Blocked keyword detected: {keyword.upper()}"

    # robust FROM check
    if not re.search(r"\bfrom\b", lowered):
        return False, "Invalid SELECT query. Missing FROM clause."

    return True, "Valid SELECT query."


def parse_query(query: str):
    normalized_query = clean_sql(query)

    parsed_data = {
        "raw_query": query,
        "normalized_query": normalized_query,
        "query_type": "UNKNOWN",
        "selected_columns": [],
        "from_table": None,
        "from_alias": None,
        "joins": [],
        "where_condition": None,
        "group_by": [],
        "having_condition": None,
        "order_by": [],
        "validation": {
            "is_valid": False,
            "message": ""
        },
        "explanation_steps": [],
    }

    is_valid, validation_message = validate_query(query)
    parsed_data["validation"]["is_valid"] = is_valid
    parsed_data["validation"]["message"] = validation_message

    if normalized_query.upper().startswith("SELECT"):
        parsed_data["query_type"] = "SELECT"

    select_match = SELECT_PATTERN.search(normalized_query)
    if select_match:
        columns_text = select_match.group("columns").strip()
        parsed_data["selected_columns"] = split_csv_like(columns_text)

    from_match = FROM_PATTERN.search(normalized_query)
    if from_match:
        parsed_data["from_table"] = from_match.group("table")
        parsed_data["from_alias"] = from_match.group("alias")

    join_matches = JOIN_PATTERN.finditer(normalized_query)
    for match in join_matches:
        join_type = match.group("join_type").upper()
        if join_type == "JOIN":
            join_type = "INNER JOIN"

        parsed_data["joins"].append({
            "join_type": join_type,
            "table": match.group("table"),
            "alias": match.group("alias"),
            "condition": match.group("condition").strip()
        })

    where_match = WHERE_PATTERN.search(normalized_query)
    if where_match:
        parsed_data["where_condition"] = where_match.group("condition").strip()

    group_by_match = GROUP_BY_PATTERN.search(normalized_query)
    if group_by_match:
        parsed_data["group_by"] = split_csv_like(group_by_match.group("columns").strip())

    having_match = HAVING_PATTERN.search(normalized_query)
    if having_match:
        parsed_data["having_condition"] = having_match.group("condition").strip()

    order_by_match = ORDER_BY_PATTERN.search(normalized_query)
    if order_by_match:
        parsed_data["order_by"] = split_csv_like(order_by_match.group("columns").strip())

    parsed_data["explanation_steps"] = generate_explanation_steps(parsed_data)

    return parsed_data


def generate_explanation_steps(parsed_data: dict):
    steps = []

    if parsed_data.get("from_table"):
        steps.append(f"Read data from `{parsed_data['from_table']}`.")

    for join in parsed_data.get("joins", []):
        steps.append(
            f"Perform `{join['join_type']}` with `{join['table']}` using `{join['condition']}`."
        )

    if parsed_data.get("where_condition"):
        steps.append(f"Apply WHERE filter `{parsed_data['where_condition']}`.")

    if parsed_data.get("group_by"):
        group_cols = ", ".join(f"`{col}`" for col in parsed_data["group_by"])
        steps.append(f"Group rows by {group_cols}.")

    if parsed_data.get("having_condition"):
        steps.append(f"Apply HAVING filter `{parsed_data['having_condition']}`.")

    if parsed_data.get("order_by"):
        order_cols = ", ".join(f"`{col}`" for col in parsed_data["order_by"])
        steps.append(f"Sort rows using ORDER BY {order_cols}.")

    if parsed_data.get("selected_columns"):
        selected_cols = ", ".join(f"`{col}`" for col in parsed_data["selected_columns"])
        steps.append(f"Return selected columns {selected_cols}.")

    if not steps:
        steps.append("Could not generate explanation for this query.")

    return steps