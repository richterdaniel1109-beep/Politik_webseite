"""Bildpfade und Bildnachweise.

Regel: Selbst erzeugte Bilder (ki_generiert = true) werden immer mit
„Bild: KI-generiert“ beschriftet. Bilder aus dem Netz nennen Quelle und Lizenz.
"""

from __future__ import annotations

import html
from pathlib import Path
from urllib.parse import urlsplit

from politik.models import Article

AI_CAPTION = "Bild: KI-generiert"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def safe_image(image: str | None) -> str | None:
    """Erlaubt http(s)-Adressen und relative Pfade, keine anderen Schemata."""
    if not image:
        return None
    image = image.strip()
    parts = urlsplit(image)
    if parts.scheme in ("http", "https") and parts.netloc:
        return image
    if not parts.scheme and not parts.netloc and not image.startswith("//"):
        return image
    return None


def public_image_src(image: str | None) -> str | None:
    """Wandelt einen Repo-Pfad unter static/ in die von Streamlit ausgelieferte Adresse um."""
    image = safe_image(image)
    if not image:
        return None
    if image.startswith(("http://", "https://", "app/static/")):
        return image
    if image.startswith("/static/"):
        relative = image.lstrip("/")
        if not (Path(__file__).resolve().parent.parent / relative).is_file():
            return None
        return "app" + image
    if image.startswith("static/"):
        if not (Path(__file__).resolve().parent.parent / image).is_file():
            return None
        return "app/" + image
    return image


def _safe_http(url: str | None) -> str | None:
    if not url:
        return None
    parts = urlsplit(url.strip())
    if parts.scheme in ("http", "https") and parts.netloc:
        return url.strip()
    return None


def image_caption(article: Article) -> str:
    """Bildunterschrift als reiner Text."""
    if not article.image:
        return ""
    if article.ki_generiert:
        tool = (article.bild_quelle or "").strip()
        if tool and tool.casefold() not in {"ki-generiert", "ki", "bild: ki-generiert"}:
            return f"{AI_CAPTION} ({tool})"
        return AI_CAPTION
    bits = [part.strip() for part in (article.bild_quelle, article.bild_lizenz) if part and part.strip()]
    if bits:
        return "Bild: " + ", ".join(bits)
    return "Bild: Quelle nicht angegeben"


def image_caption_html(article: Article) -> str:
    """Bildunterschrift als HTML. Bei Netzbildern wird die Quelle verlinkt, wenn eine Adresse vorliegt."""
    text = image_caption(article)
    if not text:
        return ""
    source_url = None if article.ki_generiert else _safe_http(article.bild_url_quelle)
    if source_url:
        inner = (
            f'<a href="{esc(source_url)}" target="_blank" rel="noopener noreferrer">{esc(text)}</a>'
        )
    else:
        inner = esc(text)
    return f'<figcaption class="pw-image-caption">{inner}</figcaption>'


def image_alt(article: Article) -> str:
    if article.ki_generiert:
        return f"Illustration zu: {article.title} (KI-generiert)"
    return f"Bild zu: {article.title}"
