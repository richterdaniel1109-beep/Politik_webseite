"""Aktionen und weiterführende Inhalte auf der Artikelseite."""

from __future__ import annotations

from urllib.parse import urlencode, urlsplit

import streamlit as st

from politik import config
from politik.bookmarks import Bookmarks
from politik.models import Article
from politik.services import ArticleService, article_url, share_links
from politik.images import image_caption, public_image_src
from politik.ui import components as c

RUBRIK_COLORS = {
    "russland-ukraine-krieg": ("#1f3a5f", "#34577f"),
    "europaeische-union": ("#183b70", "#2d5a9a"),
    "bundestag-gesetzgebung": ("#303b4b", "#536174"),
    "deutschland": ("#3d3a46", "#625d6e"),
    "international": ("#1f4b50", "#3b6d70"),
}


def tag_href(tag: str) -> str:
    return "?" + urlencode({"thema": tag})


def _safe_image(image: str | None) -> str | None:
    if not image:
        return None
    parts = urlsplit(image)
    if parts.scheme in ("http", "https") and parts.netloc:
        return image
    if not parts.scheme and not parts.netloc and not image.startswith("//"):
        return image
    return None


def render_article_actions(article: Article, base_url: str) -> None:
    bookmarks = Bookmarks(st.session_state) if config.FEATURE_BOOKMARKS else None
    saved = bookmarks.contains(article.slug) if bookmarks is not None else False

    def toggle() -> None:
        if config.FEATURE_BOOKMARKS:
            Bookmarks(st.session_state).toggle(article.slug)

    with st.container(key="pw-article-actions", horizontal=True, gap="small", wrap=True):
        if config.FEATURE_BOOKMARKS:
            with st.container(key="pw-bookmark", width="content"):
                st.button(
                    "Gespeichert" if saved else "Speichern",
                    key=f"bookmark-{article.slug}",
                    on_click=toggle,
                )
        with st.container(key="pw-share", width="content"):
            with st.popover("Teilen", key=f"share-{article.slug}"):
                st.markdown("**Artikel teilen**")
                c.render_share(share_links(article_url(base_url, article.slug), article.title))

    if saved:
        st.markdown(
            '<div class="pw-saved-hint">Für diese Sitzung gespeichert. '
            f'<a href="{c.esc(c.page_href("gespeichert"))}" target="_self">Gespeicherte Artikel anzeigen</a></div>',
            unsafe_allow_html=True,
        )


def _meta(article: Article) -> str:
    return (
        f'<div class="pw-aside-meta"><span>{c.esc(article.author)}</span>'
        f'<span>{c.esc(c.format_date(article.published_at))}</span></div>'
    )


def _thumbnail(article: Article, service: ArticleService) -> str:
    image = public_image_src(article.image)
    if image:
        caption = image_caption(article)
        cap = f'<span class="pw-thumb-caption">{c.esc(caption)}</span>' if caption else ""
        return (
            f'<span class="pw-thumb-wrap"><img class="pw-thumb" src="{c.esc(image)}" alt="" loading="lazy">{cap}</span>'
        )
    start, end = RUBRIK_COLORS.get(article.rubrik, ("#1f3a5f", "#34577f"))
    return (
        f'<div class="pw-thumb pw-thumb-placeholder" style="background:linear-gradient(135deg,{start},{end});">'
        '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M4 5h13a2 2 0 0 1 2 2v12H6a2 2 0 0 1-2-2V5z"/>'
        '<path d="M19 9h1v8a2 2 0 0 1-2 2"/><path d="M8 9h7M8 13h7M8 16h4"/></svg>'
        f'<span>{c.esc(service.rubrik_name(article.rubrik))}</span></div>'
    )


def render_article_aside(article: Article, service: ArticleService) -> None:
    parts = ['<aside class="pw-aside" aria-label="Weitere Artikel und Themen">']
    following = service.next_article(article)
    if following:
        parts.append(
            '<section class="pw-aside-section"><div class="pw-aside-title">Nächster Artikel</div>'
            f'<a class="pw-next" href="{c.esc(c.article_href(following.slug))}" target="_self">'
            f'{_thumbnail(following, service)}'
            f'<div class="pw-aside-headline">{c.esc(following.title)}</div></a>'
            f'{_meta(following)}</section>'
        )

    related = service.related(
        article, limit=4, exclude=(following.slug,) if following else ()
    )
    if related:
        items = "".join(
            f'<li><a class="pw-aside-headline" href="{c.esc(c.article_href(a.slug))}" target="_self">'
            f'{c.esc(a.title)}</a>{_meta(a)}</li>'
            for a in related
        )
        parts.append(
            '<section class="pw-aside-section"><div class="pw-aside-title">Verwandte Artikel</div>'
            f'<ul class="pw-related">{items}</ul></section>'
        )

    if article.tags:
        chips = "".join(
            f'<a class="pw-tag" href="{c.esc(tag_href(tag))}" target="_self">{c.esc(tag)}</a>'
            for tag in article.tags
        )
        parts.append(
            '<section class="pw-aside-section"><div class="pw-aside-title">Verwandte Themen</div>'
            f'<div class="pw-tags">{chips}</div></section>'
        )
    parts.append("</aside>")
    st.markdown("".join(parts), unsafe_allow_html=True)
