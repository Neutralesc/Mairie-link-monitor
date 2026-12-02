@echo off
rem Construit mairie-link-monitor.exe (Windows) : double-cliquez ici. Python 3.11+ requis (py -3).
cd /d "%~dp0"
py -3 -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
  echo Installation des modules impossible : verifiez l'acces a Internet ou le proxy.
  pause
  exit /b 1
)
py -3 -m PyInstaller --noconfirm --clean mairie-link-monitor.spec
if errorlevel 1 (
  echo La construction a echoue.
  pause
  exit /b 1
)
echo.
echo Termine : dist\mairie-link-monitor.exe
pause
