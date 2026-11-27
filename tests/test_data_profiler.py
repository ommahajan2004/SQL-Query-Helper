
import pandas as pd
import pytest

from src import database
from src.dataset_manager import import_dataset
from src.data_profiler import profile_dataset


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """
    Create a temporary database with sample employee data.
    """

    test_database_path = tmp_path / "test_workspace.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        test_database_path
    )

    monkeypatch.setattr(
        database,
        "DATABASE_DIR",
        tmp_path
    )

    database.initialize_database()

    df = pd.DataFrame({
        "Name": ["Alice", "Bob", "Bob", "Cara"],
        "Age": [25, None, None, 30],
        "Salary": [50000, 60000, 60000, None],
        "Department": ["HR", "IT", "IT", "HR"]
    })

    import_dataset(
        df,
        "employees",
        "employees.csv"
    )

    return test_database_path


def test_profile_dataset_summary(test_database):
    result = profile_dataset("employees")

    assert result["table_name"] == "employees"
    assert result["total_rows"] == 4
    assert result["total_columns"] == 4
    assert result["duplicate_rows"] == 1


def test_profile_missing_values(test_database):
    result = profile_dataset("employees")

    columns = {
        column["column_name"]: column
        for column in result["columns"]
    }

    assert columns["Age"]["missing_values"] == 2
    assert columns["Salary"]["missing_values"] == 1
    assert columns["Name"]["missing_values"] == 0


def test_profile_unique_values(test_database):
    result = profile_dataset("employees")

    columns = {
        column["column_name"]: column
        for column in result["columns"]
    }

    assert columns["Name"]["unique_values"] == 3
    assert columns["Age"]["unique_values"] == 2
    assert columns["Department"]["unique_values"] == 2


def test_profile_numeric_statistics(test_database):
    result = profile_dataset("employees")

    columns = {
        column["column_name"]: column
        for column in result["columns"]
    }

    assert columns["Age"]["minimum"] == 25.0
    assert columns["Age"]["maximum"] == 30.0
    assert columns["Age"]["average"] == 27.5

    assert columns["Salary"]["minimum"] == 50000.0
    assert columns["Salary"]["maximum"] == 60000.0
    assert columns["Salary"]["average"] == pytest.approx(56666.666666666664)


def test_profile_unknown_table(test_database):
    with pytest.raises(ValueError, match="does not exist"):
        profile_dataset("unknown_table")


def test_profile_empty_table_name(test_database):
    with pytest.raises(ValueError, match="cannot be empty"):
        profile_dataset("")
