"""Platzhalter für eine spätere RSS-/Scraper-Quelle.

Geplante Umsetzung:
1. Feeds bzw. Seiten von Quellen mit Nutzungsrecht abrufen (z. B. mit `feedparser` oder `httpx`).
2. Einträge in `Article`/`NewsItem` umwandeln und einer Rubrik zuordnen.
3. Ergebnis an die Verarbeitungs-Pipeline (`politik.processing`) übergeben.
4. Optional in einer Datenbank zwischenspeichern.

Bis dahin ist diese Quelle nicht aktiv (Einstellung `POLITIK_DATA_SOURCE=sample`).
"""

from __future__ import annotations

from politik.models import Article, NewsItem, Rubrik
from politik.sources.base import ContentSource


class RssSource(ContentSource):
    """Noch nicht umgesetzt – dient als Vorlage für automatisches Holen von Artikeln."""

    name = "rss"

    def __init__(self, feed_urls: list[str] | None = None) -> None:
        self.feed_urls = feed_urls or []

    def load_rubriken(self) -> list[Rubrik]:
        raise NotImplementedError("RSS-Quelle ist noch nicht umgesetzt.")

    def load_articles(self) -> list[Article]:
        raise NotImplementedError("RSS-Quelle ist noch nicht umgesetzt.")

    def load_news(self) -> list[NewsItem]:
        raise NotImplementedError("RSS-Quelle ist noch nicht umgesetzt.")
