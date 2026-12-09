
import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "querymind_history.db"


def initialize_history():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                sql_query TEXT NOT NULL,
                columns_data TEXT,
                rows_data TEXT,
                explanation TEXT,
                created_at TEXT
            )
        """)


def save_conversation(question, sql, columns, rows, explanation):
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT INTO chat_history
            (question, sql_query, columns_data,
             rows_data, explanation, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            question,
            sql,
            json.dumps(columns),
            json.dumps(rows),
            explanation,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))


def get_history():
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        records = connection.execute("""
            SELECT * FROM chat_history
            ORDER BY id DESC
        """).fetchall()

    history = []

    for record in records:
        history.append({
            "question": record["question"],
            "sql": record["sql_query"],
            "columns": json.loads(record["columns_data"]),
            "rows": json.loads(record["rows_data"]),
            "explanation": record["explanation"],
            "created_at": record["created_at"]
        })

    return history


def clear_history():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("DELETE FROM chat_history")
