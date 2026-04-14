def format_list(items):
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def generate_clause_meanings(parsed_data: dict):
    clause_meanings = []

    if parsed_data.get("selected_columns"):
        clause_meanings.append({
            "clause": "SELECT",
            "meaning": f"This clause chooses the columns to return: {', '.join(parsed_data['selected_columns'])}."
        })

    if parsed_data.get("from_table"):
        table_text = parsed_data["from_table"]
        if parsed_data.get("from_alias"):
            table_text += f" (alias: {parsed_data['from_alias']})"
        clause_meanings.append({
            "clause": "FROM",
            "meaning": f"This clause tells SQL to start reading data from the table `{table_text}`."
        })

    for join in parsed_data.get("joins", []):
        clause_meanings.append({
            "clause": join["join_type"],
            "meaning": (
                f"This join connects table `{join['table']}`"
                f"{f' (alias: {join['alias']})' if join.get('alias') else ''} "
                f"using the condition `{join['condition']}`."
            )
        })

    if parsed_data.get("where_condition"):
        clause_meanings.append({
            "clause": "WHERE",
            "meaning": f"This filters rows using the condition `{parsed_data['where_condition']}`."
        })

    if parsed_data.get("group_by"):
        clause_meanings.append({
            "clause": "GROUP BY",
            "meaning": f"This groups rows based on: {', '.join(parsed_data['group_by'])}."
        })

    if parsed_data.get("having_condition"):
        clause_meanings.append({
            "clause": "HAVING",
            "meaning": f"This filters grouped results using `{parsed_data['having_condition']}`."
        })

    if parsed_data.get("order_by"):
        clause_meanings.append({
            "clause": "ORDER BY",
            "meaning": f"This sorts the final result using: {', '.join(parsed_data['order_by'])}."
        })

    return clause_meanings


def generate_beginner_explanation(parsed_data: dict):
    parts = []

    if parsed_data.get("from_table"):
        parts.append(f"starts by reading data from the `{parsed_data['from_table']}` table")

    if parsed_data.get("joins"):
        join_tables = [join["table"] for join in parsed_data["joins"]]
        parts.append(f"then connects it with {format_list([f'`{t}`' for t in join_tables])}")

    if parsed_data.get("where_condition"):
        parts.append(f"filters the rows using `{parsed_data['where_condition']}`")

    if parsed_data.get("group_by"):
        parts.append(f"groups the data by {format_list([f'`{g}`' for g in parsed_data['group_by']])}")

    if parsed_data.get("having_condition"):
        parts.append(f"keeps only grouped results matching `{parsed_data['having_condition']}`")

    if parsed_data.get("order_by"):
        parts.append(f"sorts the result using {format_list([f'`{o}`' for o in parsed_data['order_by']])}")

    if parsed_data.get("selected_columns"):
        parts.append(f"and finally returns {format_list([f'`{c}`' for c in parsed_data['selected_columns']])}")

    if not parts:
        return "This query could not be explained clearly."

    return "This query " + ", ".join(parts) + "."


def generate_technical_explanation(parsed_data: dict):
    lines = []

    if parsed_data.get("from_table"):
        lines.append(f"The base dataset is taken from `{parsed_data['from_table']}`.")

    for join in parsed_data.get("joins", []):
        lines.append(
            f"A `{join['join_type']}` is applied on `{join['table']}` using `{join['condition']}`."
        )

    if parsed_data.get("where_condition"):
        lines.append(f"Row-level filtering is applied through WHERE: `{parsed_data['where_condition']}`.")

    if parsed_data.get("group_by"):
        lines.append(f"Aggregation grouping is performed on: {', '.join(parsed_data['group_by'])}.")

    if parsed_data.get("having_condition"):
        lines.append(f"Post-group filtering is applied through HAVING: `{parsed_data['having_condition']}`.")

    if parsed_data.get("order_by"):
        lines.append(f"The final output is sorted using ORDER BY on: {', '.join(parsed_data['order_by'])}.")

    if parsed_data.get("selected_columns"):
        lines.append(f"The final projection returns: {', '.join(parsed_data['selected_columns'])}.")

    return " ".join(lines) if lines else "No technical explanation available."


