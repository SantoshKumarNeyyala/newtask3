import pyodbc
from config import Config


def get_connection():
    connection_string = (
        f"DRIVER={{{Config.DB_DRIVER}}};"
        f"SERVER={Config.DB_SERVER};"
        f"DATABASE=master;"
        f"Trusted_Connection=yes;"
    )
    return pyodbc.connect(connection_string)


def database_exists(cursor, db_name: str) -> bool:
    cursor.execute("SELECT name FROM sys.databases WHERE name = ?", (db_name,))
    return cursor.fetchone() is not None


def execute_select_query(query: str):
    cleaned = query.strip().lower()

    if not cleaned.startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    blocked_keywords = ["insert", "update", "delete", "drop", "alter", "truncate", "create", "exec", "merge"]
    for keyword in blocked_keywords:
        if keyword in cleaned:
            raise ValueError(f"Dangerous query detected: {keyword.upper()} is not allowed.")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        if not database_exists(cursor, Config.DB_DATABASE):
            raise ValueError(
                f'Database "{Config.DB_DATABASE}" does not exist. Please create it in SSMS first.'
            )

        cursor.execute(f"USE {Config.DB_DATABASE}")
        cursor.execute(query)

        if cursor.description is None:
            raise ValueError("Query executed but returned no result set.")

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()
        return columns, rows

    finally:
        cursor.close()
        conn.close()