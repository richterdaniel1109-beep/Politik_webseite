"""Eigenes CSS für ein modernes, responsives Erscheinungsbild."""

from __future__ import annotations

import streamlit as st

CSS = """
<style>
:root {
  --pw-primary: #1f3a5f;
  --pw-accent: #c8a24a;
  --pw-muted: #5b6470;
  --pw-border: #e3e6ea;
  --pw-card: #ffffff;
  --pw-soft: #f4f6f9;
}

.block-container { padding-top: 4.25rem; padding-bottom: 3rem; max-width: 1100px; }

/* Kopfbereich */
.pw-header { display: flex; align-items: center; gap: .75rem; margin-bottom: .25rem; }
.pw-logo {
  width: 44px; height: 44px; border-radius: 12px; flex: 0 0 44px;
  background: var(--pw-primary); color: #fff; display: flex; align-items: center;
  justify-content: center; font-size: 1.4rem;
}
.pw-header .pw-title { font-size: 1.7rem !important; font-weight: 700; color: var(--pw-primary) !important; line-height: 1.2; margin: 0; padding: 0; }
.pw-header .pw-tagline { color: var(--pw-muted); font-size: .95rem !important; margin: .1rem 0 0 0; padding: 0; }

/* Laufband (Ticker): Einträge laufen von rechts nach links durch */
.pw-ticker {
  display: flex; align-items: stretch; overflow: hidden; border-radius: 10px;
  border: 1px solid var(--pw-border); background: var(--pw-soft); margin: .8rem 0 1rem 0;
}
.pw-ticker-label {
  background: var(--pw-primary); color: #fff; font-weight: 600; font-size: .85rem;
  padding: .5rem .8rem; white-space: nowrap; display: flex; align-items: center; gap: .35rem;
  position: relative; z-index: 1;
}
.pw-ticker-track { overflow: hidden; flex: 1; min-width: 0; display: flex; align-items: center; padding-left: .6rem; }
.pw-ticker-label { z-index: 2; }
.pw-ticker-content {
  display: inline-flex; white-space: nowrap; flex: 0 0 auto;
  animation: pw-scroll 40s linear infinite;
}
.pw-ticker:hover .pw-ticker-content { animation-play-state: paused; }
.pw-ticker-group { display: inline-flex; }
.pw-ticker-item { margin-right: 2.5rem; font-size: .92rem; }
.pw-ticker-item a { color: inherit; text-decoration: none; }
.pw-ticker-item a:hover { text-decoration: underline; }
.pw-ticker-time { color: var(--pw-muted); margin-right: .35rem; font-variant-numeric: tabular-nums; }
@keyframes pw-scroll { from { transform: translateX(0); } to { transform: translateX(-50%); } }
@media (prefers-reduced-motion: reduce) {
  .pw-ticker-track { overflow-x: auto; }
  .pw-ticker-content { animation: none; }
}

/* Kennzeichnungen */
.pw-badge {
  display: inline-block; font-size: .72rem; font-weight: 600; letter-spacing: .02em;
  padding: .12rem .5rem; border-radius: 999px; background: #fff4d6; color: #7a5a00;
  border: 1px solid #f0d58a; vertical-align: middle;
}
.pw-rubrik {
  display: inline-block; font-size: .75rem; font-weight: 600; padding: .12rem .55rem;
  border-radius: 999px; background: #e8eef6; color: var(--pw-primary); vertical-align: middle;
}
.pw-meta { color: var(--pw-muted); font-size: .82rem; }

/* Karten */
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 14px; }
.pw-card-title { font-size: 1.08rem; font-weight: 650; margin: .35rem 0 .25rem 0; line-height: 1.35; }
.pw-card-title a { color: inherit; text-decoration: none; }
.pw-card-title a:hover { color: var(--pw-primary); text-decoration: underline; }
.pw-stars { color: #d9a514; letter-spacing: .05em; }
.pw-stars-empty { color: #c9ced6; }

/* Artikel */
.pw-article h1 { font-size: 2rem; line-height: 1.25; }
.pw-share { display: flex; flex-wrap: wrap; gap: .5rem; margin: .3rem 0 .2rem 0; }
.pw-share a {
  display: inline-flex; align-items: center; gap: .35rem; padding: .4rem .8rem; border-radius: 999px;
  border: 1px solid var(--pw-border); text-decoration: none; color: var(--pw-primary);
  background: #fff; font-size: .9rem; font-weight: 500;
}
.pw-share a:hover { background: var(--pw-soft); border-color: var(--pw-primary); }

/* Meldungsliste */
.pw-news-row { display: flex; gap: .8rem; padding: .55rem 0; border-bottom: 1px solid var(--pw-border); }
.pw-news-time { color: var(--pw-muted); font-size: .85rem; min-width: 6.5rem; font-variant-numeric: tabular-nums; }
.pw-news-row a { color: inherit; text-decoration: none; font-weight: 500; }
.pw-news-row a:hover { text-decoration: underline; color: var(--pw-primary); }

footer, #MainMenu { visibility: hidden; }

/* Smartphone */
@media (max-width: 640px) {
  .block-container { padding-left: .8rem; padding-right: .8rem; padding-top: 3.6rem; }
  .pw-header .pw-title { font-size: 1.3rem !important; }
  .pw-tagline { font-size: .85rem; }
  .pw-logo { width: 38px; height: 38px; flex-basis: 38px; font-size: 1.2rem; }
  .pw-ticker { flex-direction: column; }
  .pw-ticker-label { padding: .35rem .8rem; }
  .pw-ticker-track { padding: .35rem 0; }
  .pw-article h1 { font-size: 1.5rem; }
  .pw-news-row { flex-direction: column; gap: .15rem; }
  .pw-share a { flex: 1 1 45%; justify-content: center; }
  div[data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
  div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { min-width: 100% !important; flex: 1 1 100% !important; }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
