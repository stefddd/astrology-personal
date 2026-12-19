#!/usr/bin/env bash
# Installs kerykeion (github.com/g-battaglia/kerykeion) in a Python 3.11 venv.
# Python 3.13 cannot build pyswisseph, so 3.11 is pinned on purpose.
set -e
VENV="${ASTRO_VENV:-/tmp/astro311}"
if [ ! -x "$VENV/bin/python" ]; then
  command -v uv >/dev/null || pip install -q uv
  uv python install 3.11
  uv venv -p 3.11 "$VENV"
fi
uv pip install -q --python "$VENV/bin/python" kerykeion
"$VENV/bin/python" -c "import kerykeion; print('kerykeion ready')"
