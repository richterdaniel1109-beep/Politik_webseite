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


/* Navigation: einheitliche Textnavigation wie auf Nachrichtenseiten */
.pw-navigation { font-family: inherit; }
.pw-nav ul {
  list-style: none !important; margin: 0 !important; padding: 0 !important;
}
.pw-nav li { list-style: none !important; margin: 0 !important; padding: 0 !important; }
.pw-nav li::marker { content: none; }
.pw-nav a.pw-nav-link,
.pw-nav a.pw-nav-link:visited {
  display: block; font-family: inherit; font-size: .92rem; font-weight: 500;
  line-height: 1.3; color: #2b3442 !important; text-decoration: none !important;
  transition: background-color .15s ease, color .15s ease;
}
.pw-nav a.pw-nav-link:hover { color: var(--pw-primary) !important; background: #e8eef6; }
.pw-nav a.pw-nav-link:focus-visible {
  outline: 2px solid var(--pw-primary); outline-offset: -2px;
}
.pw-nav-label {
  color: var(--pw-muted); font-size: .72rem; font-weight: 650;
  letter-spacing: .06em; text-transform: uppercase; white-space: nowrap;
}

.pw-navigation-top {
  margin: .6rem 0 .8rem 0;
  border-top: 1px solid var(--pw-border);
  border-bottom: 1px solid var(--pw-border);
}
.pw-nav-top { display: flex; align-items: center; gap: .6rem; }
.pw-nav-top + .pw-nav-top { border-top: 1px solid var(--pw-border); }
.pw-nav-top .pw-nav-label { flex: 0 0 5.6rem; }
.pw-nav-top ul { display: flex; flex-wrap: wrap; align-items: stretch; }
.pw-nav-top li + li { border-left: 1px solid var(--pw-border); }
.pw-nav-top a.pw-nav-link {
  padding: .6rem .75rem; white-space: nowrap;
  box-shadow: inset 0 -2px 0 transparent;
}
.pw-nav-top a.pw-nav-link.is-active {
  color: var(--pw-primary) !important; font-weight: 700;
  background: #eef2f7; box-shadow: inset 0 -2px 0 var(--pw-primary);
}

.pw-nav-side { margin: 0 0 1.4rem 0; }
.pw-nav-side .pw-nav-label { margin: 0 0 .4rem 0; padding: 0 .65rem; }
.pw-nav-side ul { border-top: 1px solid var(--pw-border); }
.pw-nav-side li { border-bottom: 1px solid var(--pw-border); }
.pw-nav-side a.pw-nav-link {
  padding: .6rem .65rem; border-left: 3px solid transparent;
}
.pw-nav-side a.pw-nav-link.is-active {
  color: var(--pw-primary) !important; font-weight: 700;
  background: #e3eaf3; border-left-color: var(--pw-primary);
}

@media (max-width: 640px) {
  .pw-nav-top { display: block; }
  .pw-nav-top .pw-nav-label { display: none; }
  .pw-nav-top ul {
    display: flex; flex-wrap: nowrap; overflow-x: auto;
    scrollbar-width: none; -webkit-overflow-scrolling: touch;
  }
  .pw-nav-top ul::-webkit-scrollbar { display: none; }
  .pw-nav-top li { flex: 0 0 auto; }
  .pw-nav-top a.pw-nav-link { padding: .65rem .6rem; font-size: .86rem; }
  .pw-nav-top li:first-child a.pw-nav-link { padding-left: .35rem; }
}

/* Artikelaktionen */
.st-key-pw-browser-bridge-container { display: none; }
.st-key-pw-article-actions { gap: .6rem; margin: .2rem 0 .3rem 0; }
.st-key-pw-bookmark button,
.st-key-pw-share button {
  display: inline-flex; align-items: center; justify-content: center; gap: .65rem;
  background: var(--pw-primary) !important; color: #fff !important;
  border: 1px solid var(--pw-primary) !important; border-radius: 2px !important;
  padding: .6rem 1rem !important; min-height: 2.75rem;
  box-shadow: none !important; width: auto;
}
.st-key-pw-bookmark button:hover,
.st-key-pw-share button:hover {
  background: #152a46 !important; border-color: #152a46 !important;
}
.st-key-pw-bookmark button:focus-visible,
.st-key-pw-share button:focus-visible {
  outline: 2px solid #6b8db5; outline-offset: 2px;
}
.st-key-pw-bookmark button p,
.st-key-pw-share button p {
  color: #fff !important; font-size: .86rem !important; font-weight: 700 !important;
  text-transform: uppercase; letter-spacing: .02em; margin: 0; white-space: nowrap;
}
.st-key-pw-share button svg:not(.pw-action-icon svg) { display: none; }
.st-key-pw-share button [data-testid="stIconMaterial"] { display: none; }
.pw-action-icon { display: inline-flex; align-items: center; order: 3; line-height: 0; }
.pw-saved-hint { color: var(--pw-muted); font-size: .82rem; }
.pw-saved-hint a, .pw-text-link { color: var(--pw-primary); text-decoration: none; font-weight: 500; }
.pw-saved-hint a:hover, .pw-text-link:hover { text-decoration: underline; }

/* Rechte Spalte der Artikelseite */
.st-key-pw-article-layout [data-testid="stColumn"]:nth-child(2) {
  border-left: 1px solid var(--pw-border);
  padding-left: 1.5rem;
}
.pw-aside-section { margin: 0 0 1.8rem 0; }
.pw-aside-section:last-child { margin-bottom: 0; }
.pw-aside-title {
  font-size: 1.05rem; font-weight: 700; color: var(--pw-primary);
  padding-bottom: .45rem; margin-bottom: .85rem;
  border-bottom: 1px solid var(--pw-border);
}
.pw-aside a { text-decoration: none !important; color: #1d2430 !important; }
.pw-aside a:hover .pw-aside-headline,
.pw-aside a.pw-aside-headline:hover { color: var(--pw-primary) !important; text-decoration: underline !important; }
.pw-aside a.pw-next { display: block; }
.pw-thumb {
  display: flex; width: 100%; aspect-ratio: 16 / 9; object-fit: cover;
  margin-bottom: .65rem; border-radius: 2px;
}
.pw-thumb-placeholder {
  flex-direction: column; align-items: center; justify-content: center; gap: .45rem;
  color: #fff; text-align: center; padding: .75rem; box-sizing: border-box;
  font-size: .78rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase;
}
.pw-aside-headline { display: block; font-size: .98rem; font-weight: 650; line-height: 1.35; }
.pw-aside-meta {
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: .2rem .6rem;
  color: var(--pw-muted); font-size: .76rem; margin-top: .3rem;
}
.pw-related { list-style: none !important; margin: 0 !important; padding: 0 !important; }
.pw-related li {
  list-style: none !important; margin: 0 !important; padding: .75rem 0 !important;
  border-bottom: 1px solid var(--pw-border);
}
.pw-related li:first-child { padding-top: 0 !important; }
.pw-related li:last-child { border-bottom: 0; padding-bottom: 0 !important; }
.pw-tags { display: flex; flex-wrap: wrap; gap: .4rem; }
.pw-aside a.pw-tag {
  display: inline-block; background: var(--pw-primary); color: #fff !important;
  padding: .38rem .6rem; border-radius: 2px; font-size: .72rem;
  font-weight: 700; letter-spacing: .03em; text-transform: uppercase; line-height: 1.3;
}
.pw-aside a.pw-tag:hover { background: #152a46; color: #fff !important; text-decoration: none !important; }

@media (max-width: 768px) {
  .st-key-pw-article-layout [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
  .st-key-pw-article-layout [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 100% !important; flex: 1 1 100% !important;
  }
  .st-key-pw-article-layout [data-testid="stColumn"]:nth-child(2) {
    border-left: 0; padding-left: 0; margin-top: 1rem;
    border-top: 1px solid var(--pw-border); padding-top: 1.25rem;
  }
}

footer, #MainMenu { visibility: hidden; }

/* Smartphone */
@media (max-width: 640px) {
  .block-container { padding-left: .8rem; padding-right: .8rem; padding-top: 3.6rem; }
  .pw-header .pw-title { font-size: 1.3rem !important; }
  .pw-tagline { font-size: .85rem; }
  .pw-ticker { flex-direction: column; }
  .pw-ticker-label { padding: .35rem .8rem; }
  .pw-ticker-track { padding: .35rem 0; }
  .pw-article h1 { font-size: 1.5rem; }
  .pw-news-row { flex-direction: column; gap: .15rem; }
  .pw-share a { flex: 1 1 45%; justify-content: center; }
  div[data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
  div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { min-width: 100% !important; flex: 1 1 100% !important; }
}

/* Bilder, Aufmacher, Kicker, Fußzeile */
.pw-kicker {
  color: var(--pw-primary); font-size: .74rem; font-weight: 750;
  letter-spacing: .06em; text-transform: uppercase;
}
.pw-kicker-kind {
  color: var(--pw-muted); font-size: .74rem; font-weight: 600;
  letter-spacing: .04em; text-transform: uppercase; margin-left: .45rem;
}
.pw-kicker-kind::before { content: "·"; margin-right: .45rem; color: var(--pw-muted); }
.pw-card-figure, .pw-hero-figure, .pw-article-figure { margin: 0 0 .7rem 0; }
.pw-card-image, .pw-hero-image, .pw-article-image {
  display: block; width: 100%; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 2px;
}
.pw-image-caption, .pw-thumb-caption {
  display: block; color: var(--pw-muted); font-size: .72rem; line-height: 1.35; margin-top: .28rem;
}
.pw-image-caption a { color: var(--pw-muted) !important; text-decoration: underline; }
.pw-thumb-wrap { display: block; margin-bottom: .65rem; }
.pw-thumb-wrap .pw-thumb { margin-bottom: .2rem; }
.pw-section-label, .pw-rail-title {
  font-size: .78rem; font-weight: 750; letter-spacing: .08em; text-transform: uppercase;
  color: var(--pw-primary); border-bottom: 2px solid var(--pw-primary);
  padding-bottom: .35rem; margin: .2rem 0 .9rem 0;
}
.pw-rail-title { margin-top: 1.4rem; }
.pw-rail-title:first-child { margin-top: 0; }
.pw-hero { margin-bottom: 1.6rem; }
.pw-hero-title { font-size: 1.85rem; line-height: 1.2; margin: .45rem 0 .55rem 0; font-weight: 750; }
.pw-hero-title a { color: #1d2430 !important; text-decoration: none !important; }
.pw-hero-title a:hover { color: var(--pw-primary) !important; }
.pw-hero-summary { font-size: 1.05rem; line-height: 1.5; margin: 0 0 .45rem 0; }
.pw-breadcrumb {
  display: flex; flex-wrap: wrap; gap: .35rem; align-items: center;
  color: var(--pw-muted); font-size: .8rem; margin: .2rem 0 .8rem 0;
}
.pw-breadcrumb a { color: var(--pw-muted) !important; text-decoration: none !important; }
.pw-breadcrumb a:hover { color: var(--pw-primary) !important; text-decoration: underline !important; }
.pw-rank-list { list-style: none !important; margin: 0 0 1rem 0 !important; padding: 0 !important; }
.pw-rank-list li {
  display: flex; gap: .7rem; list-style: none !important;
  padding: .65rem 0 !important; border-bottom: 1px solid var(--pw-border);
}
.pw-rank {
  flex: 0 0 1.4rem; font-weight: 750; color: var(--pw-primary); font-size: 1.05rem; line-height: 1.3;
}
.pw-rank-list a { color: #1d2430 !important; text-decoration: none !important; }
.pw-rank-list a:hover { color: var(--pw-primary) !important; text-decoration: underline !important; }
.pw-footer {
  visibility: visible !important;
  display: flex; flex-wrap: wrap; gap: .6rem 1.4rem; align-items: baseline;
  justify-content: space-between;
  border-top: 1px solid var(--pw-border); margin-top: 1.6rem; padding: 1rem 0 .4rem 0;
  color: var(--pw-muted); font-size: .86rem;
}
.pw-footer nav { display: flex; flex-wrap: wrap; gap: .9rem; }
.pw-footer a { color: #1d2430 !important; text-decoration: none !important; font-weight: 600; }
.pw-footer a:hover { color: var(--pw-primary) !important; text-decoration: underline !important; }
.pw-footer-note { width: 100%; font-size: .78rem; }

@media (max-width: 768px) {
  .pw-hero-title { font-size: 1.45rem; }
}

/* Unser Versprechen */
.pw-promise {
  background: var(--pw-primary); color: #fff; border-radius: 3px;
  padding: .85rem 1.15rem; margin: .85rem 0 .8rem 0;
  display: flex; align-items: center; gap: 1.2rem;
}
.pw-promise-label {
  flex: 0 0 auto; font-size: .76rem !important; font-weight: 750; letter-spacing: .08em;
  text-transform: uppercase; color: #fff !important; text-decoration: none !important;
  border-right: 1px solid rgba(255,255,255,.3); padding-right: 1.2rem; line-height: 1.5;
}
.pw-promise-label:hover { text-decoration: underline !important; }
ul.pw-promise-list, .pw-promise-list {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem;
  list-style: none !important; margin: 0 !important; padding: 0 !important; flex: 1;
}
.pw-promise-list li {
  display: flex; align-items: center; gap: .65rem; margin: 0 !important; padding: 0 !important;
  list-style: none !important; min-width: 0; line-height: 1.3;
}
.pw-promise-icon { display: inline-flex; flex: 0 0 auto; }
.pw-promise strong { display: block; color: #fff; font-size: .98rem; }
.pw-promise .pw-promise-detail { display: block; color: #e1e8f1; font-size: .78rem; margin-top: .1rem; }
.pw-promise-about {
  background: var(--pw-soft); border: 1px solid var(--pw-border);
  border-radius: 3px; padding: 1rem; margin: .3rem 0 .5rem 0;
}
.pw-promise-about .pw-promise-icon { color: var(--pw-primary); }
.pw-promise-about strong { display: block; color: var(--pw-primary); }
.pw-promise-about .pw-promise-detail { display: block; color: var(--pw-muted); font-size: .8rem; }
.st-key-pw-privacy { max-width: 780px; }
.st-key-pw-privacy p, .st-key-pw-privacy li { line-height: 1.65; }
.st-key-pw-privacy h4 { margin-top: 1.1rem; color: var(--pw-primary); }

@media (max-width: 900px) {
  .pw-promise { flex-direction: column; align-items: stretch; gap: .55rem; }
  .pw-promise-label { border-right: 0; padding-right: 0; }
}
@media (max-width: 640px) {
  .pw-promise { padding: .7rem .65rem; gap: .45rem; }
  .pw-promise ul.pw-promise-list { gap: .35rem; }
  .pw-promise .pw-promise-list li {
    flex-direction: column; justify-content: flex-start; text-align: center; gap: .25rem;
  }
  .pw-promise .pw-promise-icon svg { width: 20px; height: 20px; }
  .pw-promise strong { font-size: .84rem; }
  .pw-promise .pw-promise-detail { font-size: .7rem; line-height: 1.25; }
  .pw-promise-about ul.pw-promise-list { grid-template-columns: 1fr; }
}

.pw-promise-text { display: flex; flex-direction: column; justify-content: center; }
.pw-promise ul.pw-promise-list { align-items: center; }
.pw-promise .pw-promise-list li { align-items: center; }
.st-key-pw-home-rail .pw-text-link { display: inline-block; margin-bottom: 1rem; }
@media (max-width: 640px) {
 .pw-promise .pw-promise-list li { align-items: center; }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
