"""Beispiel-Datenquelle: liest JSON-Dateien aus dem Ordner `data/`."""

from __future__ import annotations

import json
from pathlib import Path

from politik.config import DATA_DIR
from politik.models import Article, NewsItem, Rubrik
from politik.sources.base import ContentSource


def _read_json(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ValueError(f"{path.name}: JSON-Liste erwartet.")
    return data


class SampleSource(ContentSource):
    """Liest klar gekennzeichnete Beispiel-Daten aus JSON-Dateien."""

    name = "sample"

    def __init__(self, data_dir: Path = DATA_DIR) -> None:
        self.data_dir = Path(data_dir)

    def load_rubriken(self) -> list[Rubrik]:
        return [
            Rubrik(
                slug=str(item["slug"]),
                name=str(item["name"]),
                description=str(item.get("description", "")),
                icon=str(item.get("icon", "📁")),
            )
            for item in _read_json(self.data_dir / "rubriken.json")
        ]

    def load_articles(self) -> list[Article]:
        articles = [Article.from_dict(item) for item in _read_json(self.data_dir / "artikel.json")]
        return sorted(articles, key=lambda a: a.published_at, reverse=True)

    def load_news(self) -> list[NewsItem]:
        news = [NewsItem.from_dict(item) for item in _read_json(self.data_dir / "meldungen.json")]
        return sorted(news, key=lambda n: n.published_at, reverse=True)
