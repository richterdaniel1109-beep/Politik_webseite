"""Fachlogik: Artikel-Dienst, Bewertungen und Teilen-Links.

Dieses Modul kennt kein Streamlit (außer beim Ermitteln der Basis-URL) und kann
daher einfach getestet werden.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import quote, urlencode, urlsplit, urlunsplit

from politik.config import Settings
from politik.models import Article, NewsItem, Rating, RatingSummary, Rubrik
from politik.processing import ProcessingPipeline, get_pipeline
from politik.sources import ContentSource, get_source
from politik.storage import RatingStore, get_rating_store

ARTICLE_PARAM = "artikel"


class ArticleService:
    """Lädt Inhalte aus einer Datenquelle und schickt sie durch die Pipeline."""

    def __init__(self, source: ContentSource, pipeline: ProcessingPipeline | None = None) -> None:
        self.source = source
        self.pipeline = pipeline or get_pipeline("noop")
        self._articles: list[Article] | None = None

    @classmethod
    def from_settings(cls, settings: Settings) -> "ArticleService":
        return cls(get_source(settings.data_source))

    # --- Rubriken -----------------------------------------------------
    def rubriken(self) -> list[Rubrik]:
        return self.source.load_rubriken()

    def rubrik(self, slug: str) -> Rubrik | None:
        return next((r for r in self.rubriken() if r.slug == slug), None)

    def rubrik_name(self, slug: str) -> str:
        rubrik = self.rubrik(slug)
        return rubrik.name if rubrik else slug

    # --- Artikel ------------------------------------------------------
    def articles(self) -> list[Article]:
        if self._articles is None:
            self._articles = self.pipeline.process(self.source.load_articles())
        return list(self._articles)

    def article_by_slug(self, slug: str | None) -> Article | None:
        if not slug:
            return None
        slug = slug.strip()
        return next((a for a in self.articles() if a.slug == slug), None)

    def articles_by_kind(self, kind: str) -> list[Article]:
        return [a for a in self.articles() if a.kind == kind]

    def articles_by_rubrik(self, rubrik_slug: str, kind: str | None = None) -> list[Article]:
        return [
            a for a in self.articles()
            if a.rubrik == rubrik_slug and (kind is None or a.kind == kind)
        ]

    def search(self, query: str, articles: list[Article] | None = None) -> list[Article]:
        """Einfache Volltextsuche über Titel, Zusammenfassung, Text und Schlagworte."""
        pool = self.articles() if articles is None else articles
        terms = [t for t in query.lower().split() if t]
        if not terms:
            return list(pool)
        result = []
        for article in pool:
            haystack = " ".join(
                [article.title, article.summary, article.body, " ".join(article.tags)]
            ).lower()
            if all(term in haystack for term in terms):
                result.append(article)
        return result

    def related(self, article: Article, limit: int = 3) -> list[Article]:
        same = [a for a in self.articles() if a.slug != article.slug and a.rubrik == article.rubrik]
        return same[:limit]

    # --- Meldungen ----------------------------------------------------
    def news(self, limit: int | None = None) -> list[NewsItem]:
        items = self.source.load_news()
        return items[:limit] if limit else items


class RatingService:
    """Bewertungen speichern und zusammenfassen."""

    def __init__(self, store: RatingStore) -> None:
        self.store = store

    @classmethod
    def from_settings(cls, settings: Settings) -> "RatingService":
        return cls(get_rating_store(settings.storage_backend, settings.storage_path))

    def rate(self, slug: str, verstaendlichkeit: int, neutralitaet: int, faktengehalt: int) -> Rating:
        rating = Rating(
            article_slug=slug,
            verstaendlichkeit=int(verstaendlichkeit),
            neutralitaet=int(neutralitaet),
            faktengehalt=int(faktengehalt),
        )
        self.store.add_rating(rating)
        return rating

    def summary(self, slug: str) -> RatingSummary:
        return self.store.get_summary(slug)

    def summaries(self, slugs: list[str]) -> dict[str, RatingSummary]:
        return self.store.get_summaries(slugs)


# --- Teilen ---------------------------------------------------------------

def detect_base_url(configured: str = "") -> str:
    """Ermittelt die Basis-URL der App.

    Reihenfolge: konfigurierte URL (POLITIK_BASE_URL / secrets) >
    Adresse aus dem Browser (st.context.url) > Umgebungsvariable STREAMLIT-Port > localhost.
    """
    if configured:
        return configured.rstrip("/")
    try:
        import streamlit as st

        url = getattr(st.context, "url", None)
        if url:
            parts = urlsplit(url)
            if parts.scheme and parts.netloc:
                path = parts.path or "/"
                # Query und Fragment entfernen; Pfad ohne Dateinamen behalten
                if not path.endswith("/"):
                    path = path.rsplit("/", 1)[0] + "/"
                return urlunsplit((parts.scheme, parts.netloc, path, "", "")).rstrip("/")
    except Exception:  # noqa: BLE001 – außerhalb von Streamlit
        pass
    port = os.environ.get("STREAMLIT_SERVER_PORT", "8501")
    return f"http://localhost:{port}"


def article_url(base_url: str, slug: str) -> str:
    """Deep-Link zu einem Artikel: <Basis-URL>/?artikel=<slug>."""
    return f"{base_url.rstrip('/')}/?{urlencode({ARTICLE_PARAM: slug})}"


@dataclass(frozen=True)
class ShareLinks:
    url: str
    whatsapp: str
    x: str
    email: str


def share_links(url: str, title: str) -> ShareLinks:
    text = f"{title} – Politik einfach erklärt"
    return ShareLinks(
        url=url,
        whatsapp="https://wa.me/?" + urlencode({"text": f"{text} {url}"}),
        x="https://x.com/intent/post?" + urlencode({"text": text, "url": url}),
        email="mailto:?" + urlencode({"subject": text, "body": f"{title}\n\n{url}"}, quote_via=quote),
    )
