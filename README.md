# Politik einfach erklärt – Politik-Webseite mit Streamlit

Eine übersichtliche Politik-Webseite auf Basis von [Streamlit](https://streamlit.io).
Sie zeigt **aktuelle Meldungen** in einer Push-ähnlichen Darstellung und bietet **Erklärungen**
zu politischen Geschehnissen – in einfacher, nüchterner Sprache, faktenbasiert und neutral.

> **Hinweis:** Alle Inhalte sind derzeit **Beispieldaten**. Das automatische Holen von Artikeln
> (Scraping/RSS) und die KI-Verarbeitung sind für spätere Versionen vorgesehen. Die Struktur ist
> darauf ausgelegt.

## Funktionen

- **Aktuelle Meldungen (Push-ähnlich):** Laufband (Ticker) oben auf jeder Seite, chronologische
  Meldungsliste und ein Hinweis (Toast) auf die neueste Meldung beim Öffnen der Seite.
- **Artikel in einfacher Sprache:** kurze Sätze, klare Gliederung, nüchterner Ton.
- **Rubriken für Erklärungen:** z. B. *Russland-Ukraine-Krieg* (mit historischem Kontext),
  *Europäische Union* und *Bundestag & Gesetzgebung*. Erklärungen nennen Quellen und Grundlagen.
- **Bewertungssystem (derzeit deaktiviert):** Jeder Artikel kann nach drei Kriterien mit je 1–5 Sternen bewertet werden:
  1. Verständlichkeit
  2. Ausgewogenheit/Neutralität
  3. Faktengehalt/Informationsqualität

  Die **Gesamtsterne** sind der Durchschnitt der drei Kriterien. Angezeigt werden Durchschnitt
  und Anzahl der Bewertungen.
- **Artikel teilen:** Jeder Artikel hat einen eigenen Link (`?artikel=<slug>`), der direkt den
  Artikel öffnet. Teilen per Link kopieren, WhatsApp, X oder E-Mail.
- **Artikel speichern (derzeit deaktiviert):** Die Schaltfläche **Speichern** merkt sich einen Artikel für die aktuelle Sitzung.
  Die gespeicherten Artikel stehen unter **Gespeichert**. Beim Neuladen oder Schließen der Seite gehen sie verloren.
- **Weiterlesen:** Jede Artikelseite zeigt den nächsten Artikel, verwandte Artikel und anklickbare Themen.
- **Aufmacher auf der Startseite:** Der neueste Artikel steht groß mit Bild, Dachzeile, Titel, Kurztext und Lesezeit.
- **Bild-Teaser:** Artikelkarten zeigen ein Bild mit Bildunterschrift.
- **Dachzeilen:** Über den Überschriften stehen Rubrik und Artikelart (Meldung oder Erklärung).
- **Lesezeit:** Geschätzte Lesezeit in Minuten bei Artikeln und Teasern.
- **Brotkrumen:** Die Artikelseite zeigt den Pfad Startseite / Rubrik / Artikel.
- **Erklärungen auf der Startseite:** Eine Seitenleiste zeigt Hintergrundartikel. Wenn Bewertungen aktiviert sind, stehen dort die am besten bewerteten Artikel.
- **Suche:** Ein Suchfeld in der Seitenleiste durchsucht alle Artikel (?suche=<Begriff>).
- **Fußzeile:** Links zu Über uns, Impressum und Datenschutz. Das Impressum ist derzeit noch ein Platzhalter; die Datenschutzerklärung ist in `politik/privacy.py` hinterlegt.
- **Bilder mit Nachweis:** Jeder Beispielartikel hat ein Bild. Die Bildunterschrift kennzeichnet KI-generierte Bilder und nennt bei Bildern aus dem Netz Quelle und Lizenz.
- **Suche und Filter** in den Erklärungen.
- **Responsives Design** für Desktop und Smartphone.
- **Keine Registrierung, kein Newsletter.**
- **Werbefrei, kostenlos, ohne Tracking:** Hinweisleiste auf jeder Seite sowie „Unser Versprechen“ unter Über uns und in der Fußzeile.
- **Datenschutzerklärung** unter `?seite=datenschutz`.


## Datenschutz und deaktivierte Funktionen

Die Anwendung speichert derzeit keine Nutzerdaten. Artikel speichern und Artikel bewerten sind deaktiviert.
Der Code bleibt erhalten und kann in `politik/config.py` wieder eingeschaltet werden, wenn später eine Registrierung hinzukommt:

| Einstellung | Standard | Funktion |
| --- | --- | --- |
| `FEATURE_BOOKMARKS` | `False` | Schaltfläche „Speichern“, Seite „Gespeichert“ und zugehörige Navigation |
| `FEATURE_RATINGS` | `False` | Bewertung von Artikeln, Anzeige der Sterne und Liste „Am besten bewertet“ |

Wenn `FEATURE_RATINGS = False` ist, öffnet die Anwendung keinen Bewertungsspeicher und schreibt weder JSON- noch SQLite-Dateien.
Beim späteren Aktivieren muss auch die Datenschutzerklärung angepasst werden.

In `.streamlit/config.toml` ist `browser.gatherUsageStats = false` gesetzt.
Bilder, Schriften und Skripte werden von der Anwendung selbst ausgeliefert.
Teilen-Links sind einfache Links; WhatsApp, X oder das E-Mail-Programm werden erst beim Anklicken geöffnet.
Der Hosting-Anbieter Streamlit Community Cloud verarbeitet dennoch technisch notwendige Daten; dies beschreibt die Datenschutzerklärung.

> **Rechtlicher Hinweis:** Die Datenschutzerklärung sollte einmal rechtlich geprüft und aktualisiert werden
> (zum Beispiel mit e-recht24), sobald die Website online ist. Zuvor müssen die Kontaktdaten des Verantwortlichen
> (`[Name, Anschrift, E-Mail – wird ergänzt]`) und ein vollständiges Impressum ergänzt werden.

## Richtlinien für Inhalte und Bilder

- Texte bleiben sachlich, neutral und in einfacher Sprache. Beispielinhalte sind als **Beispieldaten** gekennzeichnet.
- Jedes Bild braucht einen Nachweis in den Artikeldaten.
- **Selbst erzeugte Bilder** müssen klar als KI-generiert gekennzeichnet sein. Dafür gibt es das Feld `ki_generiert`. Ist es `true`, lautet die Bildunterschrift **„Bild: KI-generiert“**.
- **Bilder aus dem Netz** werden aus Datenschutzgründen als Kopie im Repository gespeichert und dort ausgeliefert. Sie behalten ihre Quellenangabe: `bild_quelle`, `bild_lizenz` und, wenn vorhanden, `bild_url_quelle` (Link zur Quellseite). Es dürfen nur Bilder mit passender Lizenz verwendet werden.
- Die Kennzeichnung gilt überall, wo das Bild erscheint: Aufmacher, Artikelkarten, Artikelseite und Vorschaubild „Nächster Artikel“.

Bildfelder in `data/artikel.json`:

| Feld | Bedeutung |
| --- | --- |
| `image` | Pfad im Repository, z. B. `static/images/<slug>.jpg`, Bilder aus dem Netz vorher lokal unter `static/images/` ablegen |
| `ki_generiert` | `true`, wenn das Bild selbst erzeugt wurde |
| `bild_quelle` | Quelle eines Bildes aus dem Netz; bei KI-Bildern leer lassen |
| `bild_lizenz` | Lizenz eines Bildes aus dem Netz |
| `bild_url_quelle` | Adresse der Quellseite eines Bildes aus dem Netz |

Lokale Bilder liegen unter `static/images/`. Streamlit liefert diesen Ordner aus, weil in `.streamlit/config.toml` `enableStaticServing = true` gesetzt ist.

## Projektstruktur

```text
Politik_webseite/
├── app.py                          # Hauptdatei (streamlit run app.py)
├── requirements.txt                # Abhängigkeiten
├── README.md
├── .gitignore
├── .streamlit/
│   ├── config.toml                 # Theme und Server-Einstellungen
│   └── secrets.toml.example        # Vorlage für optionale Einstellungen
├── static/
│   └── images/                     # Artikelbilder
├── data/
│   ├── rubriken.json               # Rubriken (Beispieldaten)
│   ├── artikel.json                # Artikel: Meldungen und Erklärungen (Beispieldaten)
│   └── meldungen.json              # Kurzmeldungen für Ticker/Liste (Beispieldaten)
├── politik/
│   ├── config.py                   # Einstellungen (Umgebungsvariablen / st.secrets)
│   ├── models.py                   # Datenklassen: Article, NewsItem, Rubrik, Rating, RatingSummary
│   ├── bookmarks.py                # Gespeicherte Artikel einer Sitzung
│   ├── images.py                   # Bildpfade und Bildnachweise
│   ├── privacy.py                  # Datenschutzerklärung
│   ├── services.py                 # Fachlogik: Artikel-Dienst, Bewertungen, Teilen-Links
│   ├── sources/                    # Datenquellen
│   │   ├── base.py                 #   Schnittstelle ContentSource
│   │   ├── sample.py               #   Beispiel-Daten aus JSON
│   │   └── rss.py                  #   Platzhalter für RSS/Scraping
│   ├── processing/                 # Verarbeitungs-/KI-Pipeline
│   │   ├── base.py                 #   Schnittstelle ProcessingPipeline
│   │   └── noop.py                 #   Platzhalter (gibt Artikel unverändert zurück)
│   ├── storage/                    # Speicherung der Bewertungen
│   │   ├── base.py                 #   Schnittstelle RatingStore
│   │   ├── json_store.py           #   JSON-Datei
│   │   └── sqlite_store.py         #   SQLite-Datenbank
│   └── ui/                         # Oberfläche (nur Darstellung)
│       ├── styles.py               #   CSS, responsiv
│       ├── article_extras.py       #   Speichern, Teilen, nächster Artikel, verwandte Inhalte
│       ├── promise.py              #   Hinweis: werbefrei, kostenlos, ohne Tracking
│       ├── browser.py              #   Interne Navigation ohne Neuladen
│       ├── components.py           #   Bausteine: Ticker, Karten, Sterne, Teilen
│       └── pages.py                #   Seiten: Start, Meldungen, Erklärungen, Rubriken, Artikel
└── tests/
    ├── test_core.py                # Tests für Speicher, Slug-Suche und Teilen-Links
    ├── test_article_features.py    # Tests für verwandte Artikel, Themen und Speichern
    ├── test_images_and_layout.py   # Tests für Bildnachweise, Lesezeit und Bewertungsrang
    └── test_feature_flags.py       # Tests für deaktivierte Funktionen und Datenschutz
``

## Lokale Einrichtung

Voraussetzung: **Python 3.10 oder neuer**.

### Windows (Zielordner `C:\Projects\Politik_webseite`)

``powershell
git clone https://github.com/richterdaniel1109-beep/Politik_webseite.git C:\Projects\Politik_webseite
cd C:\Projects\Politik_webseite
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
``

Falls `python` nicht gefunden wird, `py -m venv .venv` verwenden. Wird das Aktivieren der
virtuellen Umgebung durch die Ausführungsrichtlinie blockiert, kann alternativ direkt
`.venv\Scripts\python.exe -m streamlit run app.py` gestartet werden.

### Linux / macOS

``bash
git clone https://github.com/richterdaniel1109-beep/Politik_webseite.git
cd Politik_webseite
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
``

Die App öffnet sich im Browser unter <http://localhost:8501>.

### Tests ausführen

``bash
python -m unittest discover -s tests -v
``

## Einstellungen

Optional können folgende Werte als Umgebungsvariable oder in `.streamlit/secrets.toml`
gesetzt werden (Vorlage: `.streamlit/secrets.toml.example`):

| Einstellung | Standard | Bedeutung |
| --- | --- | --- |
| `POLITIK_BASE_URL` | automatisch erkannt | Öffentliche Adresse der App für Teilen-Links, z. B. `https://<app-name>.streamlit.app` |
| `POLITIK_STORAGE_BACKEND` | `json` | Speicher für Bewertungen (nur bei aktivierter Funktion): `json` oder `sqlite` |
| `POLITIK_STORAGE_PATH` | `data/ratings.json` bzw. `data/ratings.sqlite3` | Pfad der Speicherdatei |
| `POLITIK_DATA_SOURCE` | `sample` | Datenquelle (derzeit nur `sample`) |

`.streamlit/secrets.toml` ist in `.gitignore` eingetragen und soll nicht veröffentlicht werden.

## Veröffentlichung auf Streamlit Community Cloud (öffentlich)

1. Auf <https://share.streamlit.io> anmelden (z. B. mit dem GitHub-Konto).
2. **Create app** bzw. **New app** wählen und **aus einem GitHub-Repository** deployen.
3. Repository: `richterdaniel1109-beep/Politik_webseite`, Branch: `main`, Hauptdatei: `app.py`.
4. Optional unter **Advanced settings** die Python-Version wählen und unter **Secrets** z. B.
   `POLITIK_BASE_URL = "https://<app-name>.streamlit.app"` eintragen.
5. **Deploy** klicken. Nach kurzer Zeit ist die App unter einer öffentlichen Adresse erreichbar.
6. Damit die App öffentlich ist, muss das Repository öffentlich sein (oder die App in den
   Einstellungen der Cloud öffentlich geschaltet werden).

Neue Commits auf `main` werden von Streamlit Community Cloud automatisch übernommen.

### Hinweis zur Speicherung der Bewertungen

Dieser Abschnitt betrifft nur den Fall, dass `FEATURE_RATINGS` später wieder aktiviert wird.

Streamlit Community Cloud speichert Dateien nur **vorübergehend**. Bewertungen, die in der
JSON-Datei oder SQLite-Datenbank liegen, können bei einem Neustart oder Neu-Deployment der App
**verloren gehen**. Für den dauerhaften Betrieb sollte der Speicher über die Schnittstelle
`RatingStore` (`politik/storage/base.py`) durch eine externe Datenbank ersetzt werden
(z. B. eine gehostete SQL- oder Dokumentendatenbank).

## Erweiterung (Roadmap)

- [ ] **Automatisches Holen von Artikeln:** RSS-Feeds oder Scraping von Quellen mit Nutzungsrecht
      als neue `ContentSource` (`politik/sources/rss.py` ist als Vorlage angelegt).
- [ ] **KI-Verarbeitung:** Umformulieren in einfache Sprache, Zusammenfassungen, Prüfung auf
      Neutralität und Zuordnung zu Rubriken als `ProcessingPipeline`
      (`politik/processing/`).
- [ ] **Registrierung** und damit verbunden die erneute Aktivierung von gespeicherten Artikeln und Bewertungen; vorher Datenschutzerklärung aktualisieren.
- [ ] **Dauerhafte Speicherung** der Bewertungen in einer externen Datenbank.
- [ ] **Dauerhaft gespeicherte Artikel** über eine Sitzung hinaus.
- [ ] Weitere Rubriken und Erklärungen.
- [ ] Zeitgesteuerte Aktualisierung der Meldungen.

Da Oberfläche, Datenquellen, Verarbeitung und Speicherung getrennt sind, können diese
Erweiterungen ergänzt werden, ohne die Oberfläche umzubauen.
