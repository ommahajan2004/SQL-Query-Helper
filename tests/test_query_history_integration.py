
import pytest

from src import database
from src.database import initialize_database
from src.query_engine import execute_query
from src.history_manager import get_query_history


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """
    Create a temporary database for integration tests.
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


def test_successful_query_is_recorded(test_database):
    result = execute_query("SELECT 1 AS number")

    history = get_query_history()

    assert result["rows"] == [{"number": 1}]
    assert len(history) == 1
    assert history[0]["sql_query"] == "SELECT 1 AS number"
    assert history[0]["execution_status"] == "Success"
    assert history[0]["execution_time"] >= 0


def test_failed_query_is_recorded(test_database):
    with pytest.raises(ValueError, match="SQL execution error"):
        execute_query("SELECT * FROM unknown_table")

    history = get_query_history()

    assert len(history) == 1
    assert history[0]["execution_status"] == "Failed"
    assert history[0]["error_message"] is not None
    assert "unknown_table" in history[0]["error_message"]


def test_multiple_queries_are_recorded(test_database):
    execute_query("SELECT 1")
    execute_query("SELECT 2")

    with pytest.raises(ValueError):
        execute_query("SELECT * FROM missing_table")

    history = get_query_history()

    assert len(history) == 3

    statuses = [
        item["execution_status"]
        for item in history
    ]

    assert statuses.count("Success") == 2
    assert statuses.count("Failed") == 1


def test_empty_query_is_not_recorded(test_database):
    with pytest.raises(ValueError, match="cannot be empty"):
        execute_query("")

    history = get_query_history()

    assert history == []
