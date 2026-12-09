
import sqlite3
import pytest

from query_executor import execute_query


# Test 1: Execute a valid SELECT query
def test_execute_select_query():
    sql = "SELECT * FROM customers"

    columns, rows = execute_query(sql)

    assert "customer_id" in columns
    assert "name" in columns
    assert len(rows) > 0


# Test 2: Execute a query with WHERE
def test_execute_where_query():
    sql = "SELECT * FROM customers WHERE city = 'Surat'"

    columns, rows = execute_query(sql)

    assert len(rows) > 0
    assert "city" in columns


# Test 3: Execute an aggregate query
def test_execute_aggregate_query():
    sql = """
    SELECT COUNT(*) AS total_customers
    FROM customers
    """

    columns, rows = execute_query(sql)

    assert columns == ["total_customers"]
    assert rows[0][0] == 5


# Test 4: Execute a JOIN query
def test_execute_join_query():
    sql = """
    SELECT customers.name, orders.quantity
    FROM customers
    JOIN orders
    ON customers.customer_id = orders.customer_id
    """

    columns, rows = execute_query(sql)

    assert "name" in columns
    assert "quantity" in columns
    assert len(rows) > 0


# Test 5: Reject DELETE
def test_reject_delete_query():
    sql = "DELETE FROM customers"

    with pytest.raises(ValueError):
        execute_query(sql)


# Test 6: Reject UPDATE
def test_reject_update_query():
    sql = "UPDATE customers SET city = 'Delhi'"

    with pytest.raises(ValueError):
        execute_query(sql)


# Test 7: Reject DROP
def test_reject_drop_query():
    sql = "DROP TABLE customers"

    with pytest.raises(ValueError):
        execute_query(sql)


# Test 8: Reject multiple SQL statements
def test_reject_multiple_statements():
    sql = "SELECT * FROM customers; DELETE FROM customers"

    with pytest.raises(ValueError):
        execute_query(sql)


# Test 9: Reject invalid SQL
def test_reject_invalid_sql():
    sql = "SELEC * FORM customers"

    with pytest.raises(ValueError):
        execute_query(sql)


# Test 10: Verify database is read-only
def test_reject_insert_query():
    sql = """
    INSERT INTO customers
    VALUES (99, 'Test', 'Surat', 'test@email.com')
    """

    with pytest.raises(ValueError):
        execute_query(sql)
