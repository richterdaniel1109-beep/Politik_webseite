"""Bewertungen in einer JSON-Datei."""

from __future__ import annotations

import json
import os
import tempfile
import threading
from pathlib import Path

from politik.models import Rating, RatingSummary
from politik.storage.base import RatingStore

_LOCK = threading.Lock()


class JsonRatingStore(RatingStore):
    """Einfacher Datei-Speicher. Geeignet für lokale Nutzung und kleine Datenmengen."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    def _read_all(self) -> list[Rating]:
        if not self.path.exists():
            return []
        try:
            with self.path.open(encoding="utf-8") as fh:
                data = json.load(fh)
        except (json.JSONDecodeError, OSError):
            return []
        return [Rating.from_dict(item) for item in data]

    def _write_all(self, ratings: list[Rating]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Atomar schreiben: erst temporäre Datei, dann umbenennen.
        fd, tmp_name = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump([r.to_dict() for r in ratings], fh, ensure_ascii=False, indent=2)
            os.replace(tmp_name, self.path)
        except BaseException:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
            raise

    def add_rating(self, rating: Rating) -> None:
        with _LOCK:
            ratings = self._read_all()
            ratings.append(rating)
            self._write_all(ratings)

    def get_ratings(self, article_slug: str) -> list[Rating]:
        with _LOCK:
            return [r for r in self._read_all() if r.article_slug == article_slug]

    def get_summary(self, article_slug: str) -> RatingSummary:
        return RatingSummary.from_ratings(article_slug, self.get_ratings(article_slug))

    def get_summaries(self, article_slugs: list[str]) -> dict[str, RatingSummary]:
        with _LOCK:
            ratings = self._read_all()
        return {
            slug: RatingSummary.from_ratings(slug, [r for r in ratings if r.article_slug == slug])
            for slug in article_slugs
        }
