#!/usr/bin/env bash
# Starts the whole demo. Open http://localhost:8150 when it says it's ready. Press Ctrl+C to stop everything.
#   ./start.sh               Luke's chat replays real saved answers. Free, and needs no key
#   ./start.sh --live-luke   Luke answers anything, using your own Claude key from a file called .env here. Costs a few cents
cd "$(dirname "$0")" || exit 1
command -v uv >/dev/null || { echo "This needs uv. README.md says how to install it."; exit 1; }
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV  # settings from other projects must not leak in
exec uv run -q --no-project --python 3.13 --with-requirements apps/requirements.txt python -B apps/demo.py "$@"
