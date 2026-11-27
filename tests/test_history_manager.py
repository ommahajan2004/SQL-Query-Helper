
import pytest

from src import database
from src.database import initialize_database
from src.history_manager import (
    add_query_history,
    get_query_history,
    clear_query_history
)


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """
    Create a temporary database for query history tests.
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

    initialize_database()

    return test_database_path


def test_add_successful_query(test_database):
    result = add_query_history(
        "SELECT * FROM employees",
        "Success",
        execution_time=0.25
    )

    assert result is True

    history = get_query_history()

    assert len(history) == 1
    assert history[0]["sql_query"] == "SELECT * FROM employees"
    assert history[0]["execution_status"] == "Success"
    assert history[0]["execution_time"] == 0.25


def test_add_failed_query(test_database):
    add_query_history(
        "SELECT * FROM unknown_table",
        "Failed",
        error_message="Table does not exist",
        execution_time=0.10
    )

    history = get_query_history()

    assert len(history) == 1
    assert history[0]["execution_status"] == "Failed"
    assert history[0]["error_message"] == "Table does not exist"


def test_get_query_history(test_database):
    add_query_history("SELECT 1", "Success")
    add_query_history("SELECT 2", "Success")

    history = get_query_history()

    assert len(history) == 2
    assert history[0]["sql_query"] == "SELECT 2"
    assert history[1]["sql_query"] == "SELECT 1"


def test_clear_query_history(test_database):
    add_query_history("SELECT 1", "Success")
    add_query_history("SELECT 2", "Success")

    result = clear_query_history()

    assert result is True
    assert get_query_history() == []


def test_empty_history(test_database):
    history = get_query_history()

    assert history == []


def test_empty_sql_query(test_database):
    with pytest.raises(ValueError, match="SQL query cannot be empty"):
        add_query_history("", "Success")


def test_invalid_execution_status(test_database):
    with pytest.raises(ValueError, match="Execution status"):
        add_query_history("SELECT 1", "Pending")


def test_negative_execution_time(test_database):
    with pytest.raises(ValueError, match="cannot be negative"):
        add_query_history(
            "SELECT 1",
            "Success",
            execution_time=-1
        )
