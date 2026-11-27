
import sqlite3
import time
import sqlparse

from src.database import get_connection
from src.history_manager import add_query_history


def validate_query(query):
    """
    Validate SQL queries before execution.

    Only SELECT and WITH statements are allowed.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query cannot be empty.")

    statements = [
        statement
        for statement in sqlparse.split(query)
        if statement.strip()
    ]

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL statement is allowed at a time."
        )

    parsed = sqlparse.parse(statements[0])

    if not parsed:
        raise ValueError("Invalid SQL query.")

    first_keyword = parsed[0].get_type()

    if first_keyword not in ("SELECT",):
        first_token = next(
            (
                token
                for token in parsed[0].flatten()
                if not token.is_whitespace
            ),
            None
        )

        if (
            first_token is None
            or first_token.normalized.upper() != "WITH"
        ):
            raise ValueError(
                "Only SELECT and WITH queries are allowed."
            )

    return statements[0]


def execute_query(query):
    """
    Execute a validated, read-only SQL query.

    Automatically records successful and failed executions
    in the query history table.
    """

    start_time = time.perf_counter()
    connection = None

    try:
        validated_query = validate_query(query)

        connection = get_connection()

        # Enable SQLite read-only query mode.
        connection.execute("PRAGMA query_only = ON")

        cursor = connection.execute(validated_query)

        columns = [
            description[0]
            for description in cursor.description
        ] if cursor.description else []

        rows = [
            dict(row)
            for row in cursor.fetchall()
        ]

        result = {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows)
        }

        execution_time = time.perf_counter() - start_time

        # Record successful execution.
        try:
            add_query_history(
                query,
                "Success",
                execution_time=execution_time
            )
        except Exception:
            pass

        return result

    except Exception as error:

        execution_time = time.perf_counter() - start_time

        # Record failed execution when the input is a non-empty string.
        if isinstance(query, str) and query.strip():
            try:
                add_query_history(
                    query,
                    "Failed",
                    error_message=str(error),
                    execution_time=execution_time
                )
            except Exception:
                pass

        if isinstance(error, sqlite3.Error):
            raise ValueError(
                f"SQL execution error: {error}"
            ) from error

        raise

    finally:
        if connection is not None:
            connection.close()
