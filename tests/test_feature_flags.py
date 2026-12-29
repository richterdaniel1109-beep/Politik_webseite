import os
import sys
import tempfile
import re
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import streamlit as st
from streamlit.testing.v1 import AppTest

from politik import config
from politik.bookmarks import BOOKMARKS_KEY
from politik.services import RatingService

ARTICLE = "bundestag-wie-gesetze-entstehen"


def page_text(at: AppTest) -> str:
    parts = []
    for kind in ("markdown", "caption", "subheader", "title", "info", "warning"):
        parts.extend(str(element.value) for element in getattr(at, kind))
    parts.extend(str(button.label) for button in at.button)
    return "\n".join(parts)


class FeatureFlagTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.storage = Path(self.tmp.name) / "ratings.json"
        env = patch.dict(os.environ, {
            "POLITIK_STORAGE_BACKEND": "json",
            "POLITIK_STORAGE_PATH": str(self.storage),
        })
        env.start()
        self.addCleanup(env.stop)
        st.cache_resource.clear()
        self.addCleanup(st.cache_resource.clear)

    def run_app(self, **params):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
        at.query_params.update(params)
        at.run()
        self.assertFalse(at.exception, [e.value for e in at.exception])
        return at

    def test_features_disabled_by_default(self):
        self.assertFalse(config.FEATURE_BOOKMARKS)
        self.assertFalse(config.FEATURE_RATINGS)

    def test_disabled_features_are_hidden_and_write_nothing(self):
        defaults = [ROOT / "data" / "ratings.json", ROOT / "data" / "ratings.sqlite3"]
        before = {p: p.read_bytes() if p.exists() else None for p in defaults}
        for backend in ("json", "sqlite"):
            path = Path(self.tmp.name) / backend
            with patch.dict(os.environ, {
                "POLITIK_STORAGE_BACKEND": backend,
                "POLITIK_STORAGE_PATH": str(path),
            }):
                st.cache_resource.clear()
                with patch("politik.services.get_rating_store") as store:
                    for params in ({}, {"artikel": ARTICLE}, {"seite": "gespeichert"},
                                   {"seite": "erklaerungen"}, {"seite": "ueber"}):
                        at = self.run_app(**params)
                        text = page_text(at)
                        for hidden in ("seite=gespeichert", "Am besten bewertet", "noch keine Bewertung",
                                       "Diesen Artikel bewerten", "#### Bewertung"):
                            self.assertNotIn(hidden, text, (params, hidden))
                        self.assertNotIn("Speichern", [b.label for b in at.button])
                        self.assertNotIn(BOOKMARKS_KEY, at.session_state)
                        if "artikel" in params:
                            self.assertIn("WhatsApp", text)
                        if params == {"seite": "gespeichert"}:
                            self.assertIn("pw-hero", text)
                    store.assert_not_called()
                self.assertFalse(path.exists())
        after = {p: p.read_bytes() if p.exists() else None for p in defaults}
        self.assertEqual(before, after)

    def test_disabled_rating_service_cannot_open_or_write_storage(self):
        settings = config.Settings.load()
        with self.assertRaises(RuntimeError):
            RatingService.from_settings(settings)
        self.assertFalse(self.storage.exists())

        with patch.object(config, "FEATURE_RATINGS", True):
            service = RatingService.from_settings(settings)
            service.rate(ARTICLE, 4, 4, 4)
        saved = self.storage.read_bytes()
        with self.assertRaises(RuntimeError):
            service.rate(ARTICLE, 1, 1, 1)
        self.assertEqual(self.storage.read_bytes(), saved)

    def test_features_can_be_enabled_again(self):
        with patch.object(config, "FEATURE_BOOKMARKS", True), patch.object(config, "FEATURE_RATINGS", True):
            at = self.run_app(artikel=ARTICLE)
            text = page_text(at)
            self.assertIn("seite=gespeichert", text)
            self.assertIn("#### Bewertung", text)
            save = next(b for b in at.button if b.label == "Speichern")
            save.click().run()
            self.assertIn(ARTICLE, list(at.session_state[BOOKMARKS_KEY]))
            saved = self.run_app(seite="gespeichert")
            self.assertIn("Gespeicherte Artikel", [e.value for e in saved.subheader])
            home = self.run_app()
            self.assertIn("Am besten bewertet", page_text(home))

    def test_privacy_about_and_promise_pages(self):
        privacy = page_text(self.run_app(seite="datenschutz"))
        self.assertIn("[Name, Anschrift, E-Mail – wird ergänzt]", privacy)
        self.assertIn("https://www.snowflake.com/en/legal/privacy/privacy-policy/", privacy)
        self.assertIn("LDI NRW", privacy)
        self.assertIn("Dezember 2026", privacy)
        about = page_text(self.run_app(seite="ueber"))
        self.assertIn("Über diese Seite", [e.value for e in self.run_app(seite="ueber").subheader])
        for text in (privacy, about, page_text(self.run_app())):
            self.assertIn("Werbefrei", text)
            self.assertIn("Kostenlos", text)
            self.assertIn("Ohne Tracking", text)

    def test_usage_statistics_disabled(self):
        text = (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")
        match = re.search(r"\[browser\]\s*(?:#[^\n]*\n\s*)*gatherUsageStats\s*=\s*false", text)
        self.assertIsNotNone(match)

    def test_application_contains_no_automatically_loaded_external_styles_or_scripts(self):
        import re
        pattern = re.compile(
            r"""(?:@import\s+(?:url\()?|url\(\s*|<(?:script|img|iframe|link)[^>]+(?:src|href)\s*=\s*)["']?(?:https?:)?//""",
            re.IGNORECASE,
        )
        for path in [ROOT / "app.py", *(ROOT / "politik").rglob("*.py")]:
            self.assertIsNone(pattern.search(path.read_text(encoding="utf-8")), str(path))


if __name__ == "__main__":
    unittest.main()
