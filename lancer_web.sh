#!/bin/sh
# Démarre l'application web depuis les sources, puis ouvrez http://localhost:8080 dans le navigateur.
cd "$(dirname "$0")" || exit 1
if ! python3 -c "import jinja2, httpx, selectolax" >/dev/null 2>&1; then
  echo "Installation des modules nécessaires, une seule fois..."
  python3 -m pip install -r requirements.txt || { echo "L'installation a échoué : vérifiez l'accès à Internet ou le proxy." >&2; exit 1; }
fi
exec python3 src/mairie_link_monitor.py web "$@"
