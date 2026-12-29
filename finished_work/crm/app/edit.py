"""Changes to records. Every one is written to the change history and can be undone."""
import json
import uuid
from datetime import datetime, timezone

from app import db

TABLES = {"donors", "gifts", "contacts", "tasks", "planned_asks"}


def _log(run, who, action, table, row_id, before, after):
    run("insert into changes values (?, ?, ?, ?, ?, ?, ?, ?, 0)",
        (uuid.uuid4().hex, datetime.now(timezone.utc).isoformat(timespec="microseconds"), who, action, table, row_id,
         json.dumps(before) if before else None, json.dumps(after) if after else None))


def _one(run, table, row_id):
    assert table in TABLES
    found = run(f"select * from {table} where id = ?", (row_id,))
    if not found:
        raise LookupError("That record no longer exists")
    return found[0]


def _insert(run, table, row):
    run(f"insert into {table} ({', '.join(row)}) values ({', '.join('?' * len(row))})", tuple(row.values()))


def _set(run, table, row_id, fields):
    run(f"update {table} set {', '.join(f'{c} = ?' for c in fields)} where id = ?", (*fields.values(), row_id))


def add(table, row, who, run=None):
    assert table in TABLES
    row = {"id": f"{table[0]}_{uuid.uuid4().hex[:8]}", **row}
    if run is None:
        with db.transaction() as run:
            return add(table, row, who, run)
    _insert(run, table, row)
    _log(run, who, "added", table, row["id"], None, row)
    return row["id"]


def update(table, row_id, fields, who, run=None):
    if run is None:
        with db.transaction() as run:
            return update(table, row_id, fields, who, run)
    old = _one(run, table, row_id)
    new = {c: v for c, v in fields.items() if old[c] != v}
    if new:
        _set(run, table, row_id, new)
        _log(run, who, "changed", table, row_id, {c: old[c] for c in new}, new)


def remove(table, row_id, who):
    with db.transaction() as run:
        old = _one(run, table, row_id)
        if table == "donors":
            for other in ("gifts", "contacts", "tasks", "planned_asks", "recurring_plans", "soft_credits"):
                if run(f"select donor_id from {other} where donor_id = ? limit 1", (row_id,)):
                    raise ValueError("This donor has a history, so the record can't be deleted. Mark them Do not contact instead.")
        if table == "gifts" and run("select id from soft_credits where gift_id = ? limit 1", (row_id,)):
            raise ValueError("Another donor has a linked credit for this gift, so it can't be deleted.")
        run(f"delete from {table} where id = ?", (row_id,))
        _log(run, who, "deleted", table, row_id, old, None)


def _move(run, donor_id, staff_id):
    old = run("select staff_id from portfolio_assignments where donor_id = ? and end_date is null", (donor_id,))
    run("update portfolio_assignments set end_date = ? where donor_id = ? and end_date is null", (db.TODAY, donor_id))
    if staff_id:
        run("insert into portfolio_assignments (donor_id, staff_id, start_date, end_date) values (?, ?, ?, null)",
            (donor_id, staff_id, db.TODAY))
    return old[0]["staff_id"] if old else None


def set_owner(donor_id, staff_id, who, run=None):
    """Keeps the old owner in the donor's history."""
    if run is None:
        with db.transaction() as run:
            return set_owner(donor_id, staff_id, who, run)
    now = run("select staff_id from portfolio_assignments where donor_id = ? and end_date is null", (donor_id,))
    if (now[0]["staff_id"] if now else None) == (staff_id or None):
        return
    old = _move(run, donor_id, staff_id)
    _log(run, who, "moved", "donors", donor_id, {"looked_after_by": old}, {"looked_after_by": staff_id or None})


def undo(change_id, who):
    with db.transaction() as run:
        found = run("select * from changes where id = ?", (change_id,))
        if not found or found[0]["undone"]:
            raise LookupError("That change has already been undone")
        c = found[0]
        before, after = (json.loads(c[k]) if c[k] else None for k in ("before", "after"))
        later = run("select id from changes where row_id = ? and undone = 0 and made_at > ? limit 1", (c["row_id"], c["made_at"]))
        if later:
            raise ValueError("This record has been changed again since. Undo the newer change first.")
        if c["action"] == "added":
            if c["table_name"] == "donors" and any(run(f"select donor_id from {t} where donor_id = ? limit 1", (c["row_id"],))
                                                   for t in ("gifts", "contacts", "tasks", "planned_asks")):
                raise ValueError("This donor now has a history. Undo those records first.")
            run(f"delete from {c['table_name']} where id = ?", (c["row_id"],))
        elif c["action"] == "deleted":
            _insert(run, c["table_name"], before)
        elif c["action"] == "moved":
            _move(run, c["row_id"], before["looked_after_by"])
        else:
            _set(run, c["table_name"], c["row_id"], before)
        run("update changes set undone = 1 where id = ?", (change_id,))
        return after


def history(limit=100):
    rows = db.query("""select c.*, s.name as staff from changes c left join staff s on s.id = c.staff_id
                       order by c.made_at desc limit ?""", (limit,))
    donors = {}
    for r in rows:
        r["before"], r["after"] = (json.loads(r[k]) if r[k] else {} for k in ("before", "after"))
        r["donor_id"] = r["row_id"] if r["table_name"] == "donors" else {**r["before"], **r["after"]}.get("donor_id")
        if not r["donor_id"]:
            found = db.query(f"select donor_id from {r['table_name']} where id = ?", (r["row_id"],))
            r["donor_id"] = found[0]["donor_id"] if found else None
        if r["donor_id"] and r["donor_id"] not in donors:
            found = db.query(f"select name from ({db.DONOR}) x where id = ?", (r["donor_id"],))
            donors[r["donor_id"]] = found[0]["name"] if found else None
        r["donor"] = donors.get(r["donor_id"])
    return rows
