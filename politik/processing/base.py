"""Schnittstelle für die Verarbeitung von Artikeln."""

from __future__ import annotations

from abc import ABC, abstractmethod

from politik.models import Article


class ProcessingPipeline(ABC):
    """Verarbeitet Artikel, bevor sie angezeigt oder gespeichert werden.

    Spätere Schritte könnten sein:
    - Umformulieren in einfache, nüchterne Sprache (KI)
    - Prüfen auf Neutralität und Kennzeichnen von Meinungen
    - Zuordnen zu Rubriken, Erzeugen von Zusammenfassungen
    - Dubletten entfernen
    """

    name: str = "base"

    @abstractmethod
    def process(self, articles: list[Article]) -> list[Article]:
        """Gibt die verarbeiteten Artikel zurück."""
