#!/bin/sh
# Builds dist/PrismRPC-macOS-<arch>.zip (run on a Mac).
set -e
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt pyinstaller
python3 -m PyInstaller --clean -y --onedir --windowed --icon icon.ico --name PrismRPC \
  --add-data "icon.ico:." --hidden-import pystray._darwin --collect-all customtkinter main.py
ditto -c -k --keepParent dist/PrismRPC.app "dist/PrismRPC-macOS-$(uname -m).zip"
