import io
import re
from pathlib import Path

import pandas as pd

from src.database import get_connection



def load_dataset(file, filename):
    """
    Load a CSV or Excel file into a Pandas DataFrame.
    """

    extension = Path(filename).suffix.lower()

    # Convert raw bytes into a file-like object
    if isinstance(file, bytes):
        file = io.BytesIO(file)

    if extension == ".csv":
        df = pd.read_csv(file)

    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file)

    else:
        raise ValueError(
            "Unsupported file format. Please upload CSV or Excel files."
        )

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    if len(df.columns) == 0:
        raise ValueError("The dataset does not contain any columns.")

    return df



def validate_table_name(table_name):
    """
    Validate the SQLite table name before importing data.
    """

    if not isinstance(table_name, str):
        raise ValueError("Table name must be a string.")

    table_name = table_name.strip()

    if not table_name:
        raise ValueError("Table name cannot be empty.")

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
        raise ValueError(
            "Invalid table name. Use letters, numbers, and underscores. "
            "The name must start with a letter or underscore."
        )

    if table_name.lower() == "workspace_tables":
        raise ValueError("This table name is reserved.")

    return table_name


def import_dataset(df, table_name, source_filename):
    """
    Import a Pandas DataFrame into the SQLite database.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a Pandas DataFrame.")

    if df.empty:
        raise ValueError("Cannot import an empty dataset.")

    table_name = validate_table_name(table_name)

    connection = get_connection()

    try:
        # Check whether the table already exists
        existing_table = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = ?
            """,
            (table_name,)
        ).fetchone()

        if existing_table:
            raise ValueError(
                f"Table '{table_name}' already exists."
            )

        # Import dataset into SQLite
        df.to_sql(
            name=table_name,
            con=connection,
            if_exists="fail",
            index=False
        )

        # Save dataset information in metadata
        connection.execute(
            """
            INSERT INTO workspace_tables (
                table_name,
                source_filename,
                row_count
            )
            VALUES (?, ?, ?)
            """,
            (
                table_name,
                str(source_filename),
                len(df)
            )
        )

        connection.commit()

        return {
            "table_name": table_name,
            "source_filename": str(source_filename),
            "row_count": len(df),
            "column_count": len(df.columns)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
