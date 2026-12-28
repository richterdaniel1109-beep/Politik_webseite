"""Platzhalter-Pipeline: gibt Artikel unverändert zurück."""

from __future__ import annotations

from politik.models import Article
from politik.processing.base import ProcessingPipeline


class NoOpPipeline(ProcessingPipeline):
    name = "noop"

    def process(self, articles: list[Article]) -> list[Article]:
        return list(articles)
