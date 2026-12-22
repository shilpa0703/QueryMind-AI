
import pytest
import sql_engine


# Test 1: Generate SQL successfully
def test_generate_sql_success(monkeypatch):

    monkeypatch.setattr(
        sql_engine,
        "get_database_schema",
        lambda: "customers(customer_id, name)"
    )

    monkeypatch.setattr(
        sql_engine,
        "generate_text",
        lambda **kwargs: "SELECT * FROM customers"
    )

    result = sql_engine.generate_sql("Show all customers")

    assert result == "SELECT * FROM customers;"


# Test 2: Remove Markdown code fences
def test_remove_markdown_code_fences(monkeypatch):

    monkeypatch.setattr(
        sql_engine,
        "get_database_schema",
        lambda: "products(product_id, name)"
    )

    monkeypatch.setattr(
        sql_engine,
        "generate_text",
        lambda **kwargs: "```sql\nSELECT * FROM products\n```"
    )

    result = sql_engine.generate_sql("Show all products")

    assert result == "SELECT * FROM products;"


# Test 3: Validate correct SELECT query
def test_validate_valid_sql():

    sql = "SELECT * FROM customers"

    valid, message = sql_engine.validate_sql(sql)

    assert valid is True
    assert message == "SQL validation successful."


# Test 4: Reject DELETE query


def test_validate_invalid_sql():

    sql = "SELECT * FROM "

    valid, message = sql_engine.validate_sql(sql)

    assert valid is False
    assert message == "Invalid SQL syntax."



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
    assert message == "Invalid SQL syntax."


# Test 8: Handle Groq connection errors
def test_generate_sql_connection_error(monkeypatch):

    monkeypatch.setattr(
        sql_engine,
        "get_database_schema",
        lambda: "customers(customer_id, name)"
    )

    def mock_generate_text(**kwargs):
        raise RuntimeError("Groq API connection failed")

    monkeypatch.setattr(
        sql_engine,
        "generate_text",
        mock_generate_text
    )

    with pytest.raises(
        RuntimeError,
        match="Groq API connection failed"
    ):
        sql_engine.generate_sql("Show all customers")


# Test 9: Handle empty user question
def test_empty_question():

    with pytest.raises(ValueError):
        sql_engine.generate_sql("")
