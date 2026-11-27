
import pandas as pd
import pytest

from src.export_manager import export_query_results


@pytest.fixture
def sample_results():
    return {
        "columns": ["Name", "Age", "Salary"],
        "rows": [
            {"Name": "Alice", "Age": 25, "Salary": 50000},
            {"Name": "Bob", "Age": 30, "Salary": 60000},
            {"Name": "Charlie", "Age": 28, "Salary": 55000}
        ]
    }


def test_export_csv(tmp_path, sample_results):
    output_file = tmp_path / "results.csv"

    result = export_query_results(
        sample_results,
        output_file,
        "csv"
    )

    assert result.exists()
    assert result.suffix == ".csv"

    df = pd.read_csv(result)

    assert len(df) == 3
    assert list(df.columns) == ["Name", "Age", "Salary"]


def test_export_excel(tmp_path, sample_results):
    output_file = tmp_path / "results.xlsx"

    result = export_query_results(
        sample_results,
        output_file,
        "excel"
    )

    assert result.exists()
    assert result.suffix == ".xlsx"

    df = pd.read_excel(result)

    assert len(df) == 3
    assert list(df.columns) == ["Name", "Age", "Salary"]


def test_export_creates_directory(tmp_path, sample_results):
    output_file = tmp_path / "new_folder" / "results.csv"

    result = export_query_results(
        sample_results,
        output_file,
        "csv"
    )

    assert result.exists()
    assert result.parent.exists()


def test_export_unsupported_format(tmp_path, sample_results):
    with pytest.raises(ValueError, match="Unsupported export format"):
        export_query_results(
            sample_results,
            tmp_path / "results",
            "json"
        )


def test_export_invalid_results(tmp_path):
    with pytest.raises(ValueError, match="Invalid query results"):
        export_query_results(
            "invalid data",
            tmp_path / "results.csv",
            "csv"
        )


def test_export_missing_result_keys(tmp_path):
    with pytest.raises(ValueError, match="must contain columns and rows"):
        export_query_results(
            {"columns": ["Name"]},
            tmp_path / "results.csv",
            "csv"
        )
