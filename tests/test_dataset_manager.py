
import pandas as pd
import pytest

from src import dataset_manager
from src import database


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

    return test_database_path


def test_load_csv():
    csv_data = "name,age\nOm,22\nRahul,25"

    df = dataset_manager.load_dataset(
        csv_data.encode("utf-8"),
        "employees.csv"
    )

    assert len(df) == 2
    assert list(df.columns) == ["name", "age"]


def test_load_excel():
    import io

    original_df = pd.DataFrame({
        "name": ["Om", "Rahul"],
        "age": [22, 25]
    })

    excel_buffer = io.BytesIO()
    original_df.to_excel(excel_buffer, index=False)
    excel_buffer.seek(0)

    df = dataset_manager.load_dataset(
        excel_buffer,
        "employees.xlsx"
    )

    assert len(df) == 2
    assert list(df.columns) == ["name", "age"]


def test_unsupported_file_format():
    with pytest.raises(ValueError, match="Unsupported file format"):
        dataset_manager.load_dataset(
            b"sample data",
            "employees.txt"
        )


def test_empty_dataset():
    with pytest.raises(ValueError, match="empty"):
        dataset_manager.load_dataset(
            b"name,age\n",
            "employees.csv"
        )


def test_invalid_table_name():
    with pytest.raises(ValueError, match="Invalid table name"):
        dataset_manager.validate_table_name(
            "123 employees"
        )


def test_import_dataset(test_database):
    df = pd.DataFrame({
        "name": ["Om", "Rahul"],
        "salary": [30000, 40000]
    })

    result = dataset_manager.import_dataset(
        df,
        "employees",
        "employees.csv"
    )

    assert result["table_name"] == "employees"
    assert result["row_count"] == 2
    assert result["column_count"] == 2

    connection = database.get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM employees"
        ).fetchall()

        assert len(rows) == 2
        assert rows[0]["name"] == "Om"

    finally:
        connection.close()


def test_duplicate_table_import(test_database):
    df = pd.DataFrame({
        "name": ["Om"],
        "age": [22]
    })

    dataset_manager.import_dataset(
        df,
        "employees",
        "employees.csv"
    )

    with pytest.raises(ValueError, match="already exists"):
        dataset_manager.import_dataset(
            df,
            "employees",
            "employees_again.csv"
        )


def test_reserved_table_name():
    with pytest.raises(ValueError, match="reserved"):
        dataset_manager.validate_table_name(
            "workspace_tables"
        )
