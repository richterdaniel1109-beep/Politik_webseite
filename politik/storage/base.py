"""Schnittstelle für die Speicherung von Bewertungen."""

from __future__ import annotations

from abc import ABC, abstractmethod

from politik.models import Rating, RatingSummary


class RatingStore(ABC):
    """Speichert Bewertungen und liefert Zusammenfassungen je Artikel."""

    @abstractmethod
    def add_rating(self, rating: Rating) -> None:
        """Speichert eine Bewertung."""

    @abstractmethod
    def get_ratings(self, article_slug: str) -> list[Rating]:
        """Alle Bewertungen eines Artikels."""

    @abstractmethod
    def get_summary(self, article_slug: str) -> RatingSummary:
        """Durchschnitte je Kriterium und Anzahl der Bewertungen."""

    def get_summaries(self, article_slugs: list[str]) -> dict[str, RatingSummary]:
        """Zusammenfassungen für mehrere Artikel (Standard: einzeln abfragen)."""
        return {slug: self.get_summary(slug) for slug in article_slugs}
