#!/bin/sh
# Construit le binaire autonome (Linux / macOS) dans dist/. Pour Windows : build_exe.bat.
cd "$(dirname "$0")" || exit 1
python3 -m pip install -r requirements.txt pyinstaller || exit 1
exec python3 -m PyInstaller --noconfirm --clean mairie-link-monitor.spec
