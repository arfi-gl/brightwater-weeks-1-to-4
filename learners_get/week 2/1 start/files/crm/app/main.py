"""DonorBase: Brightwater's CRM. View-only unless DONORBASE_EDITING=on. Run with ./run.sh"""
import hashlib
import hmac
import os
from pathlib import Path
from urllib.parse import parse_qs, urlencode

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app import charts, db, extensions, setup
from app.web import change, day, dollars, money, pages

PASSWORD = os.environ.get("DONORBASE_PASSWORD")
if not PASSWORD:
    raise RuntimeError("Set DONORBASE_PASSWORD before starting DonorBase")
SESSION = hmac.new(PASSWORD.encode(), b"donorbase-session", hashlib.sha256).hexdigest()
COOKIE = "donorbase"
HERE = Path(__file__).resolve().parent

app = FastAPI(title="DonorBase", docs_url=None, redoc_url=None, openapi_url=None)
setup.prepare()
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

@app.middleware("http")
async def require_login(request: Request, call_next):
    path = request.url.path
    is_open = path in ("/login", "/health") or path.startswith("/static/")
    if not is_open and not hmac.compare_digest(request.cookies.get(COOKIE, "").encode(), SESSION.encode()):
        return RedirectResponse("/login", 303)
    response = await call_next(request)
    if not path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store"
    response.headers["X-Robots-Tag"] = "noindex"
    return response


@app.get("/health")
def health():
    return {"ok": True, "donors": db.query("select count(*) n from donors")[0]["n"]}


@app.get("/login")
def login_page(request: Request):
    return pages.TemplateResponse(request, "login.html", {"error": False})


@app.post("/login")
async def login(request: Request):
    form = parse_qs((await request.body()).decode("utf-8", "replace"))
    given = form.get("password", [""])[0]
    if not hmac.compare_digest(given.encode(), PASSWORD.encode()):
        return pages.TemplateResponse(request, "login.html", {"error": True}, status_code=401)
    response = RedirectResponse("/", 303)
    https = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie(COOKIE, SESSION, httponly=True, samesite="lax", secure=https, max_age=60 * 60 * 24 * 7)
    return response


@app.post("/logout")
def logout():
    response = RedirectResponse("/login", 303)
    response.delete_cookie(COOKIE)
    return response


@app.get("/")
def home(request: Request):
    h = db.home()
    return pages.TemplateResponse(request, "home.html", {
        "h": h, "up": change(h["received"], h["before"]), "up_donors": change(h["gave"], h["gave_before"]),
        "money_chart": charts.columns(h["money"], "Money received by month"),
        "new_chart": charts.lines(h["new_donors"], "New donors by month", "new donors"),
        "source_chart": charts.bars(h["sources"], "How donors found us")})


if db.EDITING:  # before /donors/{donor_id}, so that /donors/new is found
    from app import editing
    app.include_router(editing.router)
    pages.env.globals["extensions"] = extensions.load(app, pages)
    # online without a database, a restart loses every change
    pages.env.globals["temporary"] = bool(os.getenv("RENDER")) and not db.URL


@app.get("/donors")
def donor_list(request: Request, q: str = "", owner: str = "", kind: str = "", flag: str = "",
               sort: str = "name", page: int = 1):
    q = q.strip()
    filters = dict(q=q, owner=owner, kind=kind, flag=flag, sort=sort)
    result = db.donors(**filters, page=page)

    def link(n):
        return "/donors?" + urlencode({k: v for k, v in {**filters, "page": n}.items() if v})
    return pages.TemplateResponse(request, "donors.html", {**result, "f": filters, "staff": db.staff(), "link": link})


@app.get("/donors/{donor_id}")
def donor_page(request: Request, donor_id: str):
    d = db.donor(donor_id)
    if not d:
        raise HTTPException(404, "No donor with that ID")
    label = pages.env.filters["label"]
    gifts = [(g["gift_date"], f"{day(g['gift_date'])}: {money(g['amount'])}") for g in d["gift_rows"] if g["status"] == "posted"]
    contacts = [(c["contact_date"], f"{day(c['contact_date'])}: {label(c['contact_type'])}") for c in d["contact_rows"]]
    return pages.TemplateResponse(request, "donor.html", {"d": d, "bond": db.relationship(d["contact_rows"], d["tasks"]), "giving": db.giving(d["gift_rows"]),
                                                          "timeline": charts.timeline(gifts, contacts)})


@app.get("/pipeline")
def pipeline(request: Request):
    return pages.TemplateResponse(request, "pipeline.html", {"stages": db.pipeline()})


@app.get("/tasks")
def tasks(request: Request, show: str = "open"):
    show = "done" if show == "done" else "open"
    return pages.TemplateResponse(request, "tasks.html", {"rows": db.tasks(show), "show": show})


@app.get("/team")
def team(request: Request):
    staff = db.staff()
    owners = sorted(((s["name"], s["donors"]) for s in staff if s["donors"]), key=lambda r: -r[1])
    return pages.TemplateResponse(request, "team.html", {
        "staff": staff, "owner_chart": charts.bars(owners, "Donors each person looks after"),
        "money_chart": charts.bars(db.team_money(), "Received this year from those donors", dollars)})
