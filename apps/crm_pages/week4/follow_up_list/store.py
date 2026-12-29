"""Reads the records your rules need, and keeps the letters. Version 1.2: our finished version, course team only."""
import json
import uuid
from datetime import datetime, timezone

from app import db, edit

TABLES = ("donors", "gifts", "contacts", "recurring_plans", "portfolio_assignments", "staff")


def setup():
    with db.transaction() as run:
        run("""create table if not exists follow_up_letters (id text primary key, donor_id text, reason text, gift_ids text,
            facts text, text text, status text, written_at text, changed_at text, changed_by text, approved_by text,
            rejected_why text, sent_by text, sent_on text, second_try text)""")
    add_column("follow_up_letters", "second_try")  # for a database made before this column existed
    add_column("follow_up_letters", "rating", "integer")
    add_column("follow_up_letters", "feedback")


def add_column(table, column, kind="text"):
    """Adds a column if it isn't there yet. Letters already saved keep everything they have."""
    try:
        db.query(f"select {column} from {table} limit 1")
    except Exception:
        with db.transaction() as run:
            run(f"alter table {table} add column {column} {kind}")


def records():
    with db.transaction() as run:
        return {t: run(f"select * from {t}") for t in TABLES}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _open(row):
    return {**row, "facts": json.loads(row["facts"]), "gift_ids": json.loads(row["gift_ids"])}


def letters():
    return db.query(f"""select l.*, d.name, s.name as staff from follow_up_letters l join ({db.DONOR}) d on d.id = l.donor_id
                        left join staff s on s.id = l.changed_by order by l.written_at desc""")


def letter(letter_id):
    found = db.query("select * from follow_up_letters where id = ?", (letter_id,))
    return _open(found[0]) if found else None


def open_letters():
    """{donor_id: letter} for letters still in draft, or approved and not sent."""
    return {r["donor_id"]: r for r in db.query("select * from follow_up_letters where status in ('draft', 'approved')")}


def add(item, text, facts, who, second_try=None):
    new = uuid.uuid4().hex[:10]
    with db.transaction() as run:
        run("""insert into follow_up_letters (id, donor_id, reason, gift_ids, facts, text, status, written_at, changed_at, changed_by, second_try)
               values (?, ?, ?, ?, ?, ?, 'draft', ?, ?, ?, ?)""",
            (new, item["donor_id"], item["reason"], json.dumps(item.get("gift_ids") or []), json.dumps(facts), text, _now(), _now(), who, second_try))
    return new


def change(letter_id, who, **fields):
    fields.update(changed_at=_now(), changed_by=who)
    fields["approved_by"] = who if fields.get("status") == "approved" else None
    with db.transaction() as run:
        run(f"update follow_up_letters set {', '.join(f'{c} = ?' for c in fields)} where id = ?", (*fields.values(), letter_id))


def mark_sent(letter, how, who):
    """Closes the letter, logs the contact and records the thank-you together, so nobody is written to twice."""
    with db.transaction() as run:
        # the second of two quick clicks changes nothing, because the letter is no longer approved
        if not run("update follow_up_letters set status = 'sent', sent_by = ?, sent_on = ?, changed_at = ?, changed_by = ? "
                   "where id = ? and status = 'approved' returning id", (how, db.TODAY, _now(), who, letter["id"])):
            return
        edit.add("contacts", dict(donor_id=letter["donor_id"], staff_id=who, contact_date=db.TODAY,
                                  contact_type="email" if how == "email" else "letter", campaign=None,
                                  notes=f"Follow-up letter: {letter['reason']}"), who, run)
        if letter["reason"] == "not thanked":
            for gift_id in letter["gift_ids"]:
                edit.update("gifts", gift_id, {"thank_you_sent_on": db.TODAY}, who, run)


def phoned(item, letter, who):
    """Staff phoned instead of writing. Logs the call, closes any letter that was waiting, and takes the person off the list."""
    with db.transaction() as run:
        if letter:
            run("update follow_up_letters set status = 'phoned', changed_at = ?, changed_by = ? where id = ? and status in ('draft', 'approved')",
                (_now(), who, letter["id"]))
        edit.add("contacts", dict(donor_id=item["donor_id"], staff_id=who, contact_date=db.TODAY, contact_type="call", campaign=None,
                                  notes=f"Phoned instead of a letter: {item['reason']}"), who, run)
        if item["reason"] == "not thanked":
            for gift_id in item.get("gift_ids") or []:
                edit.update("gifts", gift_id, {"thank_you_sent_on": db.TODAY}, who, run)
