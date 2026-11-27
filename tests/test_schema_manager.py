
import pandas as pd
import pytest

from src import database
from src import dataset_manager
from src import schema_manager


@pytest.fixture
def test_database(tmp_path, monkeypatch):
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

    # Create sample employees table
    df = pd.DataFrame({
        "name": ["Om", "Rahul", "Priya"],
        "age": [22, 25, 24],
        "salary": [30000, 40000, 35000]
    })

    dataset_manager.import_dataset(
        df,
        "employees",
        "employees.csv"
    )

    return test_database_path


def test_get_tables(test_database):
    tables = schema_manager.get_tables()

    assert len(tables) == 1
    assert tables[0]["table_name"] == "employees"
    assert tables[0]["source_filename"] == "employees.csv"
    assert tables[0]["row_count"] == 3


def test_get_table_schema(test_database):
    columns = schema_manager.get_table_schema(
        "employees"
    )

    assert len(columns) == 3

    assert columns[0]["column_name"] == "name"
    assert columns[0]["data_type"] == "TEXT"

    assert columns[1]["column_name"] == "age"
    assert columns[1]["data_type"] == "INTEGER"

    assert columns[2]["column_name"] == "salary"
    assert columns[2]["data_type"] == "INTEGER"


def test_get_table_schema_invalid_table(test_database):
    with pytest.raises(ValueError, match="does not exist"):
        schema_manager.get_table_schema(
            "unknown_table"
        )


def test_get_table_schema_empty_name(test_database):
    with pytest.raises(ValueError, match="cannot be empty"):
        schema_manager.get_table_schema("")


def test_get_tables_empty_database(tmp_path, monkeypatch):
    test_database_path = tmp_path / "empty_workspace.db"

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

    tables = schema_manager.get_tables()

    assert tables == []
