"""The "Who's using it" page. Supplied, so you shouldn't need to change it. Your sums go in adoption.py."""
import csv
import json
from datetime import date
from pathlib import Path

from fastapi import APIRouter, Request

from app import db
from app.web import pages

from . import adoption, log

TITLE = "Who's using it"
router = APIRouter()
setup = log.setup
TOTALS = ("opened", "written", "sent", "rejected", "waiting", "edited_share", "rejected_share", "average_rating", "rated", "thanked_in_two_weeks")
PERSON = ("name", "days_active", "decided", "sent", "edited", "rejected", "average_rating", "last_decided")


def _read(name):
    with open(Path(__file__).parent / name, encoding="utf-8", newline="") as f:
        return [{k: v or None for k, v in row.items()} for row in csv.DictReader(f)]


def trial():
    """The two weeks in January. Returns (events, letters)."""
    letters = [{**x, "rating": int(x["rating"]) if x["rating"] else None, "edited": x["edited"] == "yes"} for x in _read("trial_letters.csv")]
    return _read("trial_events.csv"), letters


def crm():
    """The same, from this CRM's own log and letters."""
    events = log.every()
    edited = {e["letter_id"] for e in events if e["what"] == "edited"}
    decided = {e["letter_id"]: e["at"] for e in events if e["what"] in ("approved", "rejected")}  # the last one counts
    gifts = {g["id"]: g["gift_date"] for g in db.query("select id, gift_date from gifts")}
    rows = db.query("select l.*, s.name as staff from follow_up_letters l left join staff s on s.id = l.changed_by order by l.written_at")
    return events, [dict(
        id=x["id"], reason=x["reason"], staff=x["staff"], waiting_since=min((gifts[g] for g in json.loads(x["gift_ids"]) if g in gifts), default=None),
        written_at=x["written_at"][:19].replace("T", " "), status=x["status"], decided_at=None if x["status"] == "draft" else decided.get(x["id"]) or x["changed_at"][:19].replace("T", " "),
        edited=x["id"] in edited, rating=x.get("rating"), feedback=x.get("feedback"), rejected_why=x["rejected_why"], sent_on=x["sent_on"]) for x in rows]


def by_week(events, letters):
    """Runs is_using() for each person and each week. Returns (weeks, {name: [True, False, None]})."""
    week = lambda stamp: date.fromisoformat(stamp[:10]).isocalendar()[:2]
    weeks = sorted({week(e["at"]) for e in events})
    names = sorted({e["staff"] for e in events})
    using = {n: [adoption.is_using([e for e in events if e["staff"] == n and week(e["at"]) == w],
                                   [x for x in letters if x["staff"] == n and x["decided_at"] and week(x["decided_at"]) == w]) for w in weeks] for n in names}
    return [date.fromisocalendar(*w, 1).isoformat() for w in weeks], using


@router.get("/")
def page(request: Request, source: str = "trial"):
    events, letters = crm() if source == "crm" else trial()
    found = adoption.adoption(events, letters) or {}
    totals, people = found.get("totals") or {}, found.get("people") or []
    weeks, using = by_week(events, letters)
    return pages.TemplateResponse(request, "adoption/templates/page.html", {
        "source": source, "t": {k: totals.get(k) for k in TOTALS}, "people": [{**{k: p.get(k) for k in PERSON}, "more": p} for p in people],
        "extra": list(dict.fromkeys(k for p in people for k in p if k not in PERSON)), "weeks": weeks, "using": using,
        "said": [x for x in letters if x["feedback"] or x["rejected_why"]]})
