#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if [ ! -d venv ]; then
  echo "Creating venv..."
  python3 -m venv venv
  venv/bin/pip install -q -r requirements.txt 2>/dev/null || true
fi
echo "Video Studio - CLI tool (no web server)"
echo "Activating venv. Run: python burn_finish.py --help"
exec "$SHELL" -i -c "source venv/bin/activate && exec $SHELL"
