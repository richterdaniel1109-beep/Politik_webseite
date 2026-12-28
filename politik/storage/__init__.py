"""Speicherung der Bewertungen.

`get_rating_store()` wählt anhand der Einstellungen JSON oder SQLite.
Weitere Speicher (z. B. eine externe Datenbank) müssen nur `RatingStore` umsetzen.
"""

from __future__ import annotations

from pathlib import Path

from politik.storage.base import RatingStore
from politik.storage.json_store import JsonRatingStore
from politik.storage.sqlite_store import SqliteRatingStore

_STORES: dict[str, type[RatingStore]] = {
    "json": JsonRatingStore,
    "sqlite": SqliteRatingStore,
}


def get_rating_store(backend: str, path: str | Path) -> RatingStore:
    try:
        return _STORES[backend.lower()](Path(path))
    except KeyError as exc:
        raise ValueError(f"Unbekannter Speicher: {backend!r}. Verfügbar: {', '.join(_STORES)}") from exc


__all__ = ["RatingStore", "JsonRatingStore", "SqliteRatingStore", "get_rating_store"]
