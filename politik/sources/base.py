"""Schnittstelle für Datenquellen."""

from __future__ import annotations

from abc import ABC, abstractmethod

from politik.models import Article, NewsItem, Rubrik


class ContentSource(ABC):
    """Liefert Rubriken, Artikel und Kurzmeldungen.

    Spätere Implementierungen (RSS-Feeds, Scraper, Nachrichten-APIs) geben
    dieselben Datenklassen zurück. Die Oberfläche muss dafür nicht geändert werden.
    """

    name: str = "base"

    @abstractmethod
    def load_rubriken(self) -> list[Rubrik]:
        """Alle Rubriken."""

    @abstractmethod
    def load_articles(self) -> list[Article]:
        """Alle Artikel (Meldungen und Erklärungen)."""

    @abstractmethod
    def load_news(self) -> list[NewsItem]:
        """Kurzmeldungen für Ticker und 'Aktuelle Meldungen', neueste zuerst."""
