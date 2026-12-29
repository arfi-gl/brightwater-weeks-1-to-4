"""The forms and buttons for changing records. Switched on by DONORBASE_EDITING=on."""
from datetime import date
from urllib.parse import parse_qs, quote

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app import db, edit
from app.web import me, pages

router = APIRouter()
FUNDS, CHANNELS = ["general", "sponsorship", "capital"], ["online", "check", "wire", "event"]
KINDS = ["call", "meeting", "email", "letter", "attempt"]
STAGES = ["identified", "cultivating", "asked", "verbal_yes"]


async def form(request):
    return {k: v[0].strip() for k, v in parse_qs((await request.body()).decode("utf-8", "replace"), keep_blank_values=True).items()}


def options(values):
    label = pages.env.filters["label"]
    return [(v, label(v)) for v in values]


def team():
    return [(s["id"], s["name"]) for s in db.staff() if s["active"]]


def field(name, label, kind="text", value="", choices=None, required=True):
    return dict(name=name, label=label, kind=kind, value="" if value is None else value, choices=choices, required=required)


def check(fields, given):
    """Returns (values, problem). Unknown fields are ignored; choices must be on the list."""
    values = {}
    for f in fields:
        v = given.get(f["name"], "")
        if f["kind"] == "check":
            values[f["name"]] = 1 if v else 0
            continue
        if not v:
            if f["required"]:
                return None, f"{f['label']} is missing."
            values[f["name"]] = None
            continue
        if f["choices"] is not None and v not in [c[0] for c in f["choices"]]:
            return None, f"{f['label']} isn't one of the choices."
        if f["kind"] == "date":
            try:
                v = date.fromisoformat(v).isoformat()
            except ValueError:
                return None, f"{f['label']} isn't a date."
            if v > db.TODAY and f["name"] != "due_date":
                return None, f"{f['label']} is after today, {pages.env.filters['day'](db.TODAY)}."
        if f["kind"] == "money":
            try:
                v = round(float(v.replace("$", "").replace(",", "")) * 100)
            except (ValueError, OverflowError):
                return None, f"{f['label']} isn't an amount."
            if not 0 < v < 1_000_000_000:
                return None, f"{f['label']} must be more than zero."
        values[f["name"]] = v[:2000] if isinstance(v, str) else v
    return values, None


def show(request, title, fields, back, problem=None, given=None):
    for f in fields:
        if given is not None:
            f["value"] = bool(given.get(f["name"])) if f["kind"] == "check" else given.get(f["name"], "")
    return pages.TemplateResponse(request, "form.html", dict(title=title, fields=fields, back=back, problem=problem),
                                  status_code=400 if problem else 200)


def donor_or_404(donor_id):
    d = db.donor(donor_id)
    if not d:
        raise HTTPException(404, "No donor with that ID")
    return d


async def handle(request, title, fields, back, save):
    if request.method == "GET":
        return show(request, title, fields, back)
    given = await form(request)
    values, problem = check(fields, given)
    if problem:
        return show(request, title, fields, back, problem, given)
    where = save(values)
    return RedirectResponse(where or back, 303)


def donor_fields(d):
    return [field("first_name", "First name", value=d.get("first_name"), required=False),
            field("last_name", "Last name", value=d.get("last_name"), required=False),
            field("org_name", "Organisation", value=d.get("org_name"), required=False),
            field("email", "Email", value=d.get("email"), required=False),
            field("city", "City", value=d.get("city"), required=False),
            field("state", "State", value=d.get("state"), required=False),
            field("care_level", "Care level", "choice", d.get("care_level", "standard"), options(["standard", "close", "personal"])),
            field("owner", "Looked after by", "choice", d.get("owner_id"), team(), required=False),
            field("do_not_contact", "Do not contact", "check", d.get("do_not_contact")),
            field("email_opt_out", "Email opt-out", "check", d.get("email_opt_out"))]


@router.api_route("/donors/new", methods=["GET", "POST"])
async def new_donor(request: Request):
    fields = [field("donor_type", "Type", "choice", "individual",
                    options(["individual", "foundation", "church", "corporate", "daf"])), *donor_fields({})]

    def save(v):
        owner = v.pop("owner")
        row = dict(country="US", portfolio_owner=None, source=None, is_sponsor=0, first_gift_date=None, created_at=db.TODAY, **v)
        with db.transaction() as run:
            new = edit.add("donors", row, me(request), run)
            if owner:
                edit.set_owner(new, owner, me(request), run)
        return f"/donors/{new}"
    if request.method == "POST":
        given = await form(request)
        if not (given.get("last_name") or given.get("org_name")):
            return show(request, "Add donor", fields, "/donors", "Give a last name or an organisation.", given)
    return await handle(request, "Add donor", fields, "/donors", save)


@router.api_route("/donors/{donor_id}/edit", methods=["GET", "POST"])
async def edit_donor(request: Request, donor_id: str):
    d = donor_or_404(donor_id)

    def save(v):
        owner = v.pop("owner")
        with db.transaction() as run:
            edit.update("donors", donor_id, v, me(request), run)
            edit.set_owner(donor_id, owner, me(request), run)
    return await handle(request, f"Edit {d['name']}", donor_fields(d), f"/donors/{donor_id}", save)


