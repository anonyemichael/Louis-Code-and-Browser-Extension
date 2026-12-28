#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 install.py
echo 'If louis is not found, add ~/.local/bin to PATH.'
