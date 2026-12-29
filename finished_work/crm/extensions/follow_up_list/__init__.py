"""The follow-up list: pages and buttons. Version 1.2: our finished version, course team only.

Your work goes in three files: rules.py (who is on the list), letters.py (what the AI is told) and checks.py (what stops a letter).
"""
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app import db
from app.editing import form
from app.web import me, pages
from adoption import log

from . import checks, claude, letters, rules, store

TITLE = "Follow-up list"
A_WEEK = 10  # donors each person can follow up in a week
REASONS = {"not thanked", "payment failed", "second gift", "usual date passed"}
STEPS = {"letter": "Letter", "call": "Personal call", "check-in": "Personal check-in"}
router = APIRouter()
setup = store.setup
HOME = "/x/follow_up_list/"


def the_list():
    """Runs your rules. Returns (records, items, problems); a problem is something the page can't show."""
    records = store.records()
    items = rules.follow_ups(records, db.TODAY)
    donors = {d["id"]: d for d in records["donors"]}
    staff = {s["id"] for s in records["staff"] if s["active"]}
    good, problems = [], []
    for n, item in enumerate(items, 1):
        wrong = [k for k in ("donor_id", "reason", "next_step", "owner_id", "why") if k not in item]
        if wrong:
            problems.append(f"Row {n} has no {', '.join(wrong)}")
        elif item["donor_id"] not in donors:
            problems.append(f"Row {n} has an unknown donor: {item['donor_id']}")
        elif item["reason"] not in REASONS or item["next_step"] not in STEPS:
            problems.append(f"Row {n} has an unknown reason or next step: {item['reason']}, {item['next_step']}")
        elif item["owner_id"] is not None and item["owner_id"] not in staff:
            problems.append(f"Row {n} has an owner who isn't current staff: {item['owner_id']}")
        else:
            d = donors[item["donor_id"]]
            good.append({**item, "name": f"{d['first_name']} {d['last_name']}"})
    return records, good, problems


@router.get("/")
def page(request: Request):
    log.add(me(request), "opened list")
    _, items, problems = the_list()
    names = {s["id"]: s["name"] for s in db.staff()}
    open_letters = store.open_letters()
    groups = {}
    for item in items:
        item["letter"] = open_letters.get(item["donor_id"])
        groups.setdefault(item["owner_id"], []).append(item)
    groups = [(names.get(owner, "Nobody"), rows[:A_WEEK], rows[A_WEEK:]) for owner, rows in
              sorted(groups.items(), key=lambda g: (g[0] is None, names.get(g[0], "")))]
    return pages.TemplateResponse(request, "follow_up_list/templates/list.html", {
        "groups": groups, "total": len(items), "problems": problems, "steps": STEPS, "home": HOME})


@router.get("/letters")
def all_letters(request: Request):
    return pages.TemplateResponse(request, "follow_up_list/templates/letters.html", {"rows": store.letters(), "home": HOME})


def show(request, letter, problems=(), text=None, status=200):
    return pages.TemplateResponse(request, "follow_up_list/templates/letter.html", {
        "letter": {**letter, "text": letter["text"] if text is None else text}, "d": db.donor(letter["donor_id"]),
        "problems": problems, "home": HOME}, status_code=status)


def letter_or_404(letter_id):
    found = store.letter(letter_id)
    if not found:
        raise HTTPException(404, "No letter with that ID")
    return found


def write(donor_id, item, facts):
    """Asks for a letter. If your before_approval() finds a problem, asks once more and says what was wrong.

    Returns (text, why the first letter was stopped). A person still reads whatever comes back.
    """
    system, message = letters.instructions(facts)
    text = claude.write(system, message, facts)
    if text.startswith("[SAMPLE DRAFT"):
        return text, None
    problems = checks.before_approval(db.donor(donor_id), {
        "text": text, "reason": item["reason"], "facts": facts, "gift_ids": item.get("gift_ids") or [], "status": "draft"})
    if not problems:
        return text, None
    reasons = "\n".join(f"- {p}" for p in problems)
    again = f"{message}\n\nAn earlier letter was stopped for these reasons. Write a new one that fixes them:\n{reasons}"
    return claude.write(system, again, facts), "; ".join(problems)


