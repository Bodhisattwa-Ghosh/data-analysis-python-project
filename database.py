import os
import sqlite3
from contextlib import closing
from typing import Iterable, List, Tuple


class Database:
    """Lightweight wrapper around sqlite3 for the app's data needs."""

    def __init__(self, db_path: str = "data/app.db") -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    note TEXT
                );
                """
            )

    def add_transaction(self, date: str, category: str, amount: float, note: str = "") -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO transactions (date, category, amount, note) VALUES (?, ?, ?, ?)",
                (date, category, amount, note),
            )

    def add_many(self, rows: Iterable[Tuple[str, str, float, str]]) -> None:
        with closing(self._connect()) as conn, conn:
            conn.executemany(
                "INSERT INTO transactions (date, category, amount, note) VALUES (?, ?, ?, ?)",
                rows,
            )

    def fetch_transactions(self) -> List[sqlite3.Row]:
        with closing(self._connect()) as conn:
            cur = conn.execute(
                "SELECT id, date, category, amount, note FROM transactions ORDER BY date DESC, id DESC"
            )
            return cur.fetchall()

    def summary_stats(self) -> dict:
        with closing(self._connect()) as conn:
            cur = conn.execute(
                """
                SELECT
                    COUNT(*) AS count,
                    COALESCE(SUM(amount), 0) AS total,
                    COALESCE(AVG(amount), 0) AS avg_amount
                FROM transactions
                """
            )
            row = cur.fetchone()
            return {
                "count": row["count"],
                "total": row["total"],
                "avg_amount": row["avg_amount"],
            }

    def totals_by_category(self) -> List[Tuple[str, float]]:
        with closing(self._connect()) as conn:
            cur = conn.execute(
                """
                SELECT category, SUM(amount) AS total
                FROM transactions
                GROUP BY category
                ORDER BY total DESC
                """
            )
            return [(row["category"], row["total"]) for row in cur.fetchall()]

    def totals_by_month(self) -> List[Tuple[str, float]]:
        with closing(self._connect()) as conn:
            cur = conn.execute(
                """
                SELECT substr(date, 1, 7) AS month, SUM(amount) AS total
                FROM transactions
                GROUP BY month
                ORDER BY month
                """
            )
            return [(row["month"], row["total"]) for row in cur.fetchall()]

    def delete_all(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute("DELETE FROM transactions")
