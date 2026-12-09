
import pytest
from unittest.mock import Mock

import sql_engine


# Test 1: Generate SQL successfully
def test_generate_sql_success(monkeypatch):

    mock_response = Mock()

    mock_response.json.return_value = {
        "message": {
            "content": "SELECT * FROM customers"
        }
    }

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        sql_engine.requests,
        "post",
        lambda *args, **kwargs: mock_response
    )

    result = sql_engine.generate_sql(
        "Show all customers"
    )

    assert result == "SELECT * FROM customers"


# Test 2: Remove SQL Markdown code fences
def test_remove_markdown_code_fences(monkeypatch):

    mock_response = Mock()

    mock_response.json.return_value = {
        "message": {
            "content": "```sql\nSELECT * FROM products\n```"
        }
    }

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        sql_engine.requests,
        "post",
        lambda *args, **kwargs: mock_response
    )

    result = sql_engine.generate_sql(
        "Show all products"
    )

    assert result == "SELECT * FROM products"


# Test 3: Validate a correct SELECT query
def test_validate_valid_sql():

    sql = "SELECT * FROM customers"

    valid, message = sql_engine.validate_sql(sql)

    assert valid is True
    assert message == "SQL validation successful."


# Test 4: Reject DELETE query
def test_validate_delete_query():

    sql = "DELETE FROM customers"

    valid, message = sql_engine.validate_sql(sql)

    assert valid is False
    assert message == "Only SELECT queries are allowed."


# Test 5: Reject UPDATE query
def test_validate_update_query():

    sql = "UPDATE customers SET city = 'Delhi'"

    valid, message = sql_engine.validate_sql(sql)

    assert valid is False


# Test 6: Reject multiple SQL statements
def test_validate_multiple_statements():

    sql = "SELECT * FROM customers; DELETE FROM customers"

    valid, message = sql_engine.validate_sql(sql)

    assert valid is False
    assert message == "Only one SQL statement is allowed."


# Test 7: Reject invalid SQL syntax
def test_validate_invalid_sql():

    sql = "SELEC * FORM customers"

    valid, message = sql_engine.validate_sql(sql)

    assert valid is False
    assert message in (
        "Invalid SQL syntax.",
        "Only SELECT queries are allowed."
    )



# Test 8: Handle Ollama connection errors
def test_generate_sql_connection_error(monkeypatch):

    def mock_post(*args, **kwargs):
        raise sql_engine.requests.ConnectionError(
            "Ollama is unavailable"
        )

    monkeypatch.setattr(
        sql_engine.requests,
        "post",
        mock_post
    )

    with pytest.raises(sql_engine.requests.ConnectionError):
        sql_engine.generate_sql("Show all customers")
