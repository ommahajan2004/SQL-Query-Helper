
from src.database import get_connection


def get_tables():
    """
    Return all imported dataset tables.
    """

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                table_name,
                source_filename,
                uploaded_at,
                row_count
            FROM workspace_tables
            ORDER BY table_name
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_table_schema(table_name):
    """
    Return column information for a specific table.
    """

    if not isinstance(table_name, str) or not table_name.strip():
        raise ValueError("Table name cannot be empty.")

    connection = get_connection()

    try:
        # Verify that the table exists in workspace metadata
        table = connection.execute(
            """
            SELECT table_name
            FROM workspace_tables
            WHERE table_name = ?
            """,
            (table_name,)
        ).fetchone()

        if table is None:
            raise ValueError(
                f"Table '{table_name}' does not exist."
            )

        # PRAGMA table_info does not support parameter placeholders
        # Quote the identifier safely.
        quoted_table_name = '"' + table_name.replace('"', '""') + '"'

        columns = connection.execute(
            f"PRAGMA table_info({quoted_table_name})"
        ).fetchall()

        return [
            {
                "column_name": column["name"],
                "data_type": column["type"],
                "not_null": bool(column["notnull"]),
                "primary_key": bool(column["pk"])
            }
            for column in columns
        ]

    finally:
        connection.close()
