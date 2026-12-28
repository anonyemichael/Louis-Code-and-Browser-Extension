#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null || ! python3 -c 'import sys; sys.exit(sys.version_info < (3,10))'; then
  if command -v apt-get >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y python3 python3-venv python3-pip
  else
    echo "Install Python 3.10+ and venv, then rerun setup." >&2; exit 1
  fi
fi
if ! python3 -c 'import ensurepip' >/dev/null 2>&1; then
  if command -v apt-get >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y python3-venv
  else
    echo "Install Python venv support and rerun." >&2; exit 1
  fi
fi
python3 install.py
echo 'Run: export PATH="$HOME/.local/bin:$PATH"; louis'
