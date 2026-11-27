
import sqlite3

from src.database import get_connection


def save_query(query_name, sql_query):
    """
    Save a SQL query with a custom name.
    """

    if not isinstance(query_name, str) or not query_name.strip():
        raise ValueError("Query name cannot be empty.")

    if not isinstance(sql_query, str) or not sql_query.strip():
        raise ValueError("SQL query cannot be empty.")

    query_name = query_name.strip()
    sql_query = sql_query.strip()

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO saved_queries (
                query_name,
                sql_query
            )
            VALUES (?, ?)
            """,
            (query_name, sql_query)
        )

        connection.commit()

        return {
            "query_name": query_name,
            "sql_query": sql_query
        }

    except sqlite3.IntegrityError as error:
        raise ValueError(
            f"A query named '{query_name}' already exists."
        ) from error

    finally:
        connection.close()


def get_saved_queries():
    """
    Retrieve all saved queries.
    """

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                id,
                query_name,
                sql_query,
                created_at
            FROM saved_queries
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_saved_query(query_name):
    """
    Retrieve a saved query using its name.
    """

    if not isinstance(query_name, str) or not query_name.strip():
        raise ValueError("Query name cannot be empty.")

    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT
                id,
                query_name,
                sql_query,
                created_at
            FROM saved_queries
            WHERE query_name = ?
            """,
            (query_name.strip(),)
        ).fetchone()

        if row is None:
            raise ValueError(
                f"Saved query '{query_name}' does not exist."
            )

        return dict(row)

    finally:
        connection.close()


def delete_saved_query(query_name):
    """
    Delete a saved query using its name.
    """

    if not isinstance(query_name, str) or not query_name.strip():
        raise ValueError("Query name cannot be empty.")

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM saved_queries
            WHERE query_name = ?
            """,
            (query_name.strip(),)
        )

        if cursor.rowcount == 0:
            raise ValueError(
                f"Saved query '{query_name}' does not exist."
            )

        connection.commit()

        return True

    finally:
        connection.close()
