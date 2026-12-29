"""Accounts: learners, mentors and admins. Passwords and links are stored only as hashes."""
import csv
import hashlib
import hmac
import io
import random
import re
import secrets
from datetime import timedelta

from . import db
from .course import log, new_id, now, text
from .story import COMPLAINTS

INVITE_DAYS, SESSION_DAYS, TRIES, SHORTEST = 14, 14, 8, 10
hashed = lambda token: hashlib.sha256(token.encode()).hexdigest()


class Problem(Exception):
    """Something the person can put right. The message is safe to show."""


def _scrypt(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()


def seal(password):
    salt = secrets.token_bytes(16)
    return salt.hex() + "$" + _scrypt(password, salt)


NOBODY = seal(secrets.token_hex(8))  # so an unknown email takes as long to refuse as a wrong password


def matches(password, sealed):
    salt, _, mark = sealed.partition("$")
    return hmac.compare_digest(_scrypt(password, bytes.fromhex(salt)), mark)


def add(email, name, role="learner", mentor_id=None, by="Setup", run=None):
    email, name = email.strip().lower(), " ".join(name.split())[:80]
    if not re.fullmatch(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+", email) or len(email) > 200:
        raise Problem(f"'{email}' doesn't look like an email address.")
    if not name:
        raise Problem(f"{email} needs a name.")
    if run is None:
        with db.transaction() as run:
            return add(email, name, role, mentor_id, by, run)
    if run("select 1 as x from people where email = ?", (email,)):
        raise Problem(f"{email} already has an account.")
    complaint = None
    if role == "learner":  # shared evenly: whichever has been given out least
        given = {r["complaint"]: r["n"] for r in run("select complaint, count(*) as n from people where role = 'learner' group by complaint")}
        fewest = min(given.get(c, 0) for c in COMPLAINTS)
        complaint = random.choice([c for c in COMPLAINTS if given.get(c, 0) == fewest])
    person_id = new_id()
    run("insert into people (id, email, name, role, mentor_id, complaint, active, created_at) values (?, ?, ?, ?, ?, ?, 1, ?)",
        (person_id, email, name, role, mentor_id, complaint, text(now())))
    log(by, f"Added {role} {name}", run)
    return person_id


def read_class(pasted):
    """Rows pasted from a spreadsheet, or a CSV file: name, email, and the mentor's email if you like. Returns (rows, problems)."""
    pasted = pasted.lstrip("\ufeff").strip()
    rows, problems, seen = [], [], set()
    have = {r["email"] for r in db.query("select email from people")}
    mentors = {r["email"]: r for r in db.query("select * from people where role in ('mentor', 'admin') and active = 1")}
    for n, cells in enumerate(csv.reader(io.StringIO(pasted), delimiter="\t" if "\t" in pasted else ","), 1):
        cells = [c.strip() for c in cells]
        if not any(cells) or (n == 1 and "@" not in "".join(cells)):
            continue
        name, email, mentor = (cells + ["", "", ""])[:3]
        email, mentor = email.lower(), mentor.lower()
        if not name or not re.fullmatch(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+", email):
            problems.append(f"Row {n} needs a name, then an email address: {', '.join(cells)[:80]}")
        elif email in have:
            problems.append(f"Row {n}: {email} already has an account.")
        elif email in seen:
            problems.append(f"Row {n}: {email} is in the list twice.")
        elif mentor and mentor not in mentors:
            problems.append(f"Row {n}: there is no mentor with the email {mentor}.")
        else:
            seen.add(email)
            rows.append(dict(name=name, email=email, mentor_id=mentors[mentor]["id"] if mentor else None, mentor=mentors[mentor]["name"] if mentor else ""))
    return rows, problems


def invite(person_id, by):
    """A new personal link. Any earlier link stops working."""
    token = secrets.token_urlsafe(24)
    with db.transaction() as run:
        person = run("select * from people where id = ?", (person_id,))[0]
        run("update people set invite = ?, invite_until = ? where id = ?", (hashed(token), text(now() + timedelta(days=INVITE_DAYS)), person_id))
        log(by, f"Made a sign-in link for {person['name']}", run)
    return token


def invited(token):
    return db.one("select * from people where invite = ? and invite_until > ? and active = 1", (hashed(token), text(now())))


def join(token, password):
    person = invited(token)
    if not person:
        raise Problem("This link has been used or has run out. Ask your mentor for a new one.")
    if len(password) < SHORTEST:
        raise Problem(f"Use at least {SHORTEST} characters.")
    if len(password) > 200:
        raise Problem("That password is too long.")
    with db.transaction() as run:
        run("update people set password = ?, invite = null, invite_until = null, joined_at = coalesce(joined_at, ?) where id = ? and invite = ?",
            (seal(password), text(now()), person["id"], hashed(token)))
        if not run.count:
            raise Problem("This link has just been used.")
        run("delete from sessions where person_id = ?", (person["id"],))
        run("delete from failures where email = ?", (person["email"],))
    return start_session(person["id"])


def sign_in(email, password):
    email, at = email.strip().lower()[:200], now()
    since = text(at - timedelta(minutes=15))
    if db.one("select count(*) as n from failures where email = ? and at > ?", (email, since))["n"] >= TRIES:
        raise Problem("Too many tries. Wait 15 minutes, or ask your mentor for a new sign-in link.")
    person = db.one("select * from people where email = ? and active = 1 and password is not null", (email,))
    if not matches(password[:200], person["password"] if person else NOBODY) or not person:
        with db.transaction() as run:
            run("delete from failures where at <= ?", (since,))
            run("insert into failures (id, email, at) values (?, ?, ?)", (new_id(), email, text(at)))
        raise Problem("That email and password don't match.")
    db.query("delete from failures where email = ?", (email,))
    return start_session(person["id"])


def start_session(person_id):
    token = secrets.token_urlsafe(32)
    with db.transaction() as run:
        run("delete from sessions where until <= ?", (text(now()),))
        run("insert into sessions (token, person_id, until) values (?, ?, ?)", (hashed(token), person_id, text(now() + timedelta(days=SESSION_DAYS))))
    return token


def signed_in(token):
    if not token:
        return None
    return db.one("""select p.*, s.viewing, s.token as session from sessions s join people p on p.id = s.person_id
                     where s.token = ? and s.until > ? and p.active = 1""", (hashed(token), text(now())))


def close(person_id, by):
    """Stop someone signing in. Their work is kept."""
    with db.transaction() as run:
        name = run("select name from people where id = ?", (person_id,))[0]["name"]
        run("update people set active = 0, invite = null where id = ?", (person_id,))
        run("delete from sessions where person_id = ? or viewing = ?", (person_id, person_id))
        log(by, f"Closed {name}'s account", run)


def delete(person_id, by):
    """Remove a person and everything they wrote."""
    with db.transaction() as run:
        person = run("select * from people where id = ?", (person_id,))[0]
        for table in db.OWNED:
            run(f"delete from {table} where person_id = ?", (person_id,))
        run("delete from sessions where viewing = ?", (person_id,))
        run("delete from failures where email = ?", (person["email"],))
        run("update people set mentor_id = null where mentor_id = ?", (person_id,))
        run("delete from people where id = ?", (person_id,))
        for r in run("select id, who, what from log"):  # the log keeps what happened, without the name
            if person["name"] in r["who"] + r["what"]:
                run("update log set who = ?, what = ? where id = ?", (r["who"].replace(person["name"], "Someone deleted"), r["what"].replace(person["name"], "someone deleted"), r["id"]))
        log(by, f"Deleted a {person['role']} and everything they wrote", run)
