import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "news.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS news_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                news_text TEXT NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_prediction(news_text, prediction, confidence):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO news_history (news_text, prediction, confidence)
            VALUES (?, ?, ?)
            """,
            (news_text, prediction, confidence),
        )


def fetch_history():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, news_text, prediction, confidence, created_at
            FROM news_history
            ORDER BY id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]