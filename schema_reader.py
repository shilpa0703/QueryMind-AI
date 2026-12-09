

import sqlite3
from pathlib import Path

# Locate sales.db in the same folder as this Python file
DB_NAME = Path(__file__).resolve().parent / "sales.db"


def get_database_schema():

    if not DB_NAME.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_NAME}"
        )

    conn = sqlite3.connect(str(DB_NAME))
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    schema = ""

    for table in tables:

        table_name = table[0]

        cursor.execute(
            f'PRAGMA table_info("{table_name}")'
        )

        columns = cursor.fetchall()

        schema += f"\nTABLE: {table_name}\n"

        for column in columns:

            column_name = column[1]
            data_type = column[2]

            schema += f"- {column_name} ({data_type})\n"

    conn.close()

    return schema


if __name__ == "__main__":

    print("Reading database schema...\n")

    try:
        database_schema = get_database_schema()

        if database_schema:
            print(database_schema)
        else:
            print("No tables found in the database.")

    except Exception as error:
        print("ERROR:", error)
