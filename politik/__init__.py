"""Politik-Webseite – Anwendungspaket.

Die Pakete sind bewusst getrennt, damit spätere Erweiterungen
(automatisches Holen von Artikeln, KI-Verarbeitung, andere Speicher)
ohne Umbau der Oberfläche möglich sind:

- `politik.models`      Datenklassen (Artikel, Meldung, Rubrik, Bewertung)
- `politik.sources`     Datenquellen (Beispiel-Daten jetzt, RSS/Scraping später)
- `politik.processing`  Verarbeitungs-/KI-Pipeline (derzeit Platzhalter)
- `politik.storage`     Speicherung der Bewertungen (JSON oder SQLite)
- `politik.services`    Fachlogik (Artikel-Dienst, Bewertung, Teilen)
- `politik.ui`          Streamlit-Oberfläche (nur Darstellung)
- `politik.config`      Zentrale Einstellungen
"""

__version__ = "0.1.0"
