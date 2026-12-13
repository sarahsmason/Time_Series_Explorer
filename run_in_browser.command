#!/usr/bin/env bash
# Double-click to run the Time Series Viewer inside your web browser (macOS).
# Uses only Python's built-in web server; nothing is installed. Your CSV files stay on this computer;
# an internet connection is needed to load the in-browser Python engine.
# First time on a Mac: right-click this file and choose Open, then confirm.
cd "$(dirname "$0")"

PY=$(command -v python3 || command -v python || true)
if [ -z "$PY" ]; then
  echo "Python is needed to serve the page. Install it from https://www.python.org/downloads/"
  read -r -p "Press Enter to close."
  exit 1
fi

# If an earlier copy is still running it would keep showing the old version
if lsof -iTCP:8765 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "The app is already running from another window, possibly an older copy."
  echo "Close that Terminal window, then double-click this file again."
  read -r -p "Press Enter to close."
  exit 1
fi

echo "Opening http://localhost:8765 in your browser. The first load takes 20-60 seconds."
echo "Close this window (or press Ctrl+C) to stop."
( sleep 2; open "http://localhost:8765/" 2>/dev/null || xdg-open "http://localhost:8765/" 2>/dev/null ) &
exec "$PY" -m http.server 8765 --bind 127.0.0.1
