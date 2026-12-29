#!/bin/bash
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null; then echo "Install Python 3 first."; read -r -p "Press Return to close."; exit 1; fi
echo "Open http://127.0.0.1:8765 in Chrome. Keep this window open."
if [ -x .venv/bin/python ]; then exec .venv/bin/python server.py; else exec python3 server.py; fi
