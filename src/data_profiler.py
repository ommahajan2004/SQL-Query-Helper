
import pandas as pd

from src.database import get_connection


def profile_dataset(table_name):
    """
    Generate a data profile for an imported SQLite table.

    Includes:
    - Total rows and columns
    - Missing values
    - Duplicate rows
    - Unique values
    - Column data types
    - Basic numerical statistics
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

        # Safely quote the table identifier
        quoted_table_name = '"' + table_name.replace('"', '""') + '"'

        # Load the table into a DataFrame
        df = pd.read_sql_query(
            f"SELECT * FROM {quoted_table_name}",
            connection
        )

        # Basic dataset information
        total_rows = len(df)
        total_columns = len(df.columns)

        # Count duplicate rows
        duplicate_rows = int(df.duplicated().sum())

        # Build column-level statistics
        column_profiles = []

        for column in df.columns:
            series = df[column]

            column_profile = {
                "column_name": column,
                "data_type": str(series.dtype),
                "missing_values": int(series.isna().sum()),
                "unique_values": int(series.nunique(dropna=True))
            }

            # Add numerical statistics where applicable
            if pd.api.types.is_numeric_dtype(series):
                column_profile.update({
                    "minimum": (
                        None if series.dropna().empty
                        else float(series.min())
                    ),
                    "maximum": (
                        None if series.dropna().empty
                        else float(series.max())
                    ),
                    "average": (
                        None if series.dropna().empty
                        else float(series.mean())
                    )
                })

            column_profiles.append(column_profile)

        return {
            "table_name": table_name,
            "total_rows": total_rows,
            "total_columns": total_columns,
            "duplicate_rows": duplicate_rows,
            "columns": column_profiles
        }

    finally:
        connection.close()