@router.post("/draft/{donor_id}")
def draft(request: Request, donor_id: str):
    records, items, _ = the_list()
    item = next((i for i in items if i["donor_id"] == donor_id), None)
    if not item or item["next_step"] != "letter":
        raise HTTPException(400, "This donor isn't on the list for a letter")
    already = store.open_letters().get(donor_id)
    if already:
        return RedirectResponse(f"{HOME}letters/{already['id']}", 303)
    donor = next(d for d in records["donors"] if d["id"] == donor_id)
    facts = letters.facts_for(donor, item, records)
    try:
        text, second_try = write(donor_id, item, facts)
    except claude.Failed as e:
        return pages.TemplateResponse(request, "follow_up_list/templates/failed.html", {"why": str(e), "home": HOME}, status_code=502)
    return RedirectResponse(f"{HOME}letters/{store.add(item, text, facts, me(request), second_try)}", 303)


@router.post("/phoned/{donor_id}")
def phoned(request: Request, donor_id: str):
    """Version 1.2, for Grace: a call is often better than a letter, and the page should say so."""
    _, items, _ = the_list()
    item = next((i for i in items if i["donor_id"] == donor_id), None)
    if item and item["next_step"] == "letter":  # a second quick click finds nobody, and changes nothing
        letter = store.open_letters().get(donor_id)
        store.phoned(item, letter, me(request))
        log.add(me(request), "phoned", letter and letter["id"])
    return RedirectResponse(HOME, 303)


@router.get("/letters/{letter_id}")
def one_letter(request: Request, letter_id: str):
    letter = letter_or_404(letter_id)
    log.add(me(request), "opened letter", letter_id)
    return show(request, letter)


@router.post("/letters/{letter_id}/save")
async def save(request: Request, letter_id: str):
    letter, text = letter_or_404(letter_id), (await form(request)).get("text", "")
    if letter["status"] not in ("draft", "approved"):
        return show(request, letter, ["This letter is closed, so it can't be changed."], status=400)
    if not text:
        return show(request, letter, ["The letter is empty."], text, 400)
    store.change(letter_id, me(request), status="draft", text=text[:6000])  # a changed letter needs approving again
    if text.split() != letter["text"].split():
        log.add(me(request), "edited", letter_id)
    return RedirectResponse(f"{HOME}letters/{letter_id}", 303)


def opinion(given):
    """Returns ({rating, feedback}, problem). Both are optional, so staff never have to stop for them."""
    rating = given.get("rating", "")
    if rating not in ("", "1", "2", "3", "4", "5"):
        return {}, "Choose a rating from 1 to 5, or leave it empty."
    return {"rating": int(rating) if rating else None, "feedback": given.get("feedback", "")[:1000] or None}, None


@router.post("/letters/{letter_id}/approve")
async def approve(request: Request, letter_id: str):
    letter, (said, wrong) = letter_or_404(letter_id), opinion(await form(request))
    if wrong:
        return show(request, letter, [wrong], status=400)
    problems = ["Only a draft can be approved."] if letter["status"] != "draft" else \
        checks.before_approval(db.donor(letter["donor_id"]), letter)
    if problems:
        return show(request, letter, problems, status=400)
    store.change(letter_id, me(request), status="approved", **said)
    log.add(me(request), "approved", letter_id)
    return RedirectResponse(f"{HOME}letters/{letter_id}", 303)


@router.post("/letters/{letter_id}/reject")
async def reject(request: Request, letter_id: str):
    letter, given = letter_or_404(letter_id), await form(request)
    why, (said, wrong) = given.get("why", ""), opinion(given)
    if wrong:
        return show(request, letter, [wrong], status=400)
    if letter["status"] not in ("draft", "approved") or not why:
        return show(request, letter, ["Say why you are rejecting it." if not why else "This letter is already closed."], status=400)
    store.change(letter_id, me(request), status="rejected", rejected_why=why[:500], **{k: v for k, v in said.items() if v})
    log.add(me(request), "rejected", letter_id)
    return RedirectResponse(HOME + "letters", 303)


@router.post("/letters/{letter_id}/sent")
async def sent(request: Request, letter_id: str):
    letter, how = letter_or_404(letter_id), (await form(request)).get("how", "")
    if how not in ("email", "post"):
        raise HTTPException(400, "Say how it was sent")
    problems = ["Only an approved letter can be marked as sent."] if letter["status"] != "approved" else \
        checks.before_sending(db.donor(letter["donor_id"]), letter, how)
    if problems:
        return show(request, letter, problems, status=400)
    store.mark_sent(letter, how, me(request))
    log.add(me(request), "sent", letter_id)
    return RedirectResponse(HOME + "letters", 303)
