#!/bin/zsh
# Opens the test page. Close this window when finished.
cd "${0:A:h}" || exit 1
curl -s -o /dev/null http://127.0.0.1:8796/log && { open http://127.0.0.1:8796/; exit 0; }
(sleep 1; open http://127.0.0.1:8796/) &
python3 server.py
