#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ ! -x .venv/bin/python ]]; then
  python3.12 -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.txt
printf '%s\n' 'Abra http://127.0.0.1:8000. Ctrl+C para encerrar.'
exec .venv/bin/python app.py
