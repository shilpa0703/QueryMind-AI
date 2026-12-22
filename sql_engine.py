import re
import sqlite3
from pathlib import Path

import sqlglot
from sqlglot import exp

from schema_reader import get_database_schema
from groq_client import generate_text


# --------------------------------
# DATABASE CONFIGURATION
# --------------------------------

DB_PATH = Path(__file__).resolve().parent / "sales.db"

ALLOWED_TYPES = (
    exp.Select,
    exp.Subquery,
    exp.Union,
    exp.Intersect,
    exp.Except,
)

FORBIDDEN_KEYWORDS = (
    "insert", "update", "delete", "drop",
    "alter", "create", "replace", "attach",
    "detach", "pragma", "vacuum", "reindex",
    "grant", "truncate",
)


# --------------------------------
# 1. GENERATE SQL USING AI
# --------------------------------

def generate_sql(question):

    if not question or not question.strip():
        raise ValueError("Please enter a valid question.")

    schema = get_database_schema()

    system_prompt = """
You are QueryMind, an expert SQLite SQL assistant.

Your task is to convert natural language questions into
valid SQLite SQL queries.

STRICT RULES:
1. Generate valid SQLite SQL only.
2. Use only tables and columns in the supplied schema.
3. Generate SELECT queries only.
4. Use JOIN when multiple tables are needed.
5. Never modify database records.
6. Return exactly one SQL query.
7. Do not include Markdown code fences.
8. Do not explain the SQL query.
9. Never generate INSERT, UPDATE, DELETE, DROP,
   ALTER, CREATE, REPLACE or other write operations.
10. Do not generate multiple SQL statements.
"""

    user_prompt = f"""
DATABASE SCHEMA:

{schema}

USER QUESTION:

{question}

Generate the appropriate SQLite SELECT query.
Return only the SQL query.
"""

    response = generate_text(
        system_prompt=system_prompt,
        user_prompt=user_prompt
    )

    if not response or not response.strip():
        raise ValueError("The AI model did not return SQL.")

    # Remove Markdown code fences
    sql = re.sub(
        r"```[a-zA-Z]*",
        "",
        response
    ).replace("```", "")

    # Remove introductory text
    sql = re.sub(
        r"(?is)^\s*(here is[^:]*:|sql\s*:)\s*",
        "",
        sql
    )

    sql = sql.strip()

    # Validate before returning
    valid, message = validate_sql(sql)

    if not valid:
        raise ValueError(message)

    statements = [
        statement
        for statement in sqlglot.parse(sql, read="sqlite")
        if statement is not None
    ]

    sql = statements[0].sql(
        dialect="sqlite"
    ).strip().rstrip(";") + ";"

    return sql


# --------------------------------
# 2. VALIDATE GENERATED SQL
# --------------------------------

def validate_sql(sql):

    if not sql or not sql.strip():
        return False, "Invalid SQL syntax."

    lowered = sql.lower()

    if any(
        re.search(rf"\b{keyword}\b", lowered)
        for keyword in FORBIDDEN_KEYWORDS
    ):
        return False, "Only read-only SELECT queries are allowed."

    try:

        statements = [
            statement
            for statement in sqlglot.parse(sql, read="sqlite")
            if statement is not None
        ]

        if len(statements) != 1:
            return False, "Exactly one SQL statement is allowed."

        tree = statements[0]

        # Handle parenthesized SELECT queries
        node = tree

        while isinstance(node, exp.Subquery) and node.this is not None:
            node = node.this

        # Allow only read-only queries
        if not isinstance(node, ALLOWED_TYPES):
            return False, "Only SELECT queries are allowed."

        # Reject write operations anywhere in the query
        for write_type in (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Create,
            exp.Drop,
            exp.Alter,
            exp.Merge,
            exp.Command,
        ):

            if tree.find(write_type):
                return False, "Only read-only queries are allowed."

        return True, "SQL validation successful."

    except sqlglot.errors.ParseError:
        return False, "Invalid SQL syntax."

    except Exception as error:
        return False, f"SQL validation error: {error}"


# --------------------------------
# 3. EXECUTE SQL SAFELY
# --------------------------------

def execute_sql(sql):

    valid, message = validate_sql(sql)

    if not valid:
        raise ValueError(message)

    if not DB_PATH.exists():
        raise FileNotFoundError("Sales database not found.")

    # Open database in read-only mode
    database_uri = DB_PATH.as_uri() + "?mode=ro"

    conn = sqlite3.connect(
        database_uri,
        uri=True
    )

    cursor = None

    try:

        conn.execute("PRAGMA query_only = ON")

        cursor = conn.cursor()
        cursor.execute(sql)

        if cursor.description is None:
            raise ValueError(
                "The SQL query did not return results."
            )

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchmany(101)

        if len(rows) > 100:
            raise ValueError(
                "More than 100 results found. "
                "Please make your question more specific."
            )

        return columns, rows

    except sqlite3.Error as error:
        raise ValueError(f"Database error: {error}") from error

    finally:

        if cursor is not None:
            cursor.close()

        conn.close()


# --------------------------------
# 4. COMMAND-LINE TEST
# --------------------------------

if __name__ == "__main__":

    question = input(
        "Ask QueryMind a question: "
    ).strip()

    if not question:
        print("Please enter a question.")
        raise SystemExit(0)

    try:

        print("\nGenerating SQL...")

        generated_query = generate_sql(question)

        print("\nGenerated SQL:")
        print(generated_query)

        print("\nValidating SQL...")

        valid, message = validate_sql(generated_query)

        if not valid:
            raise ValueError(message)

        print(message)

        print("\nExecuting SQL...")

        columns, rows = execute_sql(generated_query)

        print("\nQuery Results:")
        print(" | ".join(columns))

        for row in rows:
            print(" | ".join(str(value) for value in row))

        print("\nTotal records:", len(rows))

    except Exception as error:
        print("\nQueryMind Error:", error)