
import pytest

from src import database
from src.database import initialize_database
from src.saved_query_manager import (
    save_query,
    get_saved_queries,
    get_saved_query,
    delete_saved_query
)


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """
    Create a temporary database for saved query tests.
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


def test_save_query(test_database):
    result = save_query(
        "Get Employees",
        "SELECT * FROM employees"
    )

    assert result["query_name"] == "Get Employees"
    assert result["sql_query"] == "SELECT * FROM employees"


def test_get_saved_queries(test_database):
    save_query("Query One", "SELECT 1")
    save_query("Query Two", "SELECT 2")

    queries = get_saved_queries()

    assert len(queries) == 2
    assert all("query_name" in query for query in queries)


def test_get_saved_query(test_database):
    save_query("Get Sales", "SELECT * FROM sales")

    result = get_saved_query("Get Sales")

    assert result["query_name"] == "Get Sales"
    assert result["sql_query"] == "SELECT * FROM sales"


def test_delete_saved_query(test_database):
    save_query("Temporary Query", "SELECT 1")

    result = delete_saved_query("Temporary Query")

    assert result is True

    with pytest.raises(ValueError, match="does not exist"):
        get_saved_query("Temporary Query")


def test_save_duplicate_query_name(test_database):
    save_query("My Query", "SELECT 1")

    with pytest.raises(ValueError, match="already exists"):
        save_query("My Query", "SELECT 2")


def test_save_empty_query_name(test_database):
    with pytest.raises(ValueError, match="Query name cannot be empty"):
        save_query("", "SELECT 1")


def test_save_empty_sql_query(test_database):
    with pytest.raises(ValueError, match="SQL query cannot be empty"):
        save_query("My Query", "")


def test_get_unknown_query(test_database):
    with pytest.raises(ValueError, match="does not exist"):
        get_saved_query("Unknown Query")


def test_delete_unknown_query(test_database):
    with pytest.raises(ValueError, match="does not exist"):
        delete_saved_query("Unknown Query")


def test_saved_queries_initially_empty(test_database):
    queries = get_saved_queries()

    assert queries == []
