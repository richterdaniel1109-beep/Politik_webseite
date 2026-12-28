"""Kleine Tests für Bewertungsspeicher, Slug-Suche und Teilen-Links.

Ausführen:  python -m unittest discover -s tests -v
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from politik.models import Rating  # noqa: E402
from politik.services import ArticleService, RatingService, article_url, share_links  # noqa: E402
from politik.sources import get_source  # noqa: E402
from politik.storage import get_rating_store  # noqa: E402


class SlugLookupTest(unittest.TestCase):
    def setUp(self) -> None:
        self.service = ArticleService(get_source("sample"))

    def test_sample_data_loaded(self) -> None:
        self.assertGreaterEqual(len(self.service.articles()), 5)
        self.assertGreaterEqual(len(self.service.rubriken()), 3)
        self.assertGreater(len(self.service.news()), 0)

    def test_lookup_existing_slug(self) -> None:
        article = self.service.article_by_slug("russland-ukraine-krieg-historischer-kontext")
        self.assertIsNotNone(article)
        assert article is not None
        self.assertEqual(article.kind, "erklaerung")
        self.assertTrue(article.is_sample)

    def test_lookup_unknown_or_empty_slug(self) -> None:
        self.assertIsNone(self.service.article_by_slug("gibt-es-nicht"))
        self.assertIsNone(self.service.article_by_slug(""))
        self.assertIsNone(self.service.article_by_slug(None))

    def test_slugs_are_unique(self) -> None:
        slugs = [a.slug for a in self.service.articles()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_news_links_point_to_existing_articles(self) -> None:
        for item in self.service.news():
            if item.article_slug:
                self.assertIsNotNone(self.service.article_by_slug(item.article_slug), item.id)

    def test_news_sorted_newest_first(self) -> None:
        dates = [n.published_at for n in self.service.news()]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_search(self) -> None:
        hits = self.service.search("Bundesrat")
        self.assertTrue(any(a.slug == "bundestag-wie-gesetze-entstehen" for a in hits))


class RatingModelTest(unittest.TestCase):
    def test_overall_is_average(self) -> None:
        rating = Rating("x", 5, 4, 3)
        self.assertAlmostEqual(rating.overall, 4.0)

    def test_invalid_values_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Rating("x", 0, 3, 3)
        with self.assertRaises(ValueError):
            Rating("x", 6, 3, 3)


class RatingStoreTest(unittest.TestCase):
    def _check_backend(self, backend: str, filename: str) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = get_rating_store(backend, Path(tmp) / filename)
            service = RatingService(store)
            slug = "eu-grundlagen-wie-die-eu-funktioniert"

            empty = service.summary(slug)
            self.assertEqual(empty.count, 0)
            self.assertIsNone(empty.overall)

            service.rate(slug, 5, 4, 3)  # 4.0
            service.rate(slug, 3, 3, 3)  # 3.0
            service.rate("anderer-artikel", 1, 1, 1)

            # Neu öffnen: Daten müssen gespeichert sein
            again = RatingService(get_rating_store(backend, Path(tmp) / filename))
            summary = again.summary(slug)
            self.assertEqual(summary.count, 2)
            self.assertAlmostEqual(summary.averages["verstaendlichkeit"], 4.0)
            self.assertAlmostEqual(summary.averages["neutralitaet"], 3.5)
            self.assertAlmostEqual(summary.averages["faktengehalt"], 3.0)
            self.assertAlmostEqual(summary.overall or 0, 3.5)

            summaries = again.summaries([slug, "anderer-artikel", "ohne"])
            self.assertEqual(summaries["anderer-artikel"].count, 1)
            self.assertEqual(summaries["ohne"].count, 0)

            with self.assertRaises(ValueError):
                again.rate(slug, 9, 1, 1)

    def test_json_store(self) -> None:
        self._check_backend("json", "ratings.json")

    def test_sqlite_store(self) -> None:
        self._check_backend("sqlite", "ratings.sqlite3")

    def test_unknown_backend(self) -> None:
        with self.assertRaises(ValueError):
            get_rating_store("oracle", "x")


class ShareTest(unittest.TestCase):
    def test_article_url_and_share_links(self) -> None:
        url = article_url("https://example.streamlit.app/", "bundestag-wie-gesetze-entstehen")
        self.assertEqual(url, "https://example.streamlit.app/?artikel=bundestag-wie-gesetze-entstehen")
        links = share_links(url, "Titel & Test")
        self.assertTrue(links.whatsapp.startswith("https://wa.me/?text="))
        self.assertIn("artikel%3Dbundestag-wie-gesetze-entstehen", links.whatsapp)
        self.assertTrue(links.x.startswith("https://x.com/intent/post?"))
        self.assertTrue(links.email.startswith("mailto:?"))


if __name__ == "__main__":
    unittest.main()
