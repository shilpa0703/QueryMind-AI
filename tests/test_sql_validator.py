
import pytest

from sql_validator import validate_sql


# Test 1: Allow a simple SELECT query
def test_valid_select_query():
    sql = "SELECT * FROM customers"

    assert validate_sql(sql) is True


# Test 2: Allow SELECT with WHERE
def test_select_with_where():
    sql = "SELECT * FROM customers WHERE city = 'Surat'"

    assert validate_sql(sql) is True


# Test 3: Allow SELECT with JOIN
def test_select_with_join():
    sql = """
    SELECT customers.name, orders.quantity
    FROM customers
    JOIN orders
    ON customers.customer_id = orders.customer_id
    """

    assert validate_sql(sql) is True


# Test 4: Block DELETE
def test_block_delete():
    sql = "DELETE FROM customers"

    with pytest.raises(ValueError):
        validate_sql(sql)


# Test 5: Block UPDATE
def test_block_update():
    sql = "UPDATE customers SET city = 'Delhi'"

    with pytest.raises(ValueError):
        validate_sql(sql)


# Test 6: Block DROP
def test_block_drop():
    sql = "DROP TABLE customers"

    with pytest.raises(ValueError):
        validate_sql(sql)


# Test 7: Block INSERT
def test_block_insert():
    sql = "INSERT INTO customers VALUES (6, 'Test', 'Surat', 'test@email.com')"

    with pytest.raises(ValueError):
        validate_sql(sql)


# Test 8: Block multiple SQL statements
def test_block_multiple_statements():
    sql = "SELECT * FROM customers; DELETE FROM customers"

    with pytest.raises(ValueError):
        validate_sql(sql)


# Test 9: Block invalid SQL syntax
def test_block_invalid_sql():
    sql = "SELEC * FORM customers"

    with pytest.raises(ValueError):
        validate_sql(sql)


# Test 10: Block PRAGMA
def test_block_pragma():
    sql = "PRAGMA table_info(customers)"

    with pytest.raises(ValueError):
        validate_sql(sql)
