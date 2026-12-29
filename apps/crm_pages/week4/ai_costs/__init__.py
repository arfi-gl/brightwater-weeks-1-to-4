"""The AI costs page. Supplied, so you shouldn't need to change it. Your sums go in costs.py."""
import csv
from pathlib import Path

from fastapi import APIRouter, Request

from app import db
from app.web import pages
from follow_up_list import calls as log

from . import costs
from .prices import CHECKED, PRICES

TITLE = "AI costs"
router = APIRouter()
setup = log.setup
KEYS = ("cost_per_sent_letter", "minutes_by_hand", "minutes_with_page", "hours_saved_a_month", "ai_cost_a_month")


def timings():
    with open(Path(__file__).parent / "timings.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@router.get("/")
def page(request: Request):
    calls, letters = log.every(), db.query("select id, donor_id, reason, status, written_at, sent_on from follow_up_letters")
    found = costs.summary(calls, letters, timings(), PRICES, costs.LETTERS_A_MONTH) or {}
    models = {}
    for c in calls:
        row = models.setdefault(c["model"], dict(calls=0, tokens=0, seconds=0, cost=0))
        cost = costs.call_cost(c, PRICES)
        row["calls"] += 1
        row["tokens"] += c["input_tokens"] + c["output_tokens"]
        row["seconds"] += c["seconds"]
        row["cost"] = None if cost is None or row["cost"] is None else row["cost"] + cost
    statuses = {}
    for x in letters:
        statuses[x["status"]] = statuses.get(x["status"], 0) + 1
    return pages.TemplateResponse(request, "ai_costs/templates/page.html", {
        "s": {k: found.get(k) for k in KEYS}, "models": models, "statuses": statuses, "a_month": costs.LETTERS_A_MONTH,
        "left_out": costs.LEAVE_OUT, "checked": CHECKED})