def generate_interview_explanation(parsed_data: dict):
    lines = [
        "This query demonstrates understanding of SQL data retrieval and result shaping."
    ]

    if parsed_data.get("joins"):
        lines.append(
            f"It uses {len(parsed_data['joins'])} join(s), showing relational table mapping knowledge."
        )

    if parsed_data.get("where_condition"):
        lines.append("It applies row-level filtering before final output generation.")

    if parsed_data.get("group_by"):
        lines.append("It includes grouping logic suitable for reporting and aggregation scenarios.")

    if parsed_data.get("having_condition"):
        lines.append("The HAVING clause shows understanding of filtering aggregated results.")

    if parsed_data.get("order_by"):
        lines.append("The ORDER BY clause improves readability by controlling final result ordering.")

    if parsed_data.get("selected_columns"):
        lines.append("It returns only required columns instead of unnecessary data.")

    return " ".join(lines)


def generate_query_purpose(parsed_data: dict):
    selected = parsed_data.get("selected_columns", [])
    from_table = parsed_data.get("from_table")
    joins = parsed_data.get("joins", [])
    where_condition = parsed_data.get("where_condition")
    group_by = parsed_data.get("group_by")
    having_condition = parsed_data.get("having_condition")
    order_by = parsed_data.get("order_by")

    summary = []

    if selected:
        summary.append(f"fetches {', '.join(selected)}")

    if from_table:
        summary.append(f"from `{from_table}`")

    if joins:
        join_tables = ", ".join([f"`{j['table']}`" for j in joins])
        summary.append(f"by joining {join_tables}")

    if where_condition:
        summary.append(f"with row filtering on `{where_condition}`")

    if group_by:
        grouped_cols = ", ".join([f"`{g}`" for g in group_by])
        summary.append(f"grouped by {grouped_cols}")

    if having_condition:
        summary.append(f"filtered again using HAVING `{having_condition}`")

    if order_by:
        order_cols = ", ".join([f"`{o}`" for o in order_by])
        summary.append(f"and sorted by {order_cols}")

    if not summary:
        return "This query retrieves data."

    return "This query " + " ".join(summary) + "."


def generate_difficulty(parsed_data: dict):
    score = 0

    if parsed_data.get("joins"):
        score += len(parsed_data["joins"]) * 2
    if parsed_data.get("where_condition"):
        score += 1
    if parsed_data.get("group_by"):
        score += 2
    if parsed_data.get("having_condition"):
        score += 2
    if parsed_data.get("order_by"):
        score += 1

    if score <= 1:
        return {"level": "Easy", "score": score}
    if score <= 4:
        return {"level": "Medium", "score": score}
    return {"level": "Hard", "score": score}


def generate_warnings(parsed_data: dict):
    warnings = []

    if parsed_data.get("joins"):
        warnings.append("Uses JOIN logic")
    if parsed_data.get("group_by"):
        warnings.append("Uses aggregation grouping")
    if parsed_data.get("having_condition"):
        warnings.append("Uses HAVING filter")
    if parsed_data.get("order_by"):
        warnings.append("Uses output sorting")
    if len(parsed_data.get("selected_columns", [])) > 5:
        warnings.append("Returns many columns")

    return warnings


def generate_schema_overview(parsed_data: dict):
    tables = []
    aliases = {}

    if parsed_data.get("from_table"):
        tables.append(parsed_data["from_table"])
        if parsed_data.get("from_alias"):
            aliases[parsed_data["from_table"]] = parsed_data["from_alias"]

    for join in parsed_data.get("joins", []):
        tables.append(join["table"])
        if join.get("alias"):
            aliases[join["table"]] = join["alias"]

    return {
        "tables": tables,
        "aliases": aliases
    }


def generate_explanations(parsed_data: dict):
    return {
        "purpose": generate_query_purpose(parsed_data),
        "beginner": generate_beginner_explanation(parsed_data),
        "technical": generate_technical_explanation(parsed_data),
        "interview": generate_interview_explanation(parsed_data),
        "clauses": generate_clause_meanings(parsed_data),
        "difficulty": generate_difficulty(parsed_data),
        "warnings": generate_warnings(parsed_data),
        "schema": generate_schema_overview(parsed_data),
    }