"""Keeps a log of every time the CRM uses an AI model: which model, how much text, how long. Supplied.

It never keeps the text itself, so donors' details stay out of it.
"""
import logging
import uuid
from datetime import datetime, timezone

from app import db


def setup():
    with db.transaction() as run:
        run("""create table if not exists ai_calls (id text primary key, made_at text, purpose text, model text,
            input_tokens integer, output_tokens integer, seconds real, finished integer)""")


def add(purpose, model, input_tokens, output_tokens, seconds, finished):
    try:
        with db.transaction() as run:
            run("insert into ai_calls values (?, ?, ?, ?, ?, ?, ?, ?)",
                (uuid.uuid4().hex[:12], datetime.now(timezone.utc).isoformat(timespec="seconds"), purpose, model,
                 input_tokens, output_tokens, round(seconds, 1), int(finished)))
    except Exception:  # a letter matters more than its line in the log
        logging.exception("Couldn't log an AI call")


def every():
    return db.query("select * from ai_calls order by made_at, id")
