"""Interne Links ohne Neuladen öffnen, damit gespeicherte Artikel erhalten bleiben."""

from __future__ import annotations

from urllib.parse import parse_qsl

import streamlit as st

_JS = r"""
export default function(component) {
    const { setTriggerValue } = component;

    const onClick = (event) => {
        if (event.defaultPrevented || event.button !== 0 ||
            event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const link = event.target.closest ? event.target.closest('a[href]') : null;
        if (!link) return;
        const href = link.getAttribute('href');
        if (!href || !href.startsWith('?')) return;
        event.preventDefault();
        setTriggerValue('navigate', href.slice(1));
        const main = document.querySelector('[data-testid="stMain"]');
        if (main) main.scrollTo({top: 0});
        window.scrollTo({top: 0});
    };

    const bookmark = (filled) =>
        '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" ' +
        'fill="' + (filled ? 'currentColor' : 'none') + '" stroke="currentColor" stroke-width="1.8" ' +
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
        '<path d="M6 3h12v18l-6-4-6 4V3z"/></svg>';
    const share =
        '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" ' +
        'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" ' +
        'stroke-linejoin="round" aria-hidden="true">' +
        '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>' +
        '<path d="M8.6 10.5l6.8-4M8.6 13.5l6.8 4"/></svg>';

    const decorate = () => {
        const buttons = [
            ['.st-key-pw-bookmark button', 'bookmark'],
            ['.st-key-pw-share button', 'share']
        ];
        for (const [selector, kind] of buttons) {
            document.querySelectorAll(selector).forEach((button) => {
                const filled = kind === 'bookmark' &&
                    button.textContent.trim().toLowerCase().startsWith('gespeichert');
                const state = kind + (filled ? '-filled' : '');
                const existing = button.querySelector('.pw-action-icon');
                if (existing && existing.dataset.state === state) return;
                if (existing) existing.remove();
                const span = document.createElement('span');
                span.className = 'pw-action-icon';
                span.dataset.state = state;
                span.innerHTML = kind === 'bookmark' ? bookmark(filled) : share;
                button.appendChild(span);
            });
        }
    };

    document.addEventListener('click', onClick);
    decorate();
    const observer = new MutationObserver(decorate);
    observer.observe(document.body, {childList: true, subtree: true, characterData: true});
    return () => {
        document.removeEventListener('click', onClick);
        observer.disconnect();
    };
}
"""

_bridge = st.components.v2.component("pw_browser_bridge", js=_JS)


def apply_navigation(query: str) -> None:
    """Übernimmt die Parameter eines internen Links in die aktuelle Sitzung."""
    allowed = {"artikel", "rubrik", "seite", "thema", "suche"}
    params = {k: v for k, v in parse_qsl(query, keep_blank_values=False) if k in allowed}
    st.query_params.from_dict(params)


def install_browser_bridge() -> None:
    def on_navigate() -> None:
        state = st.session_state.get("pw-browser-bridge")
        query = None
        if state is not None:
            try:
                query = state["navigate"]
            except (KeyError, TypeError):
                query = getattr(state, "navigate", None)
        if isinstance(query, str):
            apply_navigation(query)

    with st.container(key="pw-browser-bridge-container"):
        _bridge(key="pw-browser-bridge", on_navigate_change=on_navigate, height=0)
