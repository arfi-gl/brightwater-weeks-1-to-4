"""Dates, and what reaches whom. deliver() is safe to run as often as you like: each item reaches each learner once."""
import json
import os
import secrets
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from . import db
from .story import BY_KEY, ITEMS, LAST_WEEK, STEPS

DEMO = os.getenv("PORTAL_DEMO") == "on"  # allows the clock to be moved, for trying things out
DEFAULTS = {"timezone": "America/New_York", "help": "your mentor", "donorbase_url": "", "donorbase_password": "", "repo_link": "", "clock_minutes": "0",
            **{f"{k}_{w}": "" for w in range(1, LAST_WEEK + 1) for k in ("start", "end", "olympus")}}
new_id = lambda: secrets.token_hex(8)


def settings():
    return DEFAULTS | {r["name"]: r["value"] for r in db.query("select * from settings")}


def save_settings(values):
    with db.transaction() as run:
        for name, value in values.items():
            run("insert into settings (name, value) values (?, ?) on conflict (name) do update set value = excluded.value", (name, value))


def now():
    at = datetime.now(timezone.utc)
    return at + timedelta(minutes=int(settings()["clock_minutes"])) if DEMO else at


def text(at):
    return at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def parse(stamp):
    return datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc)


def log(who, what, run=None):
    (run or db.query)("insert into log (id, at, who, what) values (?, ?, ?, ?)", (new_id(), text(now()), who, what))


class Calendar:
    """One learner's own dates. A later deadline also moves the start of their next week, because that week opens with answers."""

    def __init__(self, s, extra=None):
        self.zone, self.starts, self.ends = ZoneInfo(s["timezone"]), {}, {}
        for w in range(1, LAST_WEEK + 1):
            if not (s[f"start_{w}"] and s[f"end_{w}"]):
                break
            start = datetime.combine(date.fromisoformat(s[f"start_{w}"]), time(9), self.zone)
            if w > 1:
                start = max(start, datetime.combine(self.ends[w - 1].date() + timedelta(days=1), time(9), self.zone))
            self.starts[w] = start
            self.ends[w] = datetime.combine(date.fromisoformat(s[f"end_{w}"]) + timedelta(days=(extra or {}).get(w, 0)), time(23, 59), self.zone)

    def week(self, at):
        """The latest week that has started, or 0."""
        return max((w for w, start in self.starts.items() if start <= at), default=0)

    def due(self, item, change=None, done=None):
        """When this item reaches this learner, or None if only a person can send it. done is {event: when}."""
        change = change or {}
        if item.when is None or change.get("held") or item.week not in self.starts:
            return None
        moved = parse(change["send_at"]) if change.get("send_at") else None
        if item.when == "end":
            return max(filter(None, (self.ends[item.week], moved)))
        day, early = item.when
        start = self.starts[item.week]
        at = max(start, moved) if moved else start + timedelta(days=day - 1)
        if early and done and early in done:
            at = min(at, max(start, parse(done[early])))
        return at

    def allowed(self, item, at):
        """Could a message to the whole class go to this learner now without giving something away?"""
        if item.week not in self.starts or item.when is None:
            return False
        return (self.ends if item.when == "end" else self.starts)[item.week] <= at


def _load(run, person_id=None):
    only, p = (" and id = ?", (person_id,)) if person_id else ("", ())
    mine = " where person_id = ?" if person_id else ""
    people = run("select * from people where role = 'learner' and active = 1 and joined_at is not null" + only + " order by name", p)
    extra, done, sent = {}, {}, {}
    for r in run("select * from extra_time" + mine, p):
        extra.setdefault(r["person_id"], {})[r["week"]] = r["days"]
    for r in run("select * from events" + mine, p):
        done.setdefault(r["person_id"], {})[r["name"]] = r["at"]
    for r in run("select person_id, item from deliveries" + mine, p):
        sent.setdefault(r["person_id"], set()).add(r["item"])
    return people, extra, done, sent


def send(run, person_id, key, how, at):
    run("insert into deliveries (person_id, item, sent_at, how) values (?, ?, ?, ?) on conflict (person_id, item) do nothing", (person_id, key, text(at), how))
    return run.count


def deliver(person_id=None):
    """Send everything that is due, to everyone or to one learner. Returns how many were sent."""
    s, at, count = settings(), now(), 0
    with db.transaction() as run:
        people, extra, done, sent = _load(run, person_id)
        changes = {r["item"]: r for r in run("select * from changes")}
        for p in people:
            cal = Calendar(s, extra.get(p["id"]))
            for item in ITEMS:
                if item.key not in sent.get(p["id"], ()):
                    due = cal.due(item, changes.get(item.key), done.get(p["id"]))
                    if due and due <= at:
                        count += send(run, p["id"], item.key, "timeline", at)
    return count


def reach(key):
    """Who a class-wide send would go to now: (ready, not yet, already have it)."""
    s, at, item = settings(), now(), BY_KEY[key]
    with db.transaction() as run:
        people, extra, _, sent = _load(run)
    ready, wait, have = [], [], []
    for p in people:
        (have if key in sent.get(p["id"], ()) else ready if Calendar(s, extra.get(p["id"])).allowed(item, at) else wait).append(p)
    return ready, wait, have


def calendar(person_id=None):
    rows = db.query("select week, days from extra_time where person_id = ?", (person_id,)) if person_id else []
    return Calendar(settings(), {r["week"]: r["days"] for r in rows})


def happened(person_id, name):
    """Note that a learner did something, then send whatever was waiting for it."""
    db.query("insert into events (person_id, name, at) values (?, ?, ?) on conflict (person_id, name) do nothing", (person_id, name, text(now())))
    return deliver(person_id)


def events(person_id):
    return {r["name"]: r["at"] for r in db.query("select name, at from events where person_id = ?", (person_id,))}


def when_words(item):
    if item.when is None:
        return "By hand, to one learner"
    if item.when == "end":
        return "After each learner's deadline"
    day, early = item.when
    return ("Start of the week" if day == 1 else f"Day {day}, 9 am") + (f", or {STEPS[early]}" if early else "")


def backup():
    return json.dumps({t: db.query(f"select * from {t}") for t in db.TABLES}, ensure_ascii=False)


def restore(saved):
    """Replace everything with a backup."""
    data = json.loads(saved)
    with db.transaction() as run:
        for t in db.TABLES:
            run(f"delete from {t}")
            for row in data[t]:
                run(f"insert into {t} ({', '.join(row)}) values ({', '.join('?' * len(row))})", row.values())
