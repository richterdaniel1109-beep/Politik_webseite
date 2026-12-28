import json
import unittest
from pathlib import Path

from politik.images import image_caption, image_caption_html, public_image_src
from politik.models import Article, reading_minutes
from politik.services import ArticleService
from politik.sources.sample import SampleSource
from politik.storage.json_store import JsonRatingStore
from politik.services import RatingService

ROOT = Path(__file__).resolve().parent.parent


def make_article(**overrides) -> Article:
    data = {
        "slug": "test",
        "title": "Testartikel",
        "summary": "Kurz",
        "body": "Ein Satz.",
        "rubrik": "deutschland",
        "kind": "meldung",
        "published_at": "2026-12-01T10:00:00",
    }
    data.update(overrides)
    return Article.from_dict(data)


class ImageCaptionTests(unittest.TestCase):
    def test_ai_image_is_labeled(self):
        article = make_article(image="static/images/test.jpg", ki_generiert=True, bild_quelle="Anderes Werkzeug")
        self.assertTrue(article.ki_generiert)
        self.assertEqual(image_caption(article), "Bild: KI-generiert")
        self.assertEqual(
            image_caption_html(article),
            '<figcaption class="pw-image-caption">Bild: KI-generiert</figcaption>',
        )

    def test_ai_image_without_tool(self):
        article = make_article(image="static/images/test.jpg", ki_generiert=True)
        self.assertEqual(image_caption(article), "Bild: KI-generiert")

    def test_web_image_keeps_source_and_license(self):
        article = make_article(
            image="https://example.org/bild.jpg",
            ki_generiert=False,
            bild_quelle="Wikimedia Commons",
            bild_lizenz="CC BY-SA 4.0",
            bild_url_quelle="https://commons.wikimedia.org/wiki/File:Beispiel.jpg",
        )
        self.assertEqual(image_caption(article), "Bild: Wikimedia Commons, CC BY-SA 4.0")
        html = image_caption_html(article)
        self.assertIn("commons.wikimedia.org", html)
        self.assertNotIn("KI-generiert", html)

    def test_sample_articles_are_labeled_ai(self):
        articles = json.loads((ROOT / "data" / "artikel.json").read_text(encoding="utf-8"))
        self.assertTrue(articles)
        for item in articles:
            article = Article.from_dict(item)
            self.assertTrue(article.image, article.slug)
            self.assertTrue((ROOT / article.image).is_file(), article.image)
            self.assertTrue(article.ki_generiert, article.slug)
            self.assertEqual(image_caption(article), "Bild: KI-generiert", article.slug)
            self.assertEqual(article.bild_quelle, "", article.slug)

    def test_static_path_is_served_by_streamlit(self):
        self.assertEqual(public_image_src("static/images/bundestag-wie-gesetze-entstehen.jpg"), "app/static/images/bundestag-wie-gesetze-entstehen.jpg")
        self.assertEqual(public_image_src("https://example.org/a.jpg"), "https://example.org/a.jpg")
        self.assertIsNone(public_image_src("javascript:alert(1)"))
        self.assertIsNone(public_image_src("static/images/fehlt.jpg"))


class ReadingAndRatingTests(unittest.TestCase):
    def test_reading_time_at_least_one_minute(self):
        self.assertEqual(reading_minutes(make_article(title="A", summary="", body="kurz")), 1)
        long_body = " ".join(["Wort"] * 600)
        self.assertEqual(reading_minutes(make_article(title="", summary="", body=long_body)), 3)

    def test_best_rated_orders_by_score(self):
        import tempfile

        service = ArticleService(SampleSource(ROOT / "data"))
        with tempfile.TemporaryDirectory() as tmp:
            ratings = RatingService(JsonRatingStore(Path(tmp) / "ratings.json"))
            slugs = [a.slug for a in service.articles()]
            ratings.rate(slugs[0], 3, 3, 3)
            ratings.rate(slugs[1], 5, 5, 5)
            best = service.best_rated(ratings, limit=2)
            self.assertEqual(best[0][0].slug, slugs[1])
            self.assertEqual(best[1][0].slug, slugs[0])

    def test_search_finds_articles(self):
        service = ArticleService(SampleSource(ROOT / "data"))
        hits = service.search("Bundestag")
        self.assertTrue(hits)
        self.assertTrue(all("bundestag" in (a.title + a.summary + a.body + " ".join(a.tags)).lower() for a in hits))


if __name__ == "__main__":
    unittest.main()
