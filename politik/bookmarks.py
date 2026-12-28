"""Gespeicherte Artikel einer Sitzung (ohne Anmeldung)."""

from __future__ import annotations

from collections.abc import MutableMapping

from politik.models import Article

BOOKMARKS_KEY = "pw_bookmarks"


class Bookmarks:
    """Merkt sich Artikel-Slugs in einem Sitzungsspeicher, z. B. st.session_state."""

    def __init__(self, state: MutableMapping) -> None:
        self.state = state

    def slugs(self) -> list[str]:
        """Gespeicherte Artikel, zuletzt gespeicherte zuerst."""
        return list(self.state.get(BOOKMARKS_KEY, []))

    def contains(self, slug: str) -> bool:
        return slug in self.slugs()

    def toggle(self, slug: str) -> bool:
        """Speichert den Artikel oder entfernt ihn. Gibt zurück, ob er danach gespeichert ist."""
        if not slug:
            raise ValueError("Kein Artikel angegeben.")
        slugs = self.slugs()
        if slug in slugs:
            slugs.remove(slug)
            saved = False
        else:
            slugs.insert(0, slug)
            saved = True
        self.state[BOOKMARKS_KEY] = slugs
        return saved

    def remove(self, slug: str) -> None:
        self.state[BOOKMARKS_KEY] = [s for s in self.slugs() if s != slug]

    def articles(self, service) -> list[Article]:
        result = []
        for slug in self.slugs():
            article = service.article_by_slug(slug)
            if article is not None:
                result.append(article)
        return result
