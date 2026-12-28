#!/bin/zsh
set -eu
cd "$(dirname "$0")"
python3 -B fetch.py
exec zsh build/Open.command
