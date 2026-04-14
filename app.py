from flask import Flask, render_template, request, session, Response, redirect, url_for
from io import StringIO
import csv
import math

from utils.db import execute_select_query
from utils.parser import parse_query
from utils.visualizer import generate_visual_data
from utils.explainer import generate_explanations

app = Flask(__name__)
app.secret_key = "sql_visualizer_secret_key"

ROWS_PER_PAGE = 5


def add_to_history(query: str):
    history = session.get("query_history", [])

    if query in history:
        history.remove(query)

    history.insert(0, query)
    history = history[:5]
    session["query_history"] = history


def add_to_favorites(query: str):
    favorites = session.get("favorite_queries", [])

    if query not in favorites:
        favorites.insert(0, query)

    favorites = favorites[:10]
    session["favorite_queries"] = favorites


def paginate_rows(rows, page, rows_per_page=ROWS_PER_PAGE):
    total_rows = len(rows)
    total_pages = max(1, math.ceil(total_rows / rows_per_page))

    if page < 1:
        page = 1
    if page > total_pages:
        page = total_pages

    start = (page - 1) * rows_per_page
    end = start + rows_per_page
    paginated_rows = rows[start:end]

    return paginated_rows, total_pages, page


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        query = request.form.get("query", "").strip()
        add_to_history(query)

        try:
            columns, rows = execute_select_query(query)
            parsed_data = parse_query(query)
            visual_data = generate_visual_data(parsed_data)
            explanations = generate_explanations(parsed_data)

            session["last_query"] = query
            session["last_columns"] = columns
            session["last_rows"] = [list(row) for row in rows]

            page = int(request.args.get("page", 1))
            paginated_rows, total_pages, current_page = paginate_rows(session["last_rows"], page)

            return render_template(
                "result.html",
                query=query,
                columns=columns,
                rows=paginated_rows,
                parsed_data=parsed_data,
                visual_data=visual_data,
                explanations=explanations,
                history=session.get("query_history", []),
                favorites=session.get("favorite_queries", []),
                current_page=current_page,
                total_pages=total_pages,
                error=None
            )

        except Exception as e:
            parsed_data = parse_query(query) if query.lower().startswith("select") else {}
            visual_data = generate_visual_data(parsed_data) if parsed_data else {}
            explanations = generate_explanations(parsed_data) if parsed_data else {}

            return render_template(
                "result.html",
                query=query,
                columns=[],
                rows=[],
                parsed_data=parsed_data,
                visual_data=visual_data,
                explanations=explanations,
                history=session.get("query_history", []),
                favorites=session.get("favorite_queries", []),
                current_page=1,
                total_pages=1,
                error=str(e)
            )

    return render_template(
        "index.html",
        history=session.get("query_history", []),
        favorites=session.get("favorite_queries", [])
    )


@app.route("/result", methods=["GET"])
def show_result():
    query = session.get("last_query")
    columns = session.get("last_columns", [])
    rows = session.get("last_rows", [])

    if not query:
        return redirect(url_for("index"))

    parsed_data = parse_query(query)
    visual_data = generate_visual_data(parsed_data)
    explanations = generate_explanations(parsed_data)

    page = int(request.args.get("page", 1))
    paginated_rows, total_pages, current_page = paginate_rows(rows, page)

    return render_template(
        "result.html",
        query=query,
        columns=columns,
        rows=paginated_rows,
        parsed_data=parsed_data,
        visual_data=visual_data,
        explanations=explanations,
        history=session.get("query_history", []),
        favorites=session.get("favorite_queries", []),
        current_page=current_page,
        total_pages=total_pages,
        error=None
    )


@app.route("/save-favorite", methods=["POST"])
def save_favorite():
    query = request.form.get("query", "").strip()
    if query:
        add_to_favorites(query)
    return redirect(url_for("show_result"))


@app.route("/use-favorite", methods=["POST"])
def use_favorite():
    query = request.form.get("query", "").strip()
    if not query:
        return redirect(url_for("index"))

    add_to_history(query)

    try:
        columns, rows = execute_select_query(query)
        parsed_data = parse_query(query)
        visual_data = generate_visual_data(parsed_data)
        explanations = generate_explanations(parsed_data)

        session["last_query"] = query
        session["last_columns"] = columns
        session["last_rows"] = [list(row) for row in rows]

        paginated_rows, total_pages, current_page = paginate_rows(session["last_rows"], 1)

        return render_template(
            "result.html",
            query=query,
            columns=columns,
            rows=paginated_rows,
            parsed_data=parsed_data,
            visual_data=visual_data,
            explanations=explanations,
            history=session.get("query_history", []),
            favorites=session.get("favorite_queries", []),
            current_page=current_page,
            total_pages=total_pages,
            error=None
        )

    except Exception as e:
        parsed_data = parse_query(query) if query.lower().startswith("select") else {}
        visual_data = generate_visual_data(parsed_data) if parsed_data else {}
        explanations = generate_explanations(parsed_data) if parsed_data else {}

        return render_template(
            "result.html",
            query=query,
            columns=[],
            rows=[],
            parsed_data=parsed_data,
            visual_data=visual_data,
            explanations=explanations,
            history=session.get("query_history", []),
            favorites=session.get("favorite_queries", []),
            current_page=1,
            total_pages=1,
            error=str(e)
        )


@app.route("/export-csv", methods=["GET"])
def export_csv():
    query = session.get("last_query")

    if not query:
        return "No recent query available for export.", 400

    try:
        columns, rows = execute_select_query(query)

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(columns)

        for row in rows:
            writer.writerow(list(row))

        csv_content = output.getvalue()
        output.close()

        return Response(
            csv_content,
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=query_result.csv"}
        )

    except Exception as e:
        return f"CSV export failed: {str(e)}", 500


if __name__ == "__main__":
    app.run(debug=True)