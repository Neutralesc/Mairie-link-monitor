# -*- mode: python ; coding: utf-8 -*-
# Configuration PyInstaller : un seul fichier mairie-link-monitor.exe (Windows) ou binaire équivalent (Linux, macOS).
# Construction : build_exe.bat (Windows) ou ./build_exe.sh. Le résultat est écrit dans dist/.
import os

from PyInstaller.utils.hooks import collect_data_files

racine = os.path.abspath(SPECPATH)
src = os.path.join(racine, "src")
# Les modules du projet sont importés par leur nom court (sys.path contient src/) et certains seulement à l'usage
# (import dans une fonction) : on les déclare tous pour qu'ils soient embarqués.
modules = sorted(f[:-3] for f in os.listdir(src) if f.endswith(".py"))

a = Analysis(
    [os.path.join(src, "mairie_link_monitor.py")],
    pathex=[src],
    datas=[
        (os.path.join(src, "templates"), os.path.join("src", "templates")),
        (os.path.join(racine, "public", "static"), os.path.join("public", "static")),
    ] + collect_data_files("certifi"),
    hiddenimports=modules,
    excludes=["tkinter", "psycopg", "psycopg_binary", "pytest", "unittest.mock"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="mairie-link-monitor",
    console=True,            # fenêtre de commandes visible : journal et arrêt par Ctrl+C
    upx=False,
)
