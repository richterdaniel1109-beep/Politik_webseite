"""Zentrale Einstellungen der Anwendung.

Werte können über Umgebungsvariablen oder `st.secrets` überschrieben werden.
Reihenfolge: Umgebungsvariable > st.secrets > Standardwert.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

APP_NAME = "Politik einfach erklärt"
APP_TAGLINE = "Aktuelle Meldungen und Zusammenhänge – so aufbereitet, dass du sofort mitreden kannst."

# Hinweis, der überall dort erscheint, wo Beispiel-Daten angezeigt werden.
SAMPLE_LABEL = "Beispieldaten"

# Funktionen, die erst mit einer späteren Registrierung zurückkehren.
# Solange beide Werte False sind, speichert die Anwendung keine Nutzerdaten.
FEATURE_BOOKMARKS = False
FEATURE_RATINGS = False


def _secret(name: str) -> str | None:
    """Liest einen Wert aus st.secrets, ohne zu scheitern, wenn keine secrets.toml existiert."""
    try:
        import streamlit as st

        value = st.secrets.get(name)  # type: ignore[attr-defined]
        return str(value) if value is not None else None
    except Exception:  # noqa: BLE001 – fehlende secrets.toml ist kein Fehler
        return None


def get_setting(name: str, default: str) -> str:
    value = os.environ.get(name)
    if value:
        return value
    value = _secret(name)
    if value:
        return value
    return default


@dataclass(frozen=True)
class Settings:
    """Laufzeit-Einstellungen."""

    storage_backend: str  # "json" oder "sqlite"
    storage_path: Path
    base_url: str  # leer = automatisch aus der Browser-Adresse ermitteln
    data_source: str  # "sample" (später z. B. "rss")

    @classmethod
    def load(cls) -> "Settings":
        backend = get_setting("POLITIK_STORAGE_BACKEND", "json").lower()
        default_path = DATA_DIR / ("ratings.sqlite3" if backend == "sqlite" else "ratings.json")
        path = Path(get_setting("POLITIK_STORAGE_PATH", str(default_path)))
        return cls(
            storage_backend=backend,
            storage_path=path,
            base_url=get_setting("POLITIK_BASE_URL", "").rstrip("/"),
            data_source=get_setting("POLITIK_DATA_SOURCE", "sample").lower(),
        )