@router.api_route("/donors/{donor_id}/contact", methods=["GET", "POST"])
async def log_contact(request: Request, donor_id: str):
    d = donor_or_404(donor_id)
    fields = [field("contact_type", "Type", "choice", "call", options(KINDS)), field("contact_date", "Date", "date", db.TODAY),
              field("staff_id", "Who", "choice", me(request), team()), field("notes", "Notes", "long", required=False)]
    return await handle(request, f"Log a contact with {d['name']}", fields, f"/donors/{donor_id}",
                        lambda v: edit.add("contacts", dict(donor_id=donor_id, campaign=None, **v), me(request)) and None)


def gift_fields(g):
    return [field("amount", "Amount in dollars", "money", f"{g['amount'] / 100:.2f}" if g else ""),
            field("gift_date", "Date", "date", g["gift_date"] if g else db.TODAY),
            field("fund", "Fund", "choice", g["fund"] if g else "general", options(FUNDS)),
            field("channel", "How it was given", "choice", g["channel"] if g else "online",
                  options(CHANNELS + (["daf"] if g and g["channel"] == "daf" else []))),
            field("status", "Status", "choice", g["status"] if g else "posted", options(["posted", "failed", "refunded"])),
            field("thank_you_sent_on", "Thank-you sent on", "date", g["thank_you_sent_on"] if g else "", required=False),
            field("notes", "Notes", "long", g["notes"] if g else "", required=False)]


@router.api_route("/donors/{donor_id}/gift", methods=["GET", "POST"])
async def add_gift(request: Request, donor_id: str):
    d = donor_or_404(donor_id)

    def save(v):
        with db.transaction() as run:
            edit.add("gifts", dict(donor_id=donor_id, recurring_plan_id=None, daf_advisor_id=None,
                                   is_capital=int(v["fund"] == "capital"), **v), me(request), run)
            if not d["first_gift_date"] and v["status"] == "posted":
                edit.update("donors", donor_id, {"first_gift_date": v["gift_date"]}, me(request), run)
    return await handle(request, f"Add a gift from {d['name']}", gift_fields(None), f"/donors/{donor_id}", save)


@router.api_route("/gifts/{gift_id}/edit", methods=["GET", "POST"])
async def edit_gift(request: Request, gift_id: str):
    found = db.query("select * from gifts where id = ?", (gift_id,))
    if not found:
        raise HTTPException(404, "No gift with that ID")
    back = f"/donors/{found[0]['donor_id']}"
    return await handle(request, "Edit gift", gift_fields(found[0]), back,
                        lambda v: edit.update("gifts", gift_id, {**v, "is_capital": int(v["fund"] == "capital")}, me(request)))


@router.api_route("/donors/{donor_id}/task", methods=["GET", "POST"])
async def add_task(request: Request, donor_id: str):
    d = donor_or_404(donor_id)
    fields = [field("description", "Task"), field("due_date", "Due", "date", db.TODAY),
              field("staff_id", "Assigned to", "choice", me(request), team())]
    return await handle(request, f"Add a task for {d['name']}", fields, f"/donors/{donor_id}",
                        lambda v: edit.add("tasks", dict(donor_id=donor_id, status="open", **v), me(request)) and None)


@router.post("/tasks/{task_id}/done")
def task_done(request: Request, task_id: str):
    edit.update("tasks", task_id, {"status": "done"}, me(request))
    return RedirectResponse("/tasks", 303)


@router.post("/pipeline/{ask_id}")
async def move_ask(request: Request, ask_id: str):
    stage = (await form(request)).get("stage")
    if stage not in STAGES:
        raise HTTPException(400, "Unknown stage")
    edit.update("planned_asks", ask_id, {"stage": stage}, me(request))
    return RedirectResponse("/pipeline", 303)


@router.post("/delete/{table}/{row_id}")
def delete(request: Request, table: str, row_id: str):
    if table not in edit.TABLES:
        raise HTTPException(404)
    try:
        edit.remove(table, row_id, me(request))
    except ValueError as e:
        return RedirectResponse(f"/history?problem={quote(str(e))}", 303)
    return RedirectResponse("/history", 303)


@router.get("/history")
def history(request: Request, problem: str = ""):
    return pages.TemplateResponse(request, "history.html", {"rows": edit.history(), "problem": problem[:200]})


@router.post("/history/{change_id}/undo")
def undo(request: Request, change_id: str):
    try:
        edit.undo(change_id, me(request))
    except (ValueError, LookupError) as e:
        return RedirectResponse(f"/history?problem={quote(str(e))}", 303)
    return RedirectResponse("/history", 303)


@router.get("/due")
def due(request: Request, staff: str = ""):
    return pages.TemplateResponse(request, "due.html", {"groups": db.due(staff), "staff": staff, "team": team()})


@router.post("/me")
async def choose_me(request: Request):
    given = await form(request)
    who = given.get("staff_id", "")
    back = given.get("back", "/")
    response = RedirectResponse(back if back.startswith("/") and not back.startswith(("//", "/\\")) else "/", 303)
    if who in [t[0] for t in team()]:
        response.set_cookie("staff", who, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 90)
    return response
