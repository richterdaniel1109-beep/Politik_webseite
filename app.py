"""Politik einfach erklärt – Streamlit-App.

Start lokal mit:  streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from politik.config import APP_NAME, APP_TAGLINE, SAMPLE_LABEL, Settings
from politik.services import ARTICLE_PARAM, ArticleService, RatingService, detect_base_url
from politik.ui import pages
from politik.ui.components import notify_latest, render_header, render_navigation, render_ticker
from politik.ui.browser import install_browser_bridge
from politik.ui.styles import inject_css

st.set_page_config(
    page_title=APP_NAME,
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={"about": f"{APP_NAME} – {APP_TAGLINE}"},
)


@st.cache_resource(show_spinner=False)
def load_services() -> tuple[Settings, ArticleService, RatingService]:
    settings = Settings.load()
    return settings, ArticleService.from_settings(settings), RatingService.from_settings(settings)


def main() -> None:
    inject_css()
    install_browser_bridge()
    settings, service, ratings = load_services()

    slug = st.query_params.get(ARTICLE_PARAM)
    page = st.query_params.get("seite", "start")
    if page not in pages.PAGES:
        page = "start"

    active_page: str | None = page
    active_rubrik: str | None = None
    if slug:
        active_page = None
        article = service.article_by_slug(slug)
        if article is not None:
            active_rubrik = article.rubrik
    elif "thema" in st.query_params:
        active_page = None
    elif "rubrik" in st.query_params:
        active_page = None
        active_rubrik = st.query_params.get("rubrik")
    elif page == "rubriken":
        rubriken = service.rubriken()
        active_rubrik = rubriken[0].slug if rubriken else None

    render_header(APP_NAME, APP_TAGLINE)
    rubriken = service.rubriken()
    render_navigation(pages.PAGES, rubriken, active_page, active_rubrik, layout="top")

    with st.sidebar:
        st.markdown(f"### {APP_NAME}")
        render_navigation(pages.PAGES, rubriken, active_page, active_rubrik, layout="side")
        st.divider()
        st.caption(
            f"Alle Inhalte sind derzeit **{SAMPLE_LABEL}**. "
            "Keine Registrierung, kein Newsletter."
        )

    news = service.news(limit=8)
    render_ticker(news)
    notify_latest(news)

    if slug:
        article = service.article_by_slug(slug)
        if article is None:
            pages.page_not_found(slug)
        else:
            pages.page_article(article, service, ratings, detect_base_url(settings.base_url))
    elif "thema" in st.query_params:
        pages.page_tag(service, ratings, st.query_params.get("thema", ""))
    elif "rubrik" in st.query_params:
        pages.page_rubriken(service, ratings)
    elif page == "meldungen":
        pages.page_meldungen(service, ratings)
    elif page == "erklaerungen":
        pages.page_erklaerungen(service, ratings)
    elif page == "rubriken":
        pages.page_rubriken(service, ratings)
    elif page == "gespeichert":
        pages.page_saved(service, ratings)
    else:
        pages.page_start(service, ratings)

    st.divider()
    st.caption(
        f"{APP_NAME} · Inhalte: {SAMPLE_LABEL} · Sachlich, neutral, verständlich · "
        "Ohne Registrierung und ohne Newsletter"
    )

main()
