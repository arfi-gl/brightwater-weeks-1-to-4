"""The portal's records. SQLite on your computer, Postgres when DATABASE_URL is set. Times are UTC text."""
import atexit
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

URL = os.getenv("DATABASE_URL", "")
LOCAL = Path(os.getenv("PORTAL_DATA") or Path(__file__).resolve().parent.parent / "data") / "portal.sqlite"
_pool = _held = None

TABLES = {
    "people": """id text primary key, email text not null unique, name text not null, role text not null, mentor_id text, complaint text,
        password text, invite text, invite_until text, joined_at text, repo_url text, tool_url text, crm_url text, active integer not null default 1, created_at text not null""",
    "sessions": "token text primary key, person_id text not null, until text not null, viewing text",
    "failures": "id text primary key, email text not null, at text not null",
    "deliveries": "person_id text not null, item text not null, sent_at text not null, how text not null, read_at text, primary key (person_id, item)",
    "changes": "item text primary key, held integer not null default 0, send_at text",
    "extra_time": "person_id text not null, week integer not null, days integer not null, primary key (person_id, week)",
    "events": "person_id text not null, name text not null, at text not null, primary key (person_id, name)",
    "turns": "person_id text not null, n integer not null, question text not null, answer text not null, at text not null, primary key (person_id, n)",
    "drafts": "person_id text not null, week integer not null, body text not null, primary key (person_id, week)",
    "notes": "id text primary key, person_id text not null, week integer not null, body text not null, sent_at text not null",
    "custom": "id text primary key, who text not null, dated text not null, subject text not null, body text not null, at text not null",
    "settings": "name text primary key, value text not null",
    "log": "id text primary key, at text not null, who text not null, what text not null",
}
OWNED = ("sessions", "deliveries", "extra_time", "events", "turns", "drafts", "notes")  # deleted with a person


def _postgres():
    global _pool
    if _pool is None:
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool
        _pool = ConnectionPool(URL, min_size=0, max_size=8, timeout=30, check=ConnectionPool.check_connection,
                               kwargs={"row_factory": dict_row, "prepare_threshold": None}, open=True)
        atexit.register(_pool.close)
    return _pool


@contextmanager
def transaction():
    """Yields run(sql, params). Everything inside is saved together, or not at all. run.count is how many rows changed."""
    def runner(con, fix):
        def run(sql, params=()):
            cur = con.execute(fix(sql), tuple(params))
            run.count = cur.rowcount
            return [dict(r) for r in cur.fetchall()] if cur.description else []
        return run
    if URL:
        with _postgres().connection() as con:
            yield runner(con, lambda s: s.replace("%", "%%").replace("?", "%s"))
        return
    global _held
    if _held is None:  # one connection stays open, or SQLite tidies its files after every save, which takes a tenth of a second
        LOCAL.parent.mkdir(parents=True, exist_ok=True)
        _held = sqlite3.connect(LOCAL, timeout=20, check_same_thread=False)
        _held.execute("pragma journal_mode=wal")
        _held.execute("select count(*) from sqlite_master").fetchall()
    con = sqlite3.connect(LOCAL, timeout=20)
    con.row_factory = sqlite3.Row
    con.execute("pragma synchronous=normal")
    try:
        with con:
            yield runner(con, lambda s: s)
    finally:
        con.close()


def query(sql, params=()):
    with transaction() as run:
        return run(sql, params)


def one(sql, params=()):
    return next(iter(query(sql, params)), None)


def setup():
    with transaction() as run:
        for name, columns in TABLES.items():
            run(f"create table if not exists {name} ({columns})")
