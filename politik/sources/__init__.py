"""Datenquellen.

`get_source()` liefert die konfigurierte Quelle. Neue Quellen (RSS, Scraper, API)
müssen nur `ContentSource` implementieren und hier registriert werden.
"""

from __future__ import annotations

from politik.sources.base import ContentSource
from politik.sources.rss import RssSource
from politik.sources.sample import SampleSource

_SOURCES: dict[str, type[ContentSource]] = {
    "sample": SampleSource,
    "rss": RssSource,  # Platzhalter für später
}


def get_source(name: str = "sample") -> ContentSource:
    try:
        return _SOURCES[name]()
    except KeyError as exc:
        raise ValueError(f"Unbekannte Datenquelle: {name!r}. Verfügbar: {', '.join(_SOURCES)}") from exc


__all__ = ["ContentSource", "SampleSource", "RssSource", "get_source"]
