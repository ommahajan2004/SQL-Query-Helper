
import sqlite3

from src import database


def test_database_initialization(tmp_path, monkeypatch):
    # Use a temporary database for testing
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

    # Initialize the database
    database.initialize_database()

    # Verify that the database file exists
    assert test_database_path.exists()

    # Verify that the metadata table exists
    connection = sqlite3.connect(test_database_path)

    try:
        result = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'workspace_tables'
        """).fetchone()

        assert result is not None
        assert result[0] == "workspace_tables"

    finally:
        connection.close()
