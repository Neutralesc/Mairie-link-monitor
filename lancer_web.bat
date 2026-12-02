@echo off
rem Demarre l'application web depuis les sources, puis ouvrez http://localhost:8080 dans le navigateur.
cd /d "%~dp0"
py -3 -c "import jinja2, httpx, selectolax" >nul 2>&1
if errorlevel 1 (
  echo Installation des modules necessaires, une seule fois...
  py -3 -m pip install -r requirements.txt
  if errorlevel 1 (
    echo L'installation a echoue. Verifiez l'acces a Internet ou le proxy, puis relancez.
    pause
    exit /b 1
  )
)
py -3 src\mairie_link_monitor.py web --ouvrir
pause
