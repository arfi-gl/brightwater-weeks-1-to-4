#!/usr/bin/env bash
# Run the FollowUp Assistant at http://localhost:8000
# Set ANTHROPIC_API_KEY first for real drafts. Without it, you get a labelled sample.
cd "$(dirname "$0")" || exit 1
exec uv run --no-project --python 3.13 --with-requirements requirements.txt \
  uvicorn app:app --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}"
