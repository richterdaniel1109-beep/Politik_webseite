"""Tests für verwandte Artikel, nächsten Artikel, Themenfilter und gespeicherte Artikel."""

from __future__ import annotations

import sys
import unittest
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from politik.bookmarks import Bookmarks  # noqa: E402
from politik.models import Article  # noqa: E402
from politik.services import ArticleService  # noqa: E402
from politik.sources import get_source  # noqa: E402
from politik.ui.article_extras import _safe_image, tag_href  # noqa: E402


def make(slug: str, rubrik: str, tags: tuple[str, ...], day: int) -> Article:
    return Article(
        slug=slug,
        title=slug,
        summary="",
        body="",
        rubrik=rubrik,
        kind="meldung",
        published_at=datetime(2026, 12, 1) + timedelta(days=day),
        tags=tags,
    )


class FakeSource:
    def __init__(self, articles: list[Article]) -> None:
        self._articles = articles

    def load_articles(self) -> list[Article]:
        return list(self._articles)

    def load_rubriken(self):
        return []

    def load_news(self):
        return []


class ArticleFeaturesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.a = make("a", "politik", ("EU", "Gesetze"), 5)
        self.b = make("b", "politik", (), 4)
        self.c = make("c", "welt", ("eu", "Gesetze"), 3)
        self.d = make("d", "welt", ("Klima",), 6)
        self.e = make("e", "einzeln", ("Gesetze",), 2)
        self.service = ArticleService(FakeSource([self.a, self.b, self.c, self.d, self.e]))

    def test_related_ranked_by_shared_tags_and_rubrik(self) -> None:
        related = self.service.related(self.a, limit=4)
        self.assertEqual([a.slug for a in related], ["c", "b", "e", "d"])
        self.assertNotIn(self.a, related)

    def test_related_limit_and_exclusion(self) -> None:
        self.assertEqual([a.slug for a in self.service.related(self.a, limit=2)], ["c", "b"])
        self.assertEqual(
            [a.slug for a in self.service.related(self.a, limit=4, exclude=("c",))],
            ["b", "e", "d"],
        )
        self.assertEqual(self.service.related(self.a, limit=0), [])

    def test_next_article_in_same_rubrik_cycles(self) -> None:
        self.assertEqual(self.service.next_article(self.a), self.b)
        self.assertEqual(self.service.next_article(self.b), self.a)

    def test_next_article_fallback_and_single(self) -> None:
        # e ist der einzige Artikel seiner Rubrik und der älteste: weiter mit dem neuesten.
        self.assertEqual(self.service.next_article(self.e), self.d)
        single = ArticleService(FakeSource([self.a]))
        self.assertIsNone(single.next_article(self.a))
        self.assertEqual(single.related(self.a), [])

    def test_tag_filter(self) -> None:
        self.assertEqual([a.slug for a in self.service.articles_by_tag("EU")], ["a", "c"])
        self.assertEqual([a.slug for a in self.service.articles_by_tag("  gesetze ")], ["a", "c", "e"])
        self.assertEqual(self.service.articles_by_tag("unbekannt"), [])
        self.assertEqual(self.service.articles_by_tag(None), [])
        self.assertEqual(tag_href("Außenpolitik & EU"), "?thema=Au%C3%9Fenpolitik+%26+EU")

    def test_model_tags_and_optional_metadata(self) -> None:
        article = Article.from_dict({
            "slug": "x",
            "title": "X",
            "published_at": "2026-12-01T10:00:00",
            "tags": ["EU", " eu ", "", "Klima"],
            "themen": ["Wahlen", "Klima"],
            "author": "Testredaktion",
            "image": "https://example.org/bild.jpg",
        })
        self.assertEqual(article.tags, ("EU", "Klima", "Wahlen"))
        self.assertEqual(article.author, "Testredaktion")
        self.assertEqual(article.image, "https://example.org/bild.jpg")
        plain = Article.from_dict({"slug": "y", "title": "Y", "published_at": "2026-12-01T10:00:00"})
        self.assertEqual(plain.tags, ())
        self.assertIsNone(plain.image)
        self.assertEqual(plain.author, "Redaktion")

    def test_sample_articles_have_topics(self) -> None:
        service = ArticleService(get_source("sample"))
        for article in service.articles():
            self.assertTrue(article.tags, article.slug)
            self.assertEqual(len(service.related(article)), 4)
            following = service.next_article(article)
            self.assertIsNotNone(following)
            self.assertNotEqual(following.slug, article.slug)

    def test_bookmarks(self) -> None:
        state: dict = {}
        bookmarks = Bookmarks(state)
        self.assertEqual(bookmarks.articles(self.service), [])
        self.assertTrue(bookmarks.toggle("a"))
        self.assertTrue(bookmarks.toggle("c"))
        self.assertEqual([a.slug for a in bookmarks.articles(self.service)], ["c", "a"])
        self.assertTrue(Bookmarks(state).contains("a"))
        self.assertFalse(Bookmarks({}).contains("a"))
        self.assertFalse(bookmarks.toggle("a"))
        self.assertEqual(bookmarks.slugs(), ["c"])
        bookmarks.remove("c")
        bookmarks.remove("c")
        self.assertEqual(bookmarks.slugs(), [])
        with self.assertRaises(ValueError):
            bookmarks.toggle("")

    def test_bookmarks_skip_deleted_articles(self) -> None:
        bookmarks = Bookmarks({})
        bookmarks.toggle("a")
        bookmarks.toggle("geloescht")
        self.assertEqual(bookmarks.articles(self.service), [self.a])

    def test_image_urls(self) -> None:
        self.assertEqual(_safe_image("https://example.org/a.jpg"), "https://example.org/a.jpg")
        self.assertEqual(_safe_image("app/static/a.jpg"), "app/static/a.jpg")
        self.assertIsNone(_safe_image("javascript:alert(1)"))
        self.assertIsNone(_safe_image(None))
        self.assertEqual(replace(self.a, image=None).image, None)


if __name__ == "__main__":
    unittest.main()
