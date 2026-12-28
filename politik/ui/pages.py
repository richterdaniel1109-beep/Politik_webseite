"""Seiten der Anwendung: Start, Meldungen, Erklärungen, Rubriken, Artikel, Über."""

from __future__ import annotations

import streamlit as st

from politik.config import SAMPLE_LABEL
from politik.models import RATING_CRITERIA, Article
from politik.services import ARTICLE_PARAM, ArticleService, RatingService, article_url, share_links
from politik.ui import components as c

PAGES = {
    "start": "Startseite",
    "meldungen": "Aktuelle Meldungen",
    "erklaerungen": "Erklärungen",
    "rubriken": "Rubriken",
}


def _grid(articles: list[Article], service: ArticleService, ratings: RatingService, per_row: int = 2) -> None:
    if not articles:
        st.info("Keine Artikel gefunden.")
        return
    summaries = ratings.summaries([a.slug for a in articles])
    for start in range(0, len(articles), per_row):
        cols = st.columns(per_row)
        for col, article in zip(cols, articles[start:start + per_row]):
            with col:
                c.render_article_card(article, service.rubrik_name(article.rubrik), summaries.get(article.slug))


def page_start(service: ArticleService, ratings: RatingService) -> None:
    st.subheader("Aktuelle Meldungen")
    st.caption(f"Alle Meldungen sind derzeit {SAMPLE_LABEL}. Automatische Quellen folgen später.")
    c.render_news_list(service.news(limit=5), service.rubrik_name)

    st.subheader("Erklärungen mit Hintergrund")
    st.caption("Politische Geschehnisse sachlich und in einfacher Sprache erklärt – ohne eigene Meinung.")
    _grid(service.articles_by_kind("erklaerung"), service, ratings)

    meldungen = service.articles_by_kind("meldung")
    if meldungen:
        st.subheader("Neueste Artikel")
        _grid(meldungen, service, ratings)


def page_meldungen(service: ArticleService, ratings: RatingService) -> None:
    st.subheader("Aktuelle Meldungen")
    st.caption(f"Chronologische Übersicht. Inhalte sind derzeit {SAMPLE_LABEL}.")
    c.render_news_list(service.news(), service.rubrik_name)
    st.subheader("Meldungen als Artikel")
    _grid(service.articles_by_kind("meldung"), service, ratings)


def page_erklaerungen(service: ArticleService, ratings: RatingService) -> None:
    st.subheader("Erklärungen")
    st.caption("Hintergrund und Einordnung politischer Geschehnisse – faktenbasiert und neutral.")
    rubriken = {r.slug: r for r in service.rubriken()}
    erklaerungen = service.articles_by_kind("erklaerung")
    optionen = ["alle"] + sorted({a.rubrik for a in erklaerungen})
    auswahl = st.selectbox(
        "Rubrik",
        optionen,
        format_func=lambda s: "Alle Rubriken" if s == "alle" else rubriken[s].name if s in rubriken else s,
    )
    suche = st.text_input("Suche", placeholder="Begriff eingeben, z. B. Krim oder Bundesrat")
    pool = erklaerungen if auswahl == "alle" else [a for a in erklaerungen if a.rubrik == auswahl]
    _grid(service.search(suche, pool), service, ratings)


def page_rubriken(service: ArticleService, ratings: RatingService) -> None:
    st.subheader("Rubriken")
    rubriken = service.rubriken()
    gewaehlt = st.query_params.get("rubrik")
    names = {r.slug: f"{r.icon} {r.name}" for r in rubriken}
    slugs = [r.slug for r in rubriken]
    index = slugs.index(gewaehlt) if gewaehlt in slugs else 0
    if not slugs:
        st.info("Keine Rubriken vorhanden.")
        return
    auswahl = st.radio("Rubrik wählen", slugs, index=index, format_func=lambda s: names[s], horizontal=True)
    rubrik = service.rubrik(auswahl)
    if rubrik:
        st.markdown(f"### {rubrik.icon} {rubrik.name}")
        st.write(rubrik.description)
    _grid(service.articles_by_rubrik(auswahl), service, ratings)


