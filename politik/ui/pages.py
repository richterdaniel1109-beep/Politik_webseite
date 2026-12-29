"""Seiten der Anwendung: Start, Meldungen, Erklärungen, Rubriken, Artikel, Über."""

from __future__ import annotations

import streamlit as st

from politik.bookmarks import Bookmarks
from politik import config
from politik.config import SAMPLE_LABEL
from politik.privacy import PRIVACY_POLICY
from politik.ui.promise import render_promise
from politik.models import RATING_CRITERIA, Article
from politik.services import ARTICLE_PARAM, ArticleService, RatingService
from politik.ui import components as c
from politik.images import image_alt, image_caption_html, public_image_src
from politik.ui.article_extras import render_article_actions, render_article_aside, tag_href

PAGES = {
    "start": "Startseite",
    "meldungen": "Aktuelle Meldungen",
    "erklaerungen": "Erklärungen",
    "rubriken": "Rubriken",
}
BOOKMARK_PAGE = {"gespeichert": "Gespeichert"}
INFO_PAGES = ("ueber", "impressum", "datenschutz")


def available_pages() -> dict[str, str]:
    result = dict(PAGES)
    if config.FEATURE_BOOKMARKS:
        result.update(BOOKMARK_PAGE)
    return result


def _grid(articles: list[Article], service: ArticleService, ratings: RatingService, per_row: int = 2) -> None:
    if not articles:
        st.info("Keine Artikel gefunden.")
        return
    summaries = ratings.summaries([a.slug for a in articles]) if config.FEATURE_RATINGS and ratings is not None else {}
    for start in range(0, len(articles), per_row):
        cols = st.columns(per_row)
        for col, article in zip(cols, articles[start:start + per_row]):
            with col:
                c.render_article_card(article, service.rubrik_name(article.rubrik), summaries.get(article.slug))


def _hero(article: Article, service: ArticleService) -> None:
    src = public_image_src(article.image)
    image = ""
    if src:
        image = (
            f'<figure class="pw-hero-figure">'
            f'<a href="{c.esc(c.article_href(article.slug))}" target="_self">'
            f'<img class="pw-hero-image" src="{c.esc(src)}" alt="{c.esc(image_alt(article))}"></a>'
            f'{image_caption_html(article)}</figure>'
        )
    st.markdown(
        f'<article class="pw-hero">{image}'
        f'<div class="pw-hero-kicker">{c.kicker_html(article, service.rubrik_name(article.rubrik))} '
        f'{c.sample_badge(article.is_sample)}</div>'
        f'<h2 class="pw-hero-title"><a href="{c.esc(c.article_href(article.slug))}" target="_self">'
        f'{c.esc(article.title)}</a></h2>'
        f'<p class="pw-hero-summary">{c.esc(article.summary)}</p>'
        f'<div class="pw-meta">{c.esc(article.author)} · {c.esc(c.format_date(article.published_at))} · '
        f'{c.esc(c.reading_label(article))}</div></article>',
        unsafe_allow_html=True,
    )


def _best_rated_block(service: ArticleService, ratings: RatingService) -> None:
    rated = service.best_rated(ratings, limit=4)
    st.markdown('<div class="pw-rail-title">Am besten bewertet</div>', unsafe_allow_html=True)
    if not rated:
        st.caption("Noch keine Bewertungen. Die neuesten Artikel:")
        items = [(a, None) for a in sorted(service.articles(), key=lambda a: a.published_at, reverse=True)[:4]]
    else:
        items = rated
    rows = []
    for index, (article, summary) in enumerate(items, start=1):
        score = ""
        if summary and summary.count:
            score = f'<div class="pw-meta">{c.stars_html(summary.overall)} · {summary.count} Bewertung(en)</div>'
        rows.append(
            f'<li><span class="pw-rank">{index}</span><div>'
            f'<a class="pw-aside-headline" href="{c.esc(c.article_href(article.slug))}" target="_self">'
            f'{c.esc(article.title)}</a>'
            f'<div class="pw-meta">{c.esc(service.rubrik_name(article.rubrik))} · '
            f'{c.esc(c.reading_label(article))}</div>{score}</div></li>'
        )
    st.markdown(f'<ol class="pw-rank-list">{"".join(rows)}</ol>', unsafe_allow_html=True)


