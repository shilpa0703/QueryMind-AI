

import sqlite3
from pathlib import Path
import sqlglot
from sqlglot import exp

DB_NAME = Path(__file__).resolve().parent / "sales.db"


def validate_sql(sql):
    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except sqlglot.errors.ParseError as error:
        raise ValueError(f"Invalid SQL syntax: {error}")

    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Only one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Query):
        raise ValueError("Only SELECT queries are allowed.")

    return True


def execute_query(sql):
    # Validate before execution
    validate_sql(sql)

    connection = sqlite3.connect(
        f"file:{DB_NAME}?mode=ro",
        uri=True
    )

    try:
        connection.execute("PRAGMA query_only = ON")

        cursor = connection.execute(sql)

        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()

        return columns, rows

    finally:
        connection.close()


if __name__ == "__main__":
    sql = """
    SELECT
        c.customer_id,
        c.name,
        COALESCE(SUM(o.quantity), 0) AS total_quantity
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.name
    ORDER BY total_quantity DESC;
    """

    try:
        columns, rows = execute_query(sql)

        print("\nQuery Results:")
        print(columns)

        for row in rows:
            print(row)

    except (ValueError, sqlite3.Error) as error:
        print("Query Error:", error)
