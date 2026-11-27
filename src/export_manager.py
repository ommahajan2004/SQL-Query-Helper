
import pandas as pd
from pathlib import Path


def export_query_results(results, filename, file_format):
    """
    Export SQL query results into CSV or Excel format.

    Parameters:
        results: Dictionary returned by execute_query()
        filename: Output file path
        file_format: csv or excel

    Returns:
        Path of the exported file.
    """

    if not isinstance(results, dict):
        raise ValueError("Invalid query results.")

    if "columns" not in results or "rows" not in results:
        raise ValueError("Query results must contain columns and rows.")

    columns = results["columns"]
    rows = results["rows"]

    if not isinstance(columns, list) or not isinstance(rows, list):
        raise ValueError("Invalid query result structure.")

    df = pd.DataFrame(rows, columns=columns)

    file_format = str(file_format).lower().strip()

    output_path = Path(filename)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if file_format == "csv":
        output_path = output_path.with_suffix(".csv")
        df.to_csv(output_path, index=False)

    elif file_format in ("excel", "xlsx"):
        output_path = output_path.with_suffix(".xlsx")
        df.to_excel(output_path, index=False, engine="openpyxl")

    else:
        raise ValueError(
            "Unsupported export format. Use CSV or Excel."
        )

    return output_path
