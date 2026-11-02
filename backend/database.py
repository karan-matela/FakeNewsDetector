import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "news.db"


@contextmanager
def _connection():
    conn = sqlite3.connect(DB_PATH)
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    with _connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS news_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                news_text TEXT NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                rating INTEGER,
                feedback TEXT
            )
        """)
        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(news_history)")
        }
        if "rating" not in columns:
            conn.execute("ALTER TABLE news_history ADD COLUMN rating INTEGER")
        if "feedback" not in columns:
            conn.execute("ALTER TABLE news_history ADD COLUMN feedback TEXT")


def save_prediction(news_text, prediction, confidence):
    with _connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO news_history (news_text, prediction, confidence)
            VALUES (?, ?, ?)
            """,
            (news_text, prediction, confidence),
        )
        return cursor.lastrowid


def fetch_history():
    with _connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, news_text, prediction, confidence, created_at, rating, feedback
            FROM news_history
            ORDER BY id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def save_rating(prediction_id, rating, feedback):
    with _connection() as conn:
        cursor = conn.execute(
            """
            UPDATE news_history
            SET rating = ?, feedback = ?
            WHERE id = ?
            """,
            (rating, feedback, prediction_id),
        )
        return cursor.rowcount > 0


def fetch_rating_stats():
    with _connection() as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(rating),
                AVG(rating),
                COALESCE(SUM(CASE WHEN rating = 5 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 4 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 3 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 2 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END), 0)
            FROM news_history
            WHERE rating IS NOT NULL
            """
        ).fetchone()

    return {
        "average_rating": round(row[1], 1) if row[1] is not None else None,
        "total_ratings": row[0],
        "five_star": row[2],
        "four_star": row[3],
        "three_star": row[4],
        "two_star": row[5],
        "one_star": row[6],
    }