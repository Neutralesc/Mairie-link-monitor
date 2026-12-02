"""Emplacement des fichiers : en développement (dossier du projet) ou une fois le programme empaqueté en .exe.

- `racine_donnees()` : dossier où le programme lit et écrit ses fichiers (config.toml, data/, reports/, resultats/).
  Empaqueté : le dossier qui contient le .exe ; sinon la racine du projet.
- `racine_ressources()` : dossier des fichiers fournis avec le programme (public/static, src/templates).
  Empaqueté : le dossier d'extraction de PyInstaller ; sinon la racine du projet.
Bibliothèque standard uniquement.
"""
from __future__ import annotations

import sys
from pathlib import Path

_PROJET = Path(__file__).resolve().parents[1]


def gele() -> bool:
    """Vrai quand le programme tourne depuis un .exe construit avec PyInstaller."""
    return bool(getattr(sys, "frozen", False))


def racine_donnees() -> Path:
    return Path(sys.executable).resolve().parent if gele() else _PROJET


def racine_ressources() -> Path:
    return Path(getattr(sys, "_MEIPASS", _PROJET)) if gele() else _PROJET
