#!/bin/sh
cd "$(dirname "$0")" || exit 1
command -v python3 >/dev/null 2>&1 || { echo "Python 3 est requis pour le mode serveur. La version index.html fonctionne sans installation."; read answer; exit 1; }
echo "Ouvrez http://127.0.0.1:8765 dans votre navigateur."
python3 server.py
