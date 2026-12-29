"""Wiederverwendbare UI-Bausteine (nur Darstellung)."""

from __future__ import annotations

import html
from datetime import datetime
from urllib.parse import urlencode

import streamlit as st

from politik import config
from politik.config import SAMPLE_LABEL
from politik.images import image_alt, image_caption_html, public_image_src
from politik.models import RATING_CRITERIA, Article, NewsItem, RatingSummary, reading_minutes
from politik.services import ARTICLE_PARAM, ShareLinks

WOCHENTAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def format_date(value: datetime) -> str:
    return value.strftime("%d.%m.%Y")


def format_datetime(value: datetime) -> str:
    return value.strftime("%d.%m.%Y, %H:%M Uhr")


def format_short(value: datetime) -> str:
    return f"{WOCHENTAGE[value.weekday()]}, {value.strftime('%d.%m. %H:%M')}"


def format_number(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def article_href(slug: str) -> str:
    """Relativer Link, der den Artikel über den Query-Parameter öffnet."""
    return "?" + urlencode({ARTICLE_PARAM: slug})


def stars_html(value: float | None) -> str:
    """Sterne-Anzeige (0–5) mit halber Genauigkeit durch Rundung auf ganze Sterne."""
    if value is None:
        return '<span class="pw-stars-empty">☆☆☆☆☆</span> <span class="pw-meta">noch keine Bewertung</span>'
    full = int(round(value))
    stars = '<span class="pw-stars">' + "★" * full + '</span><span class="pw-stars-empty">' + "☆" * (5 - full) + "</span>"
    return f'{stars} <span class="pw-meta">{format_number(value)} / 5</span>'


def sample_badge(is_sample: bool) -> str:
    return f'<span class="pw-badge">{SAMPLE_LABEL}</span>' if is_sample else ""


def render_header(title: str, tagline: str) -> None:
    st.markdown(
        f"""
        <div class="pw-header">
          <div>
            <p class="pw-title">{esc(title)}</p>
            <p class="pw-tagline">{esc(tagline)}</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_ticker(news: list[NewsItem]) -> None:
    if not news:
        return
    items = []
    for item in news:
        label = f'<span class="pw-ticker-time">{esc(format_short(item.published_at))}</span>{esc(item.headline)}'
        if item.article_slug:
            label = f'<a href="{esc(article_href(item.article_slug))}" target="_self">{label}</a>'
        items.append(f'<span class="pw-ticker-item">• {label}</span>')
    st.markdown(
        f"""
        <div class="pw-ticker" role="marquee" aria-label="Aktuelle Meldungen">
          <div class="pw-ticker-label">Aktuell · {SAMPLE_LABEL}</div>
          <div class="pw-ticker-track"><div class="pw-ticker-content"><div class="pw-ticker-group">{''.join(items)}</div><div class="pw-ticker-group" aria-hidden="true">{''.join(items)}</div></div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def notify_latest(news: list[NewsItem]) -> None:
    """Push-ähnlicher Hinweis auf die neueste Meldung, einmal pro Sitzung."""
    if not news or st.session_state.get("pw_toast_shown"):
        return
    latest = news[0]
    prefix = f"{SAMPLE_LABEL}: " if latest.is_sample else ""
    st.toast(f"{prefix}{latest.headline}")
    st.session_state["pw_toast_shown"] = True


def render_news_list(news: list[NewsItem], rubrik_name) -> None:
    rows = []
    for item in news:
        headline = esc(item.headline)
        if item.article_slug:
            headline = f'<a href="{esc(article_href(item.article_slug))}" target="_self">{headline}</a>'
        rubrik = f' <span class="pw-rubrik">{esc(rubrik_name(item.rubrik))}</span>' if item.rubrik else ""
        rows.append(
            f'<div class="pw-news-row"><div class="pw-news-time">{esc(format_short(item.published_at))}</div>'
            f'<div>{headline}{rubrik} {sample_badge(item.is_sample)}</div></div>'
        )
    st.markdown("".join(rows), unsafe_allow_html=True)


def kicker_html(article: Article, rubrik_name: str) -> str:
    kind_label = "Erklärung" if article.kind == "erklaerung" else "Meldung"
    return (
        f'<span class="pw-kicker">{esc(rubrik_name)}</span>'
        f'<span class="pw-kicker-kind">{esc(kind_label)}</span>'
    )


def reading_label(article: Article) -> str:
    minutes = reading_minutes(article)
    return f"{minutes} Min. Lesezeit"


def card_image_html(article: Article) -> str:
    src = public_image_src(article.image)
    if not src:
        return ""
    return (
        f'<figure class="pw-card-figure">'
        f'<a href="{esc(article_href(article.slug))}" target="_self">'
        f'<img class="pw-card-image" src="{esc(src)}" alt="{esc(image_alt(article))}" loading="lazy"></a>'
        f'{image_caption_html(article)}</figure>'
    )


def render_article_card(article: Article, rubrik_name: str, summary: RatingSummary | None) -> None:
    rating_html = ""
    if config.FEATURE_RATINGS:
        count = f" · {summary.count} Bewertung(en)" if summary and summary.count else ""
        rating_html = (
            '<div style="margin-top:.45rem">' + stars_html(summary.overall if summary else None)
            + f'<span class="pw-meta">{count}</span></div>'
        )
    with st.container(border=True):
        st.markdown(
            f"""
            {card_image_html(article)}
            <div>
              {kicker_html(article, rubrik_name)}
              <span class="pw-meta"> · {esc(format_date(article.published_at))} · {esc(reading_label(article))}</span>
              {sample_badge(article.is_sample)}
            </div>
            <div class="pw-card-title"><a href="{esc(article_href(article.slug))}" target="_self">{esc(article.title)}</a></div>
            <div>{esc(article.summary)}</div>
            {rating_html}
            """,
            unsafe_allow_html=True,
        )
        if st.button("Artikel lesen →", key=f"open-{article.slug}", width="stretch"):
            st.query_params[ARTICLE_PARAM] = article.slug
            st.rerun()


def render_share(links: ShareLinks) -> None:
    st.markdown(
        f"""
        <div class="pw-share">
          <a href="{esc(links.whatsapp)}" target="_blank" rel="noopener noreferrer">WhatsApp</a>
          <a href="{esc(links.x)}" target="_blank" rel="noopener noreferrer">X</a>
          <a href="{esc(links.email)}" rel="noreferrer">E-Mail</a>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Link zum Kopieren:")
    st.code(links.url, language=None, wrap_lines=True)


def render_rating_summary(summary: RatingSummary) -> None:
    if summary.count == 0:
        st.markdown(stars_html(None), unsafe_allow_html=True)
        return
    st.markdown(
        f'<div style="font-size:1.15rem">{stars_html(summary.overall)}</div>'
        f'<div class="pw-meta">Gesamtbewertung aus {summary.count} Bewertung(en)</div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(len(RATING_CRITERIA))
    for col, (key, label) in zip(cols, RATING_CRITERIA.items()):
        with col:
            st.markdown(
                f'<div class="pw-meta">{esc(label)}</div><div>{stars_html(summary.averages[key])}</div>',
                unsafe_allow_html=True,
            )


def page_href(page: str) -> str:
    return "?" if page == "start" else "?" + urlencode({"seite": page})


def rubrik_href(slug: str) -> str:
    return "?" + urlencode({"rubrik": slug})


def _nav_list(label: str, entries: list[tuple[str, str, bool]], layout: str) -> str:
    items = []
    for text, href, active in entries:
        cls = "pw-nav-link is-active" if active else "pw-nav-link"
        current = ' aria-current="page"' if active else ""
        items.append(
            f'<li><a class="{cls}" href="{esc(href)}" target="_self"{current}>{esc(text)}</a></li>'
        )
    return (
        f'<nav class="pw-nav pw-nav-{layout}" aria-label="{esc(label)}">'
        f'<div class="pw-nav-label">{esc(label)}</div>'
        f'<ul>{"".join(items)}</ul></nav>'
    )


def render_navigation(
    pages: dict[str, str],
    rubriken,
    active_page: str | None,
    active_rubrik: str | None,
    layout: str = "top",
) -> None:
    """Einheitliche Textnavigation für Hauptbereich und Seitenleiste."""
    page_entries = [(name, page_href(key), key == active_page) for key, name in pages.items()]
    rubrik_entries = [(r.name, rubrik_href(r.slug), r.slug == active_rubrik) for r in rubriken]
    st.markdown(
        f'<div class="pw-navigation pw-navigation-{layout}">'
        + _nav_list("Übersicht", page_entries, layout)
        + _nav_list("Rubriken", rubrik_entries, layout)
        + "</div>",
        unsafe_allow_html=True,
    )
