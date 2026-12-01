
import json
import sqlparse

from sqlparse.sql import Function

from google import genai
from google.genai import types

from src.query_engine import validate_query


MODEL_NAME = "gemini-3.5-flash-lite"

# Functions that should never be included in AI-generated SQL.
BLOCKED_FUNCTIONS = {
    "load_extension",
    "readfile",
    "writefile",
    "fts3_tokenizer",
}


def validate_generated_sql(sql_query):
    """
    Validate AI-generated SQL before returning it.

    Allows one read-only SELECT or WITH query.
    Rejects multiple statements and dangerous functions.
    """

    validated_query = validate_query(sql_query)

    parsed = sqlparse.parse(validated_query)

    if len(parsed) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    if parsed[0].get_type() != "SELECT":
        raise ValueError(
            "The AI generated an unsafe SQL query. "
            "Only SELECT queries are allowed."
        )

    # Inspect SQL tokens recursively for blocked functions.
    def check_tokens(tokens):
        for token in tokens:
            if isinstance(token, Function):
                function_name = token.get_name()

                if (
                    function_name
                    and function_name.lower() in BLOCKED_FUNCTIONS
                ):
                    raise ValueError(
                        "The generated SQL contains a restricted "
                        "function and cannot be used."
                    )

            if token.is_group:
                check_tokens(token.tokens)

    check_tokens(parsed[0].tokens)

    return validated_query


def generate_sql(question, schema_context, api_key):
    """
    Generate SQL using the actual uploaded database schema.

    Only schema information is sent to Gemini.
    Actual dataset records are never sent.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Please enter a question.")

    if not isinstance(schema_context, list) or not schema_context:
        raise ValueError("No database schema is available.")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert SQLite SQL assistant.

Convert the user's natural-language question
into one accurate SQLite read-only query.

DATABASE SCHEMA:
{json.dumps(schema_context, indent=2)}

USER QUESTION:
{question.strip()}

STRICT RULES:
1. Use only tables and columns in the supplied schema.
2. Never invent table names or column names.
3. Generate SQLite-compatible SQL.
4. Generate exactly one SELECT query.
5. WITH queries are allowed only when they ultimately perform SELECT.
6. Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, REPLACE, ATTACH, DETACH or PRAGMA statements.
7. Never generate multiple SQL statements.
8. Never use load_extension(), readfile(), writefile(),
   or other filesystem or extension-loading functions.
9. Do not assume data values that are not provided.
10. Do not request or access actual dataset records.
11. Explain the SQL in simple language.

Return ONLY valid JSON in this format:

{{
    "sql": "SELECT ...",
    "explanation": "Explanation of what the query does."
}}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
            max_output_tokens=1200
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    try:
        result = json.loads(response.text)
    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError(
            "Gemini returned an invalid response. Please try again."
        ) from error

    if not isinstance(result, dict):
        raise ValueError("Gemini returned an unexpected response format.")

    sql_query = result.get("sql")
    explanation = result.get("explanation")

    if not isinstance(sql_query, str) or not sql_query.strip():
        raise ValueError("No SQL query was generated.")

    if not isinstance(explanation, str) or not explanation.strip():
        raise ValueError("No SQL explanation was generated.")

    validated_sql = validate_generated_sql(sql_query)

    return {
        "sql": validated_sql,
        "explanation": explanation.strip()
    }
