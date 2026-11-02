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
                feedback TEXT,
                fact_check_queries TEXT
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
        if "fact_check_queries" not in columns:
            conn.execute("ALTER TABLE news_history ADD COLUMN fact_check_queries TEXT")


def save_prediction(news_text, prediction, confidence, fact_check_queries=""):
    with _connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO news_history (news_text, prediction, confidence, fact_check_queries)
            VALUES (?, ?, ?, ?)
            """,
            (news_text, prediction, confidence, fact_check_queries),
        )
        return cursor.lastrowid


def fetch_history(search="", sort="date_desc", prediction_filter="all"):
    order_by = {
        "date_desc": "created_at DESC, id DESC",
        "date_asc": "created_at ASC, id ASC",
        "rating_desc": "rating DESC, created_at DESC, id DESC",
        "article_asc": "news_text COLLATE NOCASE ASC, id ASC",
    }
    if sort not in order_by:
        raise ValueError("Unsupported history sort order.")

    conditions = []
    parameters = []
    if search:
        escaped_search = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        conditions.append(
            """(
                news_text LIKE ? ESCAPE '\\'
                OR prediction LIKE ? ESCAPE '\\'
                OR COALESCE(fact_check_queries, '') LIKE ? ESCAPE '\\'
            )"""
        )
        search_pattern = f"%{escaped_search}%"
        parameters.extend((search_pattern, search_pattern, search_pattern))
    if prediction_filter in ("Fake News", "Real News"):
        conditions.append("prediction = ?")
        parameters.append(prediction_filter)
    elif prediction_filter != "all":
        raise ValueError("Unsupported prediction filter.")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    with _connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            f"""
            SELECT id, news_text, prediction, confidence, created_at, rating, feedback
            FROM news_history
            {where_clause}
            ORDER BY {order_by[sort]}
            """,
            parameters,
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
                COUNT(*),
                COALESCE(SUM(CASE WHEN prediction = 'Fake News' THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN prediction = 'Real News' THEN 1 ELSE 0 END), 0),
                COUNT(rating),
                AVG(rating),
                COALESCE(SUM(CASE WHEN rating = 5 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 4 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 3 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 2 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END), 0)
            FROM news_history
            """
        ).fetchone()

    return {
        "total_predictions": row[0],
        "fake_news": row[1],
        "real_news": row[2],
        "total_ratings": row[3],
        "average_rating": round(row[4], 1) if row[4] is not None else None,
        "five_star": row[5],
        "four_star": row[6],
        "three_star": row[7],
        "two_star": row[8],
        "one_star": row[9],
    }