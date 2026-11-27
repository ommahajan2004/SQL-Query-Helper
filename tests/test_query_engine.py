
import pandas as pd
import pytest

from src import database
from src import dataset_manager
from src import query_engine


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

    # Create a sample employees table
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


def test_execute_select_query(test_database):
    result = query_engine.execute_query(
        "SELECT * FROM employees"
    )

    assert result["row_count"] == 3
    assert result["columns"] == ["name", "age", "salary"]
    assert result["rows"][0]["name"] == "Om"


def test_execute_filtered_query(test_database):
    result = query_engine.execute_query(
        "SELECT name, salary FROM employees WHERE salary > 30000"
    )

    assert result["row_count"] == 2
    assert result["rows"][0]["name"] == "Rahul"


def test_execute_aggregate_query(test_database):
    result = query_engine.execute_query(
        "SELECT COUNT(*) AS total_employees FROM employees"
    )

    assert result["rows"][0]["total_employees"] == 3


def test_invalid_sql_query(test_database):
    with pytest.raises(ValueError, match="SQL execution error"):
        query_engine.execute_query(
            "SELECT * FROM unknown_table"
        )


def test_empty_query(test_database):
    with pytest.raises(ValueError, match="cannot be empty"):
        query_engine.execute_query("")



def test_query_only_blocks_delete(test_database):
    with pytest.raises(
        ValueError,
        match="Only SELECT and WITH"
    ):
        query_engine.execute_query(
            "DELETE FROM employees"
        )

    # Verify that no employee records were deleted
    result = query_engine.execute_query(
        "SELECT COUNT(*) AS total FROM employees"
    )

    assert result["rows"][0]["total"] == 3




def test_query_only_blocks_drop(test_database):
    with pytest.raises(
        ValueError,
        match="Only SELECT and WITH"
    ):
        query_engine.execute_query(
            "DROP TABLE employees"
        )

    # Verify that the table still exists
    result = query_engine.execute_query(
        "SELECT * FROM employees"
    )

    assert result["row_count"] == 3



def test_execute_cte_query(test_database):
    result = query_engine.execute_query("""
        WITH high_salary AS (
            SELECT name, salary
            FROM employees
            WHERE salary > 30000
        )
        SELECT * FROM high_salary
    """)

    assert result["row_count"] == 2
    assert result["rows"][0]["name"] == "Rahul"

def test_reject_insert_query(test_database):
    with pytest.raises(
        ValueError,
        match="Only SELECT and WITH"
    ):
        query_engine.execute_query(
            "INSERT INTO employees (name, age, salary) "
            "VALUES ('Amit', 26, 45000)"
        )


def test_reject_update_query(test_database):
    with pytest.raises(
        ValueError,
        match="Only SELECT and WITH"
    ):
        query_engine.execute_query(
            "UPDATE employees SET salary = 50000"
        )


def test_reject_multiple_statements(test_database):
    with pytest.raises(
        ValueError,
        match="Only one SQL statement"
    ):
        query_engine.execute_query(
            "SELECT * FROM employees; DROP TABLE employees;"
        )


def test_reject_create_table_query(test_database):
    with pytest.raises(
        ValueError,
        match="Only SELECT and WITH"
    ):
        query_engine.execute_query(
            "CREATE TABLE test_table (id INTEGER)"
        )
