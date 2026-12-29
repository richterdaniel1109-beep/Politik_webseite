"""Hinweis auf werbefreie, kostenlose und datensparsame Nutzung."""

from __future__ import annotations

import streamlit as st


def _icon(paths: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


POINTS = [
    (
        "Werbefrei",
        "Keine Werbung",
        '<circle cx="12" cy="12" r="9"/><path d="m5.7 5.7 12.6 12.6"/>',
    ),
    (
        "Kostenlos",
        "Alle Artikel frei zugänglich",
        '<path d="M12 5c-2-1.7-5-2.3-9-2v15c4-.3 7 .3 9 2 2-1.7 5-2.3 9-2V3c-4-.3-7 .3-9 2z"/><path d="M12 5v15"/>',
    ),
    (
        "Ohne Tracking",
        "Keine Werbeprofile",
        '<path d="M12 3 4.5 6v5.5c0 4.7 3.1 8 7.5 9.5 4.4-1.5 7.5-4.8 7.5-9.5V6z"/><path d="m8.8 12 2.2 2.2 4.3-4.4"/>',
    ),
]


def _items(css_class: str) -> str:
    items = "".join(
        f'<li><span class="pw-promise-icon">{_icon(icon)}</span>'
        f'<span class="pw-promise-text"><strong>{title}</strong><span class="pw-promise-detail">{detail}</span></span></li>'
        for title, detail, icon in POINTS
    )
    return f'<ul class="{css_class}">{items}</ul>'


def render_promise_band() -> None:
    st.markdown(
        '<section class="pw-promise" aria-label="Unser Versprechen">'
        '<a class="pw-promise-label" href="?seite=ueber" target="_self">Unser Versprechen</a>'
        + _items("pw-promise-list")
        + "</section>",
        unsafe_allow_html=True,
    )


def render_promise() -> None:
    st.markdown("#### Unser Versprechen")
    st.markdown(
        "Politische Zusammenhänge sollen für alle zugänglich sein. "
        "Deshalb zeigen wir keine Werbung, und alle Artikel sind kostenlos und ohne Benutzerkonto lesbar. "
        "Wir speichern keine Daten über unsere Leserinnen und Leser."
    )
    st.markdown(
        '<div class="pw-promise-about">' + _items("pw-promise-list") + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<a class="pw-text-link" href="?seite=datenschutz" target="_self">Mehr zum Datenschutz</a>',
        unsafe_allow_html=True,
    )