def _rating_form(article: Article, ratings: RatingService) -> None:
    rated_key = f"rated-{article.slug}"
    if st.session_state.get(rated_key):
        st.success("Danke für Ihre Bewertung!")
    with st.form(key=f"rating-form-{article.slug}"):
        st.markdown("**Diesen Artikel bewerten** (1 = sehr schlecht, 5 = sehr gut)")
        values: dict[str, int] = {}
        cols = st.columns(len(RATING_CRITERIA))
        for col, (key, label) in zip(cols, RATING_CRITERIA.items()):
            with col:
                choice = st.feedback("stars", key=f"fb-{article.slug}-{key}")
                st.caption(label)
                values[key] = (choice + 1) if choice is not None else 0
        submitted = st.form_submit_button("Bewertung absenden", type="primary")
    if submitted:
        if any(v == 0 for v in values.values()):
            st.warning("Bitte bewerten Sie alle drei Kriterien.")
            return
        ratings.rate(article.slug, values["verstaendlichkeit"], values["neutralitaet"], values["faktengehalt"])
        st.session_state[rated_key] = True
        st.rerun()


def page_article(article: Article, service: ArticleService, ratings: RatingService, base_url: str) -> None:
    if st.button("← Zurück zur Übersicht"):
        if ARTICLE_PARAM in st.query_params:
            del st.query_params[ARTICLE_PARAM]
        st.rerun()

    kind_label = "Erklärung" if article.kind == "erklaerung" else "Meldung"
    st.markdown(
        f'<div class="pw-article"><span class="pw-rubrik">{c.esc(service.rubrik_name(article.rubrik))}</span> '
        f'<span class="pw-meta">· {kind_label}</span> {c.sample_badge(article.is_sample)}</div>',
        unsafe_allow_html=True,
    )
    st.title(article.title)
    meta = f"Veröffentlicht am {c.format_datetime(article.published_at)}"
    if article.updated_at:
        meta += f" · Aktualisiert am {c.format_datetime(article.updated_at)}"
    st.caption(meta)
    if article.is_sample:
        st.info(f"Dieser Inhalt gehört zu den {SAMPLE_LABEL} und dient der Demonstration der Seite.", icon="ℹ️")
    if article.summary:
        st.markdown(f"**{article.summary}**")
    st.markdown(article.body)

    if article.sources:
        with st.expander("Quellen und Grundlagen"):
            for source in article.sources:
                st.markdown(f"- {source}")

    st.divider()
    left, right = st.columns(2)
    with left:
        st.markdown("#### Bewertung")
        c.render_rating_summary(ratings.summary(article.slug))
        st.caption("Gesamtsterne = Durchschnitt aus Verständlichkeit, Ausgewogenheit/Neutralität und Faktengehalt.")
    with right:
        st.markdown("#### Artikel teilen")
        c.render_share(share_links(article_url(base_url, article.slug), article.title))

    _rating_form(article, ratings)

    related = service.related(article)
    if related:
        st.divider()
        st.markdown("#### Mehr aus dieser Rubrik")
        _grid(related, service, ratings, per_row=min(3, len(related)))


def page_not_found(slug: str) -> None:
    st.warning(f"Der Artikel „{slug}“ wurde nicht gefunden.")
    if st.button("Zur Startseite"):
        st.query_params.clear()
        st.rerun()


def page_about() -> None:
    st.subheader("Über diese Seite")
    st.markdown(
        """
**Politik einfach erklärt** zeigt aktuelle Meldungen und erklärt politische Geschehnisse
in einfacher, nüchterner Sprache. Die Erklärungen sind faktenbasiert und neutral formuliert
und enthalten keine eigene Meinung.

- Derzeit werden **Beispieldaten** angezeigt. Automatisches Holen von Artikeln und eine KI-gestützte Aufbereitung sind geplant.
- Leserinnen und Leser können jeden Artikel nach drei Kriterien bewerten: **Verständlichkeit**, **Ausgewogenheit/Neutralität** und **Faktengehalt/Informationsqualität**.
- Jeder Artikel hat einen eigenen Link und kann geteilt werden.
- Es gibt **keine Registrierung** und **keinen Newsletter**.
        """
    )
