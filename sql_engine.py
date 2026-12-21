
import sqlite3
import requests
import sqlglot
from sqlglot import exp
from pathlib import Path

from schema_reader import get_database_schema


# Project database location
DB_PATH = Path(__file__).resolve().parent / "sales.db"

import streamlit as st

MODEL = "gemma4:31b"
OLLAMA_URL = "https://ollama.com/api/chat"

HEADERS = {
    "Authorization": f"Bearer {st.secrets['OLLAMA_API_KEY']}",
    "Content-Type": "application/json"
}



# --------------------------------
# 1. Generate SQL using Ollama
# --------------------------------

def generate_sql(question):

    schema = get_database_schema()

    prompt = f"""
You are QueryMind, an expert SQLite assistant.

DATABASE SCHEMA:
{schema}

USER QUESTION:
{question}

RULES:
1. Generate valid SQLite SQL.
2. Use only existing tables and columns.
3. Generate SELECT queries only.
4. Use JOIN when multiple tables are needed.
5. Never modify database records.
6. Return only one SQL query.
7. Do not include Markdown code fences.
"""

    response = requests.post(
    OLLAMA_URL,
    headers=HEADERS,
    json={
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0
            }
        },
        timeout=120
    )

    response.raise_for_status()

    sql = response.json()["message"]["content"].strip()

    # Remove Markdown code fences
    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "")

    return sql.strip()


# --------------------------------
# 2. Validate generated SQL
# --------------------------------

def validate_sql(sql):

    try:
        statements = sqlglot.parse(
            sql,
            read="sqlite"
        )

        # Only one SQL statement is allowed
        if len(statements) != 1 or statements[0] is None:
            return False, "Only one SQL statement is allowed."

        tree = statements[0]

        # Allow SELECT and read-only set operations
        allowed_types = (
            exp.Select,
            exp.Union,
            exp.Intersect,
            exp.Except
        )

        if not isinstance(tree, allowed_types):
            return False, "Only SELECT queries are allowed."

        return True, "SQL validation successful."

    except Exception:
        return False, "Invalid SQL syntax."


# --------------------------------
# 3. Execute SQL safely
# --------------------------------

def execute_sql(sql):

    # Validate before execution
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

    try:

        # Additional protection against writes
        conn.execute("PRAGMA query_only = ON")

        cursor = conn.cursor()

        cursor.execute(sql)

        # Read column names
        columns = [
            description[0]
            for description in cursor.description
        ]

        # Limit returned results
        rows = cursor.fetchmany(101)

        if len(rows) > 100:
            raise ValueError(
                "More than 100 results found. "
                "Please make your question more specific."
            )

        return columns, rows

    finally:
        conn.close()


# --------------------------------
# 4. Test QueryMind
# --------------------------------


from query_executor import execute_query

if __name__ == "__main__":
    question = input("Ask QueryMind a question: ").strip()

    if question:
        try:
            print("\nGenerating SQL...")
            generated_query = generate_sql(question)

            print("\nGenerated SQL:")
            print(generated_query)

            print("\nExecuting SQL...")
            columns, rows = execute_query(generated_query)

            print("\nQuery Results:")
            print(" | ".join(columns))

            for row in rows:
                print(" | ".join(str(value) for value in row))

        except Exception as error:
            print("\nQueryMind Error:", error)
    else:
        print("Please enter a question.")
