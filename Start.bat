@echo off
REM Startet die Politik-Webseite lokal unter Windows
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Erstelle virtuelle Umgebung...
    python -m venv .venv
    if errorlevel 1 (
        echo Python wurde nicht gefunden. Bitte Python installieren.
        pause
        exit /b 1
    )
)

echo Installiere bzw. pruefe Pakete...
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt

echo Starte die App unter http://localhost:8501 ...
".venv\Scripts\python.exe" -m streamlit run app.py

pause