def _explainers_block(service: ArticleService) -> None:
    articles = sorted(service.articles_by_kind("erklaerung"), key=lambda a: a.published_at, reverse=True)[:4]
    if not articles:
        return
    rows = []
    for index, article in enumerate(articles, start=1):
        rows.append(
            f'<li><span class="pw-rank">{index}</span><div>'
            f'<a class="pw-aside-headline" href="{c.esc(c.article_href(article.slug))}" target="_self">'
            f'{c.esc(article.title)}</a>'
            f'<div class="pw-meta">{c.esc(service.rubrik_name(article.rubrik))} · '
            f'{c.esc(c.reading_label(article))}</div></div></li>'
        )
    st.markdown(
        '<div class="pw-rail-title">Erklärungen mit Hintergrund</div>'
        f'<ol class="pw-rank-list">{"".join(rows)}</ol>'
        '<a class="pw-text-link" href="?seite=erklaerungen" target="_self">Alle Erklärungen</a>',
        unsafe_allow_html=True,
    )


def page_start(service: ArticleService, ratings: RatingService) -> None:
    articles = sorted(service.articles(), key=lambda a: a.published_at, reverse=True)
    if not articles:
        st.info("Keine Artikel vorhanden.")
        return
    lead, rest = articles[0], articles[1:]
    main_col, side_col = st.columns([2.15, 1], gap="large")
    with main_col:
        st.markdown('<div class="pw-section-label">Aufmacher</div>', unsafe_allow_html=True)
        _hero(lead, service)
        if rest:
            st.markdown('<div class="pw-section-label">Weitere Artikel</div>', unsafe_allow_html=True)
            _grid(rest, service, ratings)
    with side_col:
        with st.container(key="pw-home-rail"):
            if config.FEATURE_RATINGS and ratings is not None:
                _best_rated_block(service, ratings)
            else:
                _explainers_block(service)
            st.markdown('<div class="pw-rail-title">Aktuelle Meldungen</div>', unsafe_allow_html=True)
            st.caption(f"Alle Meldungen sind derzeit {SAMPLE_LABEL}.")
            c.render_news_list(service.news(limit=5), service.rubrik_name)


def page_search(service: ArticleService, ratings: RatingService, query: str) -> None:
    query = (query or "").strip()
    st.subheader("Suche")
    if not query:
        st.info("Bitte geben Sie einen Suchbegriff ein.")
        return
    results = service.search(query)
    st.caption(f'{len(results)} Treffer für „{query}“.')
    _grid(results, service, ratings)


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
    slugs = [r.slug for r in rubriken]
    index = slugs.index(gewaehlt) if gewaehlt in slugs else 0
    if not slugs:
        st.info("Keine Rubriken vorhanden.")
        return
    auswahl = slugs[index]
    rubrik = service.rubrik(auswahl)
    if rubrik:
        st.markdown(f"### {rubrik.name}")
        st.write(rubrik.description)
    _grid(service.articles_by_rubrik(auswahl), service, ratings)


