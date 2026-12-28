"""Datenklassen der Anwendung."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

# Die drei Bewertungskriterien (Schlüssel -> Beschriftung)
RATING_CRITERIA: dict[str, str] = {
    "verstaendlichkeit": "Verständlichkeit",
    "neutralitaet": "Ausgewogenheit/Neutralität",
    "faktengehalt": "Faktengehalt/Informationsqualität",
}

ARTICLE_KINDS = ("meldung", "erklaerung")


def normalize_tags(values) -> tuple[str, ...]:
    """Entfernt leere und doppelte Themen (ohne Beachtung der Groß-/Kleinschreibung)."""
    if not values:
        return ()
    if isinstance(values, str):
        values = [values]
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        tag = str(value).strip()
        if tag and tag.casefold() not in seen:
            seen.add(tag.casefold())
            result.append(tag)
    return tuple(result)


def parse_datetime(value: str) -> datetime:
    """Liest ISO-Zeitstempel (auch mit 'Z')."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@dataclass(frozen=True)
class Rubrik:
    """Eine Rubrik, z. B. 'Russland-Ukraine-Krieg'."""

    slug: str
    name: str
    description: str


@dataclass(frozen=True)
class Article:
    """Ein Artikel – entweder eine Meldung oder eine Erklärung."""

    slug: str
    title: str
    summary: str
    body: str  # Markdown
    rubrik: str  # Rubrik-Slug
    kind: str  # "meldung" oder "erklaerung"
    published_at: datetime
    updated_at: datetime | None = None
    sources: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    is_sample: bool = True
    author: str = "Redaktion"
    image: str | None = None  # URL oder Pfad eines vorhandenen Bildes
    bild_quelle: str = ""  # Quelle bzw. bei KI-Bildern optional das Werkzeug
    bild_lizenz: str = ""
    bild_url_quelle: str = ""  # Seite, von der ein Netzbild stammt
    ki_generiert: bool = False

    @classmethod
    def from_dict(cls, data: dict) -> "Article":
        kind = data.get("kind", "meldung")
        if kind not in ARTICLE_KINDS:
            raise ValueError(f"Unbekannte Artikelart: {kind!r} ({data.get('slug')})")
        updated = data.get("updated_at")
        return cls(
            slug=str(data["slug"]),
            title=str(data["title"]),
            summary=str(data.get("summary", "")),
            body=str(data.get("body", "")),
            rubrik=str(data.get("rubrik", "")),
            kind=kind,
            published_at=parse_datetime(data["published_at"]),
            updated_at=parse_datetime(updated) if updated else None,
            sources=tuple(data.get("sources", [])),
            tags=normalize_tags(list(normalize_tags(data.get("tags"))) + list(normalize_tags(data.get("themen")))),
            is_sample=bool(data.get("is_sample", True)),
            author=str(data.get("author") or "Redaktion"),
            image=str(data["image"]).strip() if data.get("image") else None,
            bild_quelle=str(data.get("bild_quelle") or "").strip(),
            bild_lizenz=str(data.get("bild_lizenz") or "").strip(),
            bild_url_quelle=str(data.get("bild_url_quelle") or "").strip(),
            ki_generiert=bool(data.get("ki_generiert", False)),
        )


def reading_minutes(article: "Article", words_per_minute: int = 200) -> int:
    """Geschätzte Lesezeit in Minuten, mindestens 1."""
    words = len(f"{article.title} {article.summary} {article.body}".split())
    return max(1, round(words / words_per_minute))


@dataclass(frozen=True)
class NewsItem:
    """Eine kurze Meldung für Ticker und 'Aktuelle Meldungen'."""

    id: str
    headline: str
    published_at: datetime
    article_slug: str | None = None
    rubrik: str = ""
    is_sample: bool = True

    @classmethod
    def from_dict(cls, data: dict) -> "NewsItem":
        return cls(
            id=str(data["id"]),
            headline=str(data["headline"]),
            published_at=parse_datetime(data["published_at"]),
            article_slug=data.get("article_slug") or None,
            rubrik=str(data.get("rubrik", "")),
            is_sample=bool(data.get("is_sample", True)),
        )


@dataclass(frozen=True)
class Rating:
    """Eine einzelne Bewertung eines Artikels (je Kriterium 1–5 Sterne)."""

    article_slug: str
    verstaendlichkeit: int
    neutralitaet: int
    faktengehalt: int
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        for key in RATING_CRITERIA:
            value = getattr(self, key)
            if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 5:
                raise ValueError(f"{RATING_CRITERIA[key]}: Wert muss zwischen 1 und 5 liegen.")

    @property
    def overall(self) -> float:
        """Gesamtbewertung = Durchschnitt der drei Kriterien."""
        return (self.verstaendlichkeit + self.neutralitaet + self.faktengehalt) / 3

    def to_dict(self) -> dict:
        return {
            "article_slug": self.article_slug,
            "verstaendlichkeit": self.verstaendlichkeit,
            "neutralitaet": self.neutralitaet,
            "faktengehalt": self.faktengehalt,
            "created_at": self.created_at.isoformat(timespec="seconds"),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Rating":
        return cls(
            article_slug=str(data["article_slug"]),
            verstaendlichkeit=int(data["verstaendlichkeit"]),
            neutralitaet=int(data["neutralitaet"]),
            faktengehalt=int(data["faktengehalt"]),
            created_at=parse_datetime(data["created_at"]) if data.get("created_at") else datetime.now(),
        )


@dataclass(frozen=True)
class RatingSummary:
    """Zusammengefasste Bewertungen eines Artikels."""

    article_slug: str
    count: int
    averages: dict[str, float]  # Kriterium -> Durchschnitt

    @property
    def overall(self) -> float | None:
        """Gesamtsterne = Durchschnitt der drei Kriterien-Durchschnitte."""
        if self.count == 0:
            return None
        return sum(self.averages[k] for k in RATING_CRITERIA) / len(RATING_CRITERIA)

    @classmethod
    def from_ratings(cls, slug: str, ratings: list[Rating]) -> "RatingSummary":
        count = len(ratings)
        averages = {
            key: (sum(getattr(r, key) for r in ratings) / count if count else 0.0)
            for key in RATING_CRITERIA
        }
        return cls(article_slug=slug, count=count, averages=averages)
