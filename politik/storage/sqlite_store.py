"""Bewertungen in einer SQLite-Datenbank (nur Standardbibliothek)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from politik.models import Rating, RatingSummary, parse_datetime
from politik.storage.base import RatingStore

_SCHEMA = """
CREATE TABLE IF NOT EXISTS ratings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_slug TEXT NOT NULL,
    verstaendlichkeit INTEGER NOT NULL CHECK (verstaendlichkeit BETWEEN 1 AND 5),
    neutralitaet INTEGER NOT NULL CHECK (neutralitaet BETWEEN 1 AND 5),
    faktengehalt INTEGER NOT NULL CHECK (faktengehalt BETWEEN 1 AND 5),
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ratings_slug ON ratings (article_slug);
"""


class SqliteRatingStore(RatingStore):
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as conn, conn:
            conn.executescript(_SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def _row_to_rating(row: sqlite3.Row) -> Rating:
        return Rating(
            article_slug=row["article_slug"],
            verstaendlichkeit=int(row["verstaendlichkeit"]),
            neutralitaet=int(row["neutralitaet"]),
            faktengehalt=int(row["faktengehalt"]),
            created_at=parse_datetime(row["created_at"]),
        )

    def add_rating(self, rating: Rating) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO ratings (article_slug, verstaendlichkeit, neutralitaet, faktengehalt, created_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    rating.article_slug,
                    rating.verstaendlichkeit,
                    rating.neutralitaet,
                    rating.faktengehalt,
                    rating.created_at.isoformat(timespec="seconds"),
                ),
            )

    def get_ratings(self, article_slug: str) -> list[Rating]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT * FROM ratings WHERE article_slug = ? ORDER BY id", (article_slug,)
            ).fetchall()
        return [self._row_to_rating(row) for row in rows]

    def get_summary(self, article_slug: str) -> RatingSummary:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS n, AVG(verstaendlichkeit) AS v, AVG(neutralitaet) AS a,"
                " AVG(faktengehalt) AS f FROM ratings WHERE article_slug = ?",
                (article_slug,),
            ).fetchone()
        count = int(row["n"])
        averages = {
            "verstaendlichkeit": float(row["v"] or 0.0),
            "neutralitaet": float(row["a"] or 0.0),
            "faktengehalt": float(row["f"] or 0.0),
        }
        return RatingSummary(article_slug=article_slug, count=count, averages=averages)