def _rating_form(article: Article, ratings: RatingService) -> None:
    if not config.FEATURE_RATINGS or ratings is None:
        return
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

    with st.container(key="pw-article-layout"):
        main_col, side_col = st.columns([2.1, 1], gap="large")

    with main_col:
        rubrik_name = service.rubrik_name(article.rubrik)
        st.markdown(
            f'<nav class="pw-breadcrumb" aria-label="Brotkrumen">'
            f'<a href="?" target="_self">Startseite</a><span>/</span>'
            f'<a href="{c.esc(c.rubrik_href(article.rubrik))}" target="_self">{c.esc(rubrik_name)}</a>'
            f'<span>/</span><span>{c.esc(article.title)}</span></nav>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="pw-article">{c.kicker_html(article, rubrik_name)} '
            f'{c.sample_badge(article.is_sample)}</div>',
            unsafe_allow_html=True,
        )
        st.title(article.title)
        meta = (
            f"{article.author} · Veröffentlicht am {c.format_datetime(article.published_at)}"
            f" · {c.reading_label(article)}"
        )
        if article.updated_at:
            meta += f" · Aktualisiert am {c.format_datetime(article.updated_at)}"
        st.caption(meta)

        render_article_actions(article, base_url)

        src = public_image_src(article.image)
        if src:
            st.markdown(
                f'<figure class="pw-article-figure">'
                f'<img class="pw-article-image" src="{c.esc(src)}" alt="{c.esc(image_alt(article))}">'
                f'{image_caption_html(article)}</figure>',
                unsafe_allow_html=True,
            )

        if article.is_sample:
            st.info(f"Dieser Inhalt gehört zu den {SAMPLE_LABEL} und dient der Demonstration der Seite.")
        if article.summary:
            st.markdown(f"**{article.summary}**")
        st.markdown(article.body)

        if article.sources:
            with st.expander("Quellen und Grundlagen"):
                for source in article.sources:
                    st.markdown(f"- {source}")

        if config.FEATURE_RATINGS and ratings is not None:
            st.divider()
            st.markdown("#### Bewertung")
            c.render_rating_summary(ratings.summary(article.slug))
            st.caption("Gesamtsterne = Durchschnitt aus Verständlichkeit, Ausgewogenheit/Neutralität und Faktengehalt.")
            _rating_form(article, ratings)

    with side_col:
        render_article_aside(article, service)


def page_tag(service: ArticleService, ratings: RatingService, tag: str) -> None:
    st.subheader(f"Thema: {tag}")
    articles = service.articles_by_tag(tag)
    if not articles:
        st.info("Zu diesem Thema wurden keine Artikel gefunden.")
    else:
        st.caption(f"{len(articles)} Artikel zu diesem Thema.")
        _grid(articles, service, ratings)
    st.markdown('<a class="pw-text-link" href="?" target="_self">Zur Startseite</a>', unsafe_allow_html=True)


def page_saved(service: ArticleService, ratings: RatingService) -> None:
    if not config.FEATURE_BOOKMARKS:
        page_start(service, ratings)
        return
    st.subheader("Gespeicherte Artikel")
    st.caption(
        "Gespeicherte Artikel bleiben nur während der aktuellen Sitzung erhalten. "
        "Eine dauerhafte Speicherung ist für später geplant."
    )
    bookmarks = Bookmarks(st.session_state)
    articles = bookmarks.articles(service)
    if not articles:
        st.info("Sie haben noch keine Artikel gespeichert. Öffnen Sie einen Artikel und wählen Sie „Speichern“.")
        return
    for article in articles:
        with st.container(border=True):
            st.markdown(
                f'<div class="pw-card-title"><a href="{c.esc(c.article_href(article.slug))}" target="_self">'
                f'{c.esc(article.title)}</a></div>'
                f'<div class="pw-meta">{c.esc(service.rubrik_name(article.rubrik))} · '
                f'{c.esc(c.format_date(article.published_at))}</div>',
                unsafe_allow_html=True,
            )
            st.button(
                "Entfernen",
                key=f"remove-bookmark-{article.slug}",
                on_click=lambda slug=article.slug: Bookmarks(st.session_state).remove(slug),
            )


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
- Jeder Artikel hat einen eigenen Link und kann geteilt werden.
- Die Seite speichert keine Nutzerdaten. Es gibt **keine Registrierung**, **keinen Newsletter** und **keine Kommentare**.
        """
    )
    if config.FEATURE_RATINGS:
        st.markdown(
            "Leserinnen und Leser können jeden Artikel nach drei Kriterien bewerten: "
            "**Verständlichkeit**, **Ausgewogenheit/Neutralität** und **Faktengehalt/Informationsqualität**."
        )
    render_promise()


def page_impressum() -> None:
    st.subheader("Impressum")
    st.info(
        "Dies ist ein Platzhalter. Ein vollständiges Impressum mit den Angaben nach § 5 DDG "
        "wird ergänzt, bevor die Seite öffentlich betrieben wird."
    )
    st.markdown(
        """
**Politik einfach erklärt**

Verantwortlich für den Inhalt: noch nicht angegeben.

Kontakt: noch nicht angegeben.
        """
    )


def page_datenschutz() -> None:
    with st.container(key="pw-privacy"):
        st.subheader("Datenschutzerklärung")
        st.markdown(PRIVACY_POLICY)
