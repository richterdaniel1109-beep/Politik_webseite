"""Politik einfach erklärt – Streamlit-App.

Start lokal mit:  streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from politik.config import APP_NAME, APP_TAGLINE, SAMPLE_LABEL, Settings
from politik.services import ARTICLE_PARAM, ArticleService, RatingService, detect_base_url
from politik.ui import pages
from politik.ui.components import notify_latest, render_header, render_ticker
from politik.ui.styles import inject_css

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={"about": f"{APP_NAME} – {APP_TAGLINE}"},
)


@st.cache_resource(show_spinner=False)
def load_services() -> tuple[Settings, ArticleService, RatingService]:
    settings = Settings.load()
    return settings, ArticleService.from_settings(settings), RatingService.from_settings(settings)


def sidebar_navigation(service: ArticleService) -> str:
    with st.sidebar:
        st.markdown(f"### 🏛️ {APP_NAME}")
        keys = list(pages.PAGES)
        current = st.session_state.get("pw_page", "start")
        page = st.radio(
            "Navigation",
            keys,
            index=keys.index(current) if current in keys else 0,
            format_func=lambda k: pages.PAGES[k],
            label_visibility="collapsed",
            key="pw_nav",
        )
        # Wenn über die Navigation gewechselt wird, einen geöffneten Artikel schließen.
        if page != current:
            st.session_state["pw_page"] = page
            if ARTICLE_PARAM in st.query_params:
                del st.query_params[ARTICLE_PARAM]
                st.rerun()

        st.divider()
        st.markdown("**Rubriken**")
        for rubrik in service.rubriken():
            st.markdown(f"- [{rubrik.icon} {rubrik.name}](?rubrik={rubrik.slug})")

        st.divider()
        st.caption(
            f"ℹ️ Alle Inhalte sind derzeit **{SAMPLE_LABEL}**. "
            "Keine Registrierung, kein Newsletter."
        )
    return page


def main() -> None:
    inject_css()
    settings, service, ratings = load_services()

    render_header(APP_NAME, APP_TAGLINE)
    news = service.news(limit=8)
    render_ticker(news)
    notify_latest(news)

    page = sidebar_navigation(service)

    slug = st.query_params.get(ARTICLE_PARAM)
    if slug:
        article = service.article_by_slug(slug)
        if article is None:
            pages.page_not_found(slug)
        else:
            pages.page_article(article, service, ratings, detect_base_url(settings.base_url))
    elif "rubrik" in st.query_params:
        pages.page_rubriken(service, ratings)
    elif page == "meldungen":
        pages.page_meldungen(service, ratings)
    elif page == "erklaerungen":
        pages.page_erklaerungen(service, ratings)
    elif page == "rubriken":
        pages.page_rubriken(service, ratings)
    else:
        pages.page_start(service, ratings)

    st.divider()
    st.caption(
        f"{APP_NAME} · Inhalte: {SAMPLE_LABEL} · Sachlich, neutral, verständlich · "
        "Ohne Registrierung und ohne Newsletter"
    )


main()
