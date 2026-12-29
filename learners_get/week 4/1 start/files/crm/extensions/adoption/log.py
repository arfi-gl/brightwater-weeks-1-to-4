"""Keeps a log of who does what on the follow-up page. Supplied. It never keeps donors' names or a letter's words.

Use it from another extension like this:

    from adoption import log
    log.add(me(request), "opened list")
    log.add(me(request), "approved", letter_id)
"""
import logging
import uuid
from datetime import datetime, timezone

from app import db

# The page counts these: opened list, opened letter, edited, approved, rejected, sent. Use your own words for anything new


def setup():
    with db.transaction() as run:
        run("create table if not exists page_events (id text primary key, at text, staff_id text, what text, letter_id text)")


def add(staff_id, what, letter_id=None):
    try:
        with db.transaction() as run:
            run("insert into page_events values (?, ?, ?, ?, ?)",
                (uuid.uuid4().hex[:12], datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f"), staff_id, what, letter_id))
    except Exception:  # staff's work matters more than a line in the log
        logging.exception("Couldn't log what happened on the page")


def every():
    rows = db.query("select e.at, s.name as staff, e.what, e.letter_id from page_events e join staff s on s.id = e.staff_id order by e.at, e.id")
    return [{**r, "at": r["at"][:19]} for r in rows]
