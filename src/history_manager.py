
from src.database import get_connection


def add_query_history(
    sql_query,
    execution_status,
    error_message=None,
    execution_time=None
):
    """
    Record an executed SQL query and its execution details.
    """

    if not isinstance(sql_query, str) or not sql_query.strip():
        raise ValueError("SQL query cannot be empty.")

    if execution_status not in ("Success", "Failed"):
        raise ValueError(
            "Execution status must be Success or Failed."
        )

    if execution_time is not None and execution_time < 0:
        raise ValueError("Execution time cannot be negative.")

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO query_history (
                sql_query,
                execution_status,
                error_message,
                execution_time
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                sql_query.strip(),
                execution_status,
                error_message,
                execution_time
            )
        )

        connection.commit()

        return True

    finally:
        connection.close()


def get_query_history():
    """
    Retrieve all query history records.
    """

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                id,
                sql_query,
                execution_status,
                error_message,
                execution_time,
                executed_at
            FROM query_history
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def clear_query_history():
    """
    Delete all query history records.
    """

    connection = get_connection()

    try:
        connection.execute("DELETE FROM query_history")
        connection.commit()

        return True

    finally:
        connection.close()
