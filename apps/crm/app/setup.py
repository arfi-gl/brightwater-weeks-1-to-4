"""Prepares the database the first time the CRM starts, by copying in Brightwater's records.

To throw away your changes and start again, add --reset to the start.py command.
"""
import shutil
import sqlite3
import sys

from app import db

NUMBERS = {"amount", "active", "contact_every_days", "do_not_contact", "email_opt_out", "is_sponsor", "is_capital"}
CHANGES = """create table if not exists changes (id text primary key, made_at text, staff_id text, action text,
    table_name text, row_id text, before text, after text, undone integer)"""


def _tables():
    con = sqlite3.connect(f"file:{db.SEED}?mode=ro", uri=True)
    try:
        for (table,) in con.execute("select name from sqlite_master where type = 'table' order by name").fetchall():
            cur = con.execute(f"select * from {table}")
            yield table, [c[0] for c in cur.description], cur.fetchall()
    finally:
        con.close()


def _fill_postgres(con):
    for table, columns, rows in _tables():
        kinds = ["integer" if c in NUMBERS else "double precision" if c == "probability" else "text" for c in columns]
        kinds = [k + " primary key" if c in ("id", "level") else k for c, k in zip(columns, kinds)]
        con.execute(f"create table {table} ({', '.join(f'{c} {k}' for c, k in zip(columns, kinds))})")
        with con.cursor().copy(f"copy {table} ({', '.join(columns)}) from stdin") as copy:
            for row in rows:
                copy.write_row(row)
        if "donor_id" in columns:
            con.execute(f"create index {table}_donor on {table} (donor_id)")


def prepare():
    if not db.EDITING:
        return
    if db.URL:
        with db._postgres().connection() as con:
            con.execute("select pg_advisory_xact_lock(2026)")  # two copies starting together must not both fill it
            if not con.execute("select to_regclass('donors') as found").fetchone()["found"]:
                _fill_postgres(con)
    elif not db.LOCAL.exists():
        part = db.LOCAL.with_suffix(".part")
        shutil.copy(db.SEED, part)
        part.replace(db.LOCAL)
    with db.transaction() as run:
        run(CHANGES)


def reset():
    if db.URL:
        with db.transaction() as run:
            for r in run("select tablename from pg_tables where schemaname = 'public'"):
                run(f'drop table "{r["tablename"]}" cascade')
    else:
        db.LOCAL.unlink(missing_ok=True)
    prepare()


def main(reset_first=False):
    where = "your online database" if db.URL else "the copy on this computer"
    if reset_first:
        if input(f"This deletes every change in {where}. Type yes to go on: ").strip().lower() != "yes":
            sys.exit("Nothing was changed.")
        reset()
    print("Ready:", db.query("select count(*) as n from donors")[0]["n"], "donors in", where)
