def generate_visual_data(parsed_data: dict):
    """
    Build node-edge-flow data for query visualization.
    Also generates simple SVG coordinates for table boxes and join lines.
    """
    nodes = []
    edges = []
    flow = []

    from_table = parsed_data.get("from_table")
    from_alias = parsed_data.get("from_alias")
    joins = parsed_data.get("joins", [])

    x_start = 60
    y_fixed = 90
    x_gap = 240

    if from_table:
        nodes.append({
            "id": from_table,
            "label": from_table,
            "alias": from_alias,
            "type": "source",
            "x": x_start,
            "y": y_fixed
        })
        flow.append({
            "step": 1,
            "title": "Source Table",
            "description": f"Start reading rows from `{from_table}`."
        })

    step_number = 2
    current_source = from_table
    current_x = x_start + x_gap

    for join in joins:
        table_name = join["table"]
        join_type = join["join_type"]
        alias = join.get("alias")
        condition = join["condition"]

        nodes.append({
            "id": table_name,
            "label": table_name,
            "alias": alias,
            "type": "join",
            "x": current_x,
            "y": y_fixed
        })

        if current_source:
            source_node = next((n for n in nodes if n["id"] == current_source), None)
            target_node = next((n for n in nodes if n["id"] == table_name), None)

            if source_node and target_node:
                edges.append({
                    "source": current_source,
                    "target": table_name,
                    "join_type": join_type,
                    "condition": condition,
                    "x1": source_node["x"] + 150,
                    "y1": source_node["y"] + 35,
                    "x2": target_node["x"],
                    "y2": target_node["y"] + 35
                })

        flow.append({
            "step": step_number,
            "title": join_type,
            "description": f"Join `{table_name}` using condition `{condition}`."
        })
        step_number += 1
        current_x += x_gap

    where_condition = parsed_data.get("where_condition")
    if where_condition:
        flow.append({
            "step": step_number,
            "title": "Filter Rows",
            "description": f"Apply WHERE condition `{where_condition}`."
        })
        step_number += 1

    selected_columns = parsed_data.get("selected_columns", [])
    if selected_columns:
        column_text = ", ".join(selected_columns)
        flow.append({
            "step": step_number,
            "title": "Select Columns",
            "description": f"Return only `{column_text}`."
        })

    svg_width = max(900, 120 + len(nodes) * x_gap)
    svg_height = 240

    return {
        "nodes": nodes,
        "edges": edges,
        "flow": flow,
        "svg_width": svg_width,
        "svg_height": svg_height
    }