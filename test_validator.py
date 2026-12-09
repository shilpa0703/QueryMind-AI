
from sql_validator import validate_sql

queries = [
    "SELECT * FROM customers",
    "DELETE FROM customers",
    "UPDATE customers SET city = 'Delhi'",
    "DROP TABLE customers"
]

for query in queries:
    print("\nQuery:", query)

    try:
        validate_sql(query)
        print("Result: SAFE")
    except ValueError as error:
        print("Result: BLOCKED -", error)
