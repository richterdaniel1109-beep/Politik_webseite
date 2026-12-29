"""Fachlogik: Artikel-Dienst, Bewertungen und Teilen-Links.

Dieses Modul kennt kein Streamlit (außer beim Ermitteln der Basis-URL) und kann
daher einfach getestet werden.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import quote, urlencode, urlsplit, urlunsplit

from politik import config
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

    def articles_by_tag(self, tag: str | None) -> list[Article]:
        """Artikel mit genau diesem Thema, neueste zuerst."""
        if not tag or not tag.strip():
            return []
        wanted = tag.strip().casefold()
        matches = [
            a for a in self.articles()
            if any(t.casefold() == wanted for t in a.tags)
        ]
        return sorted(matches, key=lambda a: a.published_at, reverse=True)

    def related(self, article: Article, limit: int = 4, exclude: tuple[str, ...] = ()) -> list[Article]:
        """Verwandte Artikel nach gemeinsamer Rubrik und gemeinsamen Themen.

        Gibt es zu wenige Treffer, wird mit den neuesten übrigen Artikeln aufgefüllt.
        """
        if limit <= 0:
            return []
        own_tags = {t.casefold() for t in article.tags}
        skipped = {article.slug, *exclude}
        candidates = [a for a in self.articles() if a.slug not in skipped]

        def score(other: Article) -> int:
            shared = len(own_tags & {t.casefold() for t in other.tags})
            same_rubrik = 3 if other.rubrik and other.rubrik == article.rubrik else 0
            return same_rubrik + 2 * shared

        candidates.sort(key=lambda a: (score(a), a.published_at), reverse=True)
        return candidates[:limit]

    def next_article(self, article: Article) -> Article | None:
        """Nächster Artikel derselben Rubrik (neueste zuerst, danach von vorn).

        Ist der Artikel der einzige seiner Rubrik, gilt die Reihenfolge aller Artikel.
        """
        everything = sorted(self.articles(), key=lambda a: a.published_at, reverse=True)
        same = [a for a in everything if a.rubrik == article.rubrik]
        pool = same if len(same) > 1 else everything
        slugs = [a.slug for a in pool]
        if article.slug not in slugs:
            return next((a for a in everything if a.slug != article.slug), None)
        if len(pool) <= 1:
            return None
        return pool[(slugs.index(article.slug) + 1) % len(pool)]

    def best_rated(self, ratings: "RatingService", limit: int = 4) -> list[tuple[Article, RatingSummary]]:
        """Artikel mit Bewertungen, beste Gesamtnote zuerst.

        Ohne Bewertungen bleibt die Liste leer.
        """
        if limit <= 0:
            return []
        articles = self.articles()
        summaries = ratings.summaries([a.slug for a in articles])
        rated = [
            (article, summaries[article.slug])
            for article in articles
            if article.slug in summaries and summaries[article.slug].count
        ]
        rated.sort(
            key=lambda pair: (pair[1].overall or 0, pair[1].count, pair[0].published_at),
            reverse=True,
        )
        return rated[:limit]

    # --- Meldungen ----------------------------------------------------
    def news(self, limit: int | None = None) -> list[NewsItem]:
        items = self.source.load_news()
        return items[:limit] if limit else items


class RatingService:
    """Bewertungen speichern und zusammenfassen."""

    def __init__(self, store: RatingStore, *, enforce_feature_flag: bool = False) -> None:
        self.store = store
        self.enforce_feature_flag = enforce_feature_flag

    @classmethod
    def from_settings(cls, settings: Settings) -> "RatingService":
        if not config.FEATURE_RATINGS:
            raise RuntimeError("Bewertungen sind deaktiviert.")
        return cls(
            get_rating_store(settings.storage_backend, settings.storage_path),
            enforce_feature_flag=True,
        )

    def rate(self, slug: str, verstaendlichkeit: int, neutralitaet: int, faktengehalt: int) -> Rating:
        if self.enforce_feature_flag and not config.FEATURE_RATINGS:
            raise RuntimeError("Bewertungen sind deaktiviert.")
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
