
import json
from types import SimpleNamespace

import pytest

from src import ai_assistant


# --------------------------------------------------
# SQL VALIDATION TESTS
# --------------------------------------------------

def test_accept_valid_select_query():
    query = "SELECT * FROM uploaded_data LIMIT 5"

    result = ai_assistant.validate_generated_sql(query)

    assert "SELECT" in result


def test_accept_valid_cte_query():
    query = """
        WITH top_orders AS (
            SELECT * FROM uploaded_data
        )
        SELECT * FROM top_orders LIMIT 5
    """

    result = ai_assistant.validate_generated_sql(query)

    assert "WITH" in result.upper()


@pytest.mark.parametrize(
    "query",
    [
        "DROP TABLE uploaded_data",
        "DELETE FROM uploaded_data",
        "INSERT INTO uploaded_data VALUES (1)",
        "UPDATE uploaded_data SET id = 1",
        "CREATE TABLE test_table (id INTEGER)",
    ]
)
def test_reject_destructive_queries(query):
    with pytest.raises(ValueError):
        ai_assistant.validate_generated_sql(query)


def test_reject_multiple_statements():
    query = (
        "SELECT * FROM uploaded_data; "
        "DROP TABLE uploaded_data;"
    )

    with pytest.raises(ValueError, match="Only one SQL statement"):
        ai_assistant.validate_generated_sql(query)


@pytest.mark.parametrize(
    "query",
    [
        "SELECT readfile('secret.txt') FROM uploaded_data",
        "SELECT writefile('output.txt', 'data') FROM uploaded_data",
        "SELECT load_extension('extension') FROM uploaded_data",
        "SELECT fts3_tokenizer('simple') FROM uploaded_data",
    ]
)
def test_reject_restricted_functions(query):
    with pytest.raises(ValueError, match="restricted function"):
        ai_assistant.validate_generated_sql(query)


# --------------------------------------------------
# INPUT VALIDATION TESTS
# --------------------------------------------------

def test_reject_empty_question():
    with pytest.raises(ValueError, match="enter a question"):
        ai_assistant.generate_sql(
            "",
            [{"table_name": "uploaded_data", "columns": []}],
            "fake-api-key"
        )


def test_reject_empty_schema():
    with pytest.raises(ValueError, match="schema"):
        ai_assistant.generate_sql(
            "Show all records",
            [],
            "fake-api-key"
        )


def test_reject_missing_api_key():
    with pytest.raises(ValueError, match="API key"):
        ai_assistant.generate_sql(
            "Show all records",
            [{"table_name": "uploaded_data", "columns": []}],
            ""
        )


# --------------------------------------------------
# GEMINI RESPONSE TESTS
# --------------------------------------------------

def mock_gemini_response(response_text):
    return SimpleNamespace(text=response_text)


def test_generate_sql_success(monkeypatch):
    response_data = {
        "sql": "SELECT COUNT(*) FROM uploaded_data",
        "explanation": "Counts all records in the uploaded table."
    }

    mock_response = mock_gemini_response(
        json.dumps(response_data)
    )

    class MockModels:
        def generate_content(self, **kwargs):
            return mock_response

    class MockClient:
        def __init__(self, api_key):
            self.models = MockModels()

    monkeypatch.setattr(
        ai_assistant.genai,
        "Client",
        MockClient
    )

    result = ai_assistant.generate_sql(
        "Count all records",
        [
            {
                "table_name": "uploaded_data",
                "columns": [
                    {
                        "column_name": "id",
                        "data_type": "INTEGER"
                    }
                ]
            }
        ],
        "fake-api-key"
    )

    assert result["sql"] == "SELECT COUNT(*) FROM uploaded_data"
    assert "Counts all records" in result["explanation"]


def test_reject_invalid_gemini_json(monkeypatch):
    class MockModels:
        def generate_content(self, **kwargs):
            return mock_gemini_response("invalid json")

    class MockClient:
        def __init__(self, api_key):
            self.models = MockModels()

    monkeypatch.setattr(
        ai_assistant.genai,
        "Client",
        MockClient
    )

    with pytest.raises(ValueError, match="invalid response"):
        ai_assistant.generate_sql(
            "Count all records",
            [{"table_name": "uploaded_data", "columns": []}],
            "fake-api-key"
        )


def test_reject_unsafe_gemini_response(monkeypatch):
    response_data = {
        "sql": "DROP TABLE uploaded_data",
        "explanation": "Deletes the table."
    }

    class MockModels:
        def generate_content(self, **kwargs):
            return mock_gemini_response(
                json.dumps(response_data)
            )

    class MockClient:
        def __init__(self, api_key):
            self.models = MockModels()

    monkeypatch.setattr(
        ai_assistant.genai,
        "Client",
        MockClient
    )

    with pytest.raises(ValueError):
        ai_assistant.generate_sql(
            "Delete the table",
            [{"table_name": "uploaded_data", "columns": []}],
            "fake-api-key"
        )
