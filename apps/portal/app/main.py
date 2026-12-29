"""The portal's pages. Learners see their own week. The course team sees the class."""
import csv
import io
import re
import threading
import time
from contextlib import asynccontextmanager
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from zoneinfo import ZoneInfo

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import content, course, db, luke, people, work
from .people import Problem
from .story import AUTO_TICKS, BY_KEY, CHARACTERS, HAND_IN, ITEMS, LAST_WEEK, LINKS, NOTES, ORDER, WEEK_LINKS

HERE = Path(__file__).resolve().parent
NAME = "Client Desk"
stop = threading.Event()


def keep_delivering():
    while not stop.wait(60):
        try:
            course.deliver()
        except Exception as e:  # keep trying: a database that is asleep comes back
            print("DELIVERY FAILED", type(e).__name__)


@asynccontextmanager
async def lifespan(_):
    db.setup()
    stop.clear()
    threading.Thread(target=keep_delivering, daemon=True).start()
    yield
    stop.set()


app = FastAPI(title=NAME, docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
pages = Jinja2Templates(directory=HERE / "templates")


@app.middleware("http")
async def safe(request, call_next):
    if request.method == "POST":
        origin = request.headers.get("origin")
        if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none") or (origin and urlsplit(origin).netloc != request.headers.get("host")):
            return Response("This request came from another site.", 403)
        if int(request.headers.get("content-length") or 0) > 1_000_000:
            return Response("That's too big.", 413)
    r = await call_next(request)
    r.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin",
                      "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"})
    if not request.url.path.startswith("/static"):
        r.headers["Cache-Control"] = "no-store"
    return r


# ---------- who is asking ----------
class SignIn(Exception):
    pass


@app.exception_handler(SignIn)
def to_sign_in(request, _):
    return RedirectResponse("/signin", 303)


@app.exception_handler(HTTPException)
def not_here(request, e):
    who = people.signed_in(request.cookies.get("portal"))
    return show(request, "message.html", who, status=e.status_code, title="You can't open that" if e.status_code in (403, 404) else "That didn't work",
                words=e.detail if e.status_code not in (404, 405) else "It may not have arrived yet, or the link is wrong.")


def anyone(request: Request):
    me = people.signed_in(request.cookies.get("portal"))
    if not me:
        raise SignIn()
    return me


def learner(request: Request, me=Depends(anyone)):
    """The learner whose pages these are. A member of the course team can look at one, but not change anything."""
    if me["role"] == "learner":
        course.deliver(me["id"])
        return me
    if not me["viewing"] or request.method == "POST":
        raise HTTPException(403, "You're looking at a learner's pages, so you can't change anything." if me["viewing"] else "That page is for learners.")
    return {**mine(me, me["viewing"]), "viewer": me["name"]}


def team(me=Depends(anyone)):
    if me["role"] == "learner":
        raise HTTPException(404)
    return me


def admin(me=Depends(team)):
    if me["role"] != "admin":
        raise HTTPException(403, "Only an admin can do that.")
    return me


def mine(me, person_id):
    """A learner this member of the team may see: a mentor's own, or anyone for an admin."""
    p = db.one("select * from people where id = ? and role = 'learner'", (person_id,))
    if not p or (me["role"] != "admin" and p["mentor_id"] != me["id"]):
        raise HTTPException(404)
    return p


# ---------- helpers ----------
def local(at, zone, short=False):
    """Written out by hand, because Windows and Linux spell these formats differently."""
    at = (course.parse(at) if isinstance(at, str) else at).astimezone(ZoneInfo(zone))
    clock = f"{at.hour % 12 or 12}:{at.minute:02} {'am' if at.hour < 12 else 'pm'}"
    return f"{at.day} {at:%b}, {clock}" if short else f"{at:%A} {at.day} {at:%B}, {clock}"


def show(request, page, who=None, status=200, **values):
    s = course.settings()
    said = unquote(request.cookies.get("said", ""))
    unread = 0
    if who and who["role"] == "learner":
        unread = db.one("select count(*) as n from deliveries where person_id = ? and read_at is null", (who["id"],))["n"]
    r = pages.TemplateResponse(request, page, dict(NAME=NAME, who=who, s=s, unread=unread, said=said, local=lambda at, short=False: local(at, s["timezone"], short), **values), status_code=status)
    if said:
        r.delete_cookie("said")
    return r


def go(where, said=""):
    r = RedirectResponse(where, 303)
    if said:
        r.set_cookie("said", quote(said), max_age=30, httponly=True, samesite="lax")
    return r


def with_session(request, token, where="/"):
    r = RedirectResponse(where, 303)
    secure = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    r.set_cookie("portal", token, max_age=people.SESSION_DAYS * 86400, httponly=True, samesite="lax", secure=secure)
    return r


def has(p, key):
    if not db.one("select 1 as x from deliveries where person_id = ? and item = ?", (p["id"], key)):
        raise HTTPException(404)


# ---------- signing in ----------
@app.get("/health")
def health():
    db.query("select 1 as x")
    return {"ok": True}


@app.get("/")
def start(me=Depends(anyone)):
    return go("/week" if me["role"] == "learner" else "/team")


@app.get("/signin")
def sign_in_page(request: Request):
    return go("/") if people.signed_in(request.cookies.get("portal")) else show(request, "sign_in.html")


@app.post("/signin")
def sign_in(request: Request, email: str = Form(""), password: str = Form("")):
    try:
        return with_session(request, people.sign_in(email, password))
    except Problem as e:
        return show(request, "sign_in.html", status=403, problem=str(e), email=email)


@app.post("/signout")
def sign_out(me=Depends(anyone)):
    db.query("delete from sessions where token = ?", (me["session"],))
    r = go("/signin")
    r.delete_cookie("portal")
    return r


@app.get("/join/{token}")
def join_page(request: Request, token: str):
    p = people.invited(token)
    return show(request, "join.html", person=p, shortest=people.SHORTEST) if p else show(
        request, "message.html", status=404, title="This link doesn't work", words="It has been used or has run out. Ask your mentor for a new one, or sign in if you've already chosen a password.")


@app.post("/join/{token}")
def join(request: Request, token: str, password: str = Form("")):
    try:
        r = with_session(request, people.join(token, password))
    except Problem as e:
        p = people.invited(token)
        return show(request, "join.html", status=400, person=p, shortest=people.SHORTEST, problem=str(e)) if p else show(request, "message.html", status=404, title="This link doesn't work", words=str(e))
    return r


# ---------- learners ----------
@app.get("/week")
def week_page(request: Request, p=Depends(learner)):
    cal, at = course.calendar(p["id"]), course.now()
    w = cal.week(at)
    if not w:
        return show(request, "week.html", p, week=0, starts=cal.starts.get(1))
    did = course.events(p["id"])
    auto = {step for name, step in AUTO_TICKS.items() if name in did}
    title, steps = content.steps(w)
    rows = [dict(n=n, time=t, what=what, auto=(w, n) in auto, done=(w, n) in auto or f"tick_{w}_{n}" in did) for n, t, what in steps]
    return show(request, "week.html", p, week=w, title=title, steps=rows, end=cal.ends[w], over=cal.ends[w] < at, day=(at.astimezone(cal.zone).date() - cal.starts[w].date()).days + 1,
                next=next((r["n"] for r in rows if not r["done"]), 0), offer=w == 2 and "letters_work" not in did, last=w == LAST_WEEK)


@app.post("/tick/{week}/{step}")
def tick(week: int, step: int, done: str = Form(""), p=Depends(learner)):
    if not 1 <= week <= LAST_WEEK or not any(n == step for n, _, _ in content.steps(week)[1]):
        raise HTTPException(404)
    if done:
        course.happened(p["id"], f"tick_{week}_{step}")
    else:
        db.query("delete from events where person_id = ? and name = ?", (p["id"], f"tick_{week}_{step}"))
    return go("/week")


@app.post("/letters-work")
def letters_work(p=Depends(learner)):
    if course.calendar(p["id"]).week(course.now()) < 2:
        raise HTTPException(404)
    return go("/inbox" if course.happened(p["id"], "letters_work") else "/week", "Thanks for telling us.")


def inbox(p):
    out = []
    for d in db.query("select * from deliveries where person_id = ?", (p["id"],)):
        for n in range(len(BY_KEY[d["item"]].mails) if d["item"] in BY_KEY else 1):
            who, when, subject = content.subject(d["item"], n, p["complaint"])
            out.append(dict(key=d["item"], n=n, who=who.split(",")[0], date=when, subject=subject, unread=not d["read_at"], order=(d["sent_at"], ORDER.get(d["item"], 99), -n)))
    return sorted(out, key=lambda m: m["order"], reverse=True)


def open_mail(request, p, key, n, status=200, problem="", draft=None):
    m = content.mail(key, n, p["complaint"], course.settings())
    week = next((w for w, (_, to, _, _) in NOTES.items() if to == key and n == 0), 0)
    return show(request, "inbox.html", p, status=status, mails=inbox(p), open=dict(m, key=key, n=n), files=content.files(key), problem=problem,
                reply=dict(week=week, to=NOTES[week][0], most=NOTES[week][2], hint=NOTES[week][3], **work.note(p["id"], week)) if week else None, draft=draft)


@app.get("/inbox")
def inbox_page(request: Request, p=Depends(learner)):
    return show(request, "inbox.html", p, mails=inbox(p), open=None)


@app.get("/inbox/{key}/{n}")
def mail_page(request: Request, key: str, n: int, p=Depends(learner)):
    has(p, key)
    if n < 0 or n >= (len(BY_KEY[key].mails) if key in BY_KEY else 1):
        raise HTTPException(404)
    if "viewer" not in p:
        db.query("update deliveries set read_at = ? where person_id = ? and item = ? and read_at is null", (course.text(course.now()), p["id"], key))
    return open_mail(request, p, key, n)


@app.post("/note/{week}")
def save_note(request: Request, week: int, body: str = Form(""), action: str = Form("draft"), p=Depends(learner)):
    if week not in NOTES:
        raise HTTPException(404)
    who, key, _, _ = NOTES[week]
    has(p, key)
    try:
        work.save_note(p["id"], week, body, action == "send")
    except Problem as e:
        return open_mail(request, p, key, 0, 400, str(e), body)
    return go(f"/inbox/{key}/0", f"Sent to {who}. It will go in your zip." if action == "send" else "Draft saved.")


def call_page(request, p, status=200, problem="", draft="", once=None):
    started = course.calendar(p["id"]).week(course.now()) > 0
    return show(request, "calls.html", p, status=status, chat=luke.chat, turns=luke.turns(p["id"]), over=luke.finished(p["id"]), fewest=luke.FEWEST, started=started, problem=problem, draft=draft, once=once)


@app.get("/calls")
def calls(request: Request, p=Depends(learner)):
    return call_page(request, p)


@app.post("/calls/ask")
def ask(request: Request, question: str = Form(""), p=Depends(learner)):
    if not course.calendar(p["id"]).week(course.now()):
        raise HTTPException(404)
    try:
        once = luke.ask(p["id"], question)
    except luke.chat.Unavailable as e:
        return call_page(request, p, 503, str(e), question)
    return call_page(request, p, once=once) if once else go("/calls#end")


@app.post("/calls/finish")
def finish(p=Depends(learner)):
    if not luke.finish(p["id"]):
        return go("/calls", f"Ask Luke at least {luke.FEWEST} questions first.")
    return go("/inbox", "Call finished. You have a new email.")


@app.get("/files")
def files_page(request: Request, p=Depends(learner)):
    weeks = {}
    for key in sorted((d["item"] for d in db.query("select item from deliveries where person_id = ?", (p["id"],)) if d["item"] in BY_KEY), key=ORDER.get):
        weeks.setdefault(BY_KEY[key].week, []).extend((key, n, title, page) for n, (title, _, page) in enumerate(content.files(key)))
    return show(request, "files.html", p, weeks=sorted(weeks.items(), reverse=True))


def open_file(request, who, key, n, **more):
    found = content.files(key)
    if not 0 <= n < len(found):
        raise HTTPException(404)
    title, path, page = found[n]
    if not page:
        return FileResponse(content.ROOT / path, filename=Path(path).name)
    return show(request, "document.html", who, title=title, html=content.html(content.relink(content.read(path), BY_KEY[key].week)), **more)


@app.get("/files/{key}/{n}")
def file(request: Request, key: str, n: int, p=Depends(learner)):
    has(p, key)
    return open_file(request, p, key, n)


def started(p, week):
    if not 1 <= week <= max(1, course.calendar(p["id"]).week(course.now())):
        raise HTTPException(404)


@app.get("/hand-in")
def hand_in_now(p=Depends(learner)):
    return go(f"/hand-in/{max(1, course.calendar(p['id']).week(course.now()))}")


def hand_in(request, p, week, status=200, problem="", given=None):
    cal, held = course.calendar(p["id"]), work.ready(p, week)
    sent = work.note(p["id"], week)["sent"]
    return show(request, "hand_in.html", p, status=status, week=week, weeks=range(1, max(1, cal.week(course.now())) + 1), end=cal.ends.get(week), held=held[0], wanted=held[1], links={n: LINKS[n] for n in WEEK_LINKS[week]},
                values={**p, **(given or {})}, advice=work.note_advice(week, sent) if sent else [], problem=problem, made=course.events(p["id"]).get(f"zip_{week}"), secret=work.SECRET, olympus=course.settings()[f"olympus_{week}"])


@app.get("/hand-in/{week}")
def hand_in_page(request: Request, week: int, p=Depends(learner)):
    started(p, week)
    return hand_in(request, p, week)


@app.post("/links/{week}")
async def links(request: Request, week: int, p=Depends(learner)):
    started(p, week)
    given = {k: str(v) for k, v in (await request.form()).items() if k in WEEK_LINKS[week]}
    try:
        saved = work.save_links(p["id"], given)
    except Problem as e:
        return hand_in(request, p, week, 400, str(e), given)
    new = sum(course.happened(p["id"], {"tool_url": "tool_link", "crm_url": "crm_link"}[n]) for n in saved if n != "repo_url")
    return go(f"/hand-in/{week}", "Saved. You have a new email." if new else "Saved.")


@app.get("/hand-in/{week}/pack")
def pack(week: int, p=Depends(learner)):
    started(p, week)
    return JSONResponse(work.pack(p, week))


@app.post("/hand-in/{week}/made")
def made(week: int, p=Depends(learner)):
    started(p, week)
    course.happened(p["id"], f"zip_{week}")
    return {"ok": True}


# ---------- the course team ----------
def my_class(me):
    where, params = ("", ()) if me["role"] == "admin" else (" and p.mentor_id = ?", (me["id"],))
    return db.query("select p.*, m.name as mentor from people p left join people m on m.id = p.mentor_id where p.role = 'learner'" + where + " order by p.active desc, p.name", params)


@app.get("/team")
def learners(request: Request, me=Depends(team), checked=None, pasted=""):
    db.query("update sessions set viewing = null where token = ?", (me["session"],))
    s, at, extra = course.settings(), course.now(), {}
    for r in db.query("select * from extra_time where days > 0"):
        extra.setdefault(r["person_id"], {})[r["week"]] = r["days"]
    rows = my_class(me)
    for p in rows:
        p["week"], p["extra"] = course.Calendar(s, extra.get(p["id"])).week(at), extra.get(p["id"], {})
    staff = db.query("select * from people where role <> 'learner' order by active desc, role, name") if me["role"] == "admin" else []
    return show(request, "team_learners.html", me, rows=rows, staff=staff, waiting=sum(not p["joined_at"] and p["active"] for p in rows), checked=checked, pasted=pasted, ready=bool(s["start_1"]))


@app.post("/team/check")
async def check_class(request: Request, me=Depends(admin)):
    form = await request.form()
    upload = form.get("file")
    pasted = str(form.get("pasted") or "")
    if getattr(upload, "filename", ""):
        try:
            pasted = (await upload.read()).decode("utf-8-sig")
        except UnicodeDecodeError:
            return go("/team", "That file isn't a CSV. In your spreadsheet, choose Save as, then CSV UTF-8. Or copy the cells and paste them.")
    return learners(request, me, checked=people.read_class(pasted), pasted=pasted)


@app.post("/team/add-class")
def add_class(pasted: str = Form(""), me=Depends(admin)):
    rows, _ = people.read_class(pasted)
    with db.transaction() as run:
        for r in rows:
            people.add(r["email"], r["name"], "learner", r["mentor_id"], me["name"], run)
    return go("/team", f"{len(rows)} learners added. Now make their sign-in links.")


@app.post("/team/add-staff")
def add_staff(name: str = Form(""), email: str = Form(""), role: str = Form("mentor"), me=Depends(admin)):
    try:
        people.add(email, name, "admin" if role == "admin" else "mentor", None, me["name"])
    except Problem as e:
        return go("/team", str(e))
    return go("/team", f"{name} added. Make a sign-in link for them below.")


def link_for(request, person_id, by):
    return str(request.base_url) + "join/" + people.invite(person_id, by)


@app.post("/team/links")
def all_links(request: Request, me=Depends(team)):
    out = io.StringIO()
    rows = csv.writer(out)
    rows.writerow(["name", "email", "link"])
    for p in my_class(me):
        if p["active"] and not p["joined_at"]:
            name = "'" + p["name"] if p["name"][0] in "=+-@" else p["name"]  # stops a spreadsheet reading a name as a formula
            rows.writerow([name, p["email"], link_for(request, p["id"], me["name"])])
    return Response("\ufeff" + out.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": 'attachment; filename="sign_in_links.csv"'})


@app.post("/team/staff/{person_id}/{action}")
def staff_action(request: Request, person_id: str, action: str, me=Depends(admin)):
    p = db.one("select * from people where id = ? and role <> 'learner'", (person_id,))
    if not p:
        raise HTTPException(404)
    if action == "link" and p["active"]:
        return show(request, "link.html", me, person=p, link=link_for(request, p["id"], me["name"]), days=people.INVITE_DAYS)
    if p["id"] == me["id"]:
        return go("/team", "You can't close your own account.")
    if action == "close":
        people.close(p["id"], me["name"])
        return go("/team", f"{p['name']} can't sign in any more.")
    raise HTTPException(404)


@app.get("/team/learner/{person_id}")
def one_learner(request: Request, person_id: str, me=Depends(team)):
    p = mine(me, person_id)
    cal, at = course.calendar(p["id"]), course.now()
    sent = {d["item"]: d for d in db.query("select * from deliveries where person_id = ?", (p["id"],))}
    changes = {c["item"]: c for c in db.query("select * from changes")}
    did = course.events(p["id"])
    items = [dict(item=i, words=course.when_words(i), sent=sent.get(i.key), due=cal.due(i, changes.get(i.key), did), early=not cal.allowed(i, at)) for i in ITEMS]
    notes = db.query("select * from notes where person_id = ? order by week, sent_at", (p["id"],))
    for n in notes:
        n["late"] = n["week"] in cal.ends and course.parse(n["sent_at"]) > cal.ends[n["week"]]
    return show(request, "team_learner.html", me, p=p, items=items, cal=cal, notes=notes, transcript=luke.transcript(p), over=luke.finished(p["id"]), did=did, LINKS=LINKS,
                extra={r["week"]: r["days"] for r in db.query("select * from extra_time where person_id = ?", (p["id"],))}, mentors=db.query("select id, name from people where role <> 'learner' and active = 1 order by name"))


@app.post("/team/learner/{person_id}/{action}")
def learner_action(request: Request, person_id: str, action: str, week: int = Form(0), days: int = Form(0), mentor: str = Form(""), item: str = Form(""), sure: str = Form(""), me=Depends(team)):
    p = mine(me, person_id)
    back, by = f"/team/learner/{p['id']}", me["name"]
    if action == "time":
        if week not in range(1, LAST_WEEK + 1) or not 0 <= days <= 60:
            return go(back, "Choose between 0 and 60 days.")
        with db.transaction() as run:
            run("insert into extra_time (person_id, week, days) values (?, ?, ?) on conflict (person_id, week) do update set days = excluded.days", (p["id"], week, days))
            course.log(by, f"Set {p['name']}'s extra time for Week {week} to {days} days", run)
        had = db.one("select 1 as x from deliveries where person_id = ? and item = ?", (p["id"], f"w{week}_end"))
        return go(back, "Saved." + (f" They already have the Week {week} summary, which can't be taken back." if had and days else ""))
    if action == "link" and p["active"]:
        return show(request, "link.html", me, person=p, link=link_for(request, p["id"], by), days=people.INVITE_DAYS)
    if action == "view":
        db.query("update sessions set viewing = ? where token = ?", (p["id"], me["session"]))
        return go("/week")
    if action == "send" and item in BY_KEY:
        if not p["joined_at"]:
            return go(back, "They haven't joined yet. They'll receive everything that's due when they do.")
        with db.transaction() as run:
            if course.send(run, p["id"], item, f"by hand, {by}", course.now()):
                course.log(by, f"Sent '{BY_KEY[item].title}' to {p['name']}", run)
        return go(back, "Sent.")
    if action == "reopen":
        return go(back, "Their call is open again." if luke.reopen(p, by) else "They've used all their questions, so the call can't be opened again.")
    if me["role"] == "admin" and action == "mentor":
        if mentor and not db.one("select 1 as x from people where id = ? and role <> 'learner'", (mentor,)):
            raise HTTPException(404)
        db.query("update people set mentor_id = ? where id = ?", (mentor or None, p["id"]))
        return go(back, "Saved.")
    if me["role"] == "admin" and action in ("close", "open"):
        if action == "close":
            people.close(p["id"], by)
        else:
            db.query("update people set active = 1 where id = ?", (p["id"],))
            course.log(by, f"Opened {p['name']}'s account again")
        return go(back, "They can't sign in any more. Their work is kept." if action == "close" else "They can sign in again.")
    if me["role"] == "admin" and action == "delete":
        if sure.strip() != p["name"]:
            return go(back, "Nothing was deleted. Type their name exactly to confirm.")
        people.delete(p["id"], by)
        return go("/team", "Deleted, with everything they wrote.")
    raise HTTPException(404)


@app.get("/team/timeline")
def timeline(request: Request, me=Depends(team)):
    changes = {c["item"]: c for c in db.query("select * from changes")}
    sent = {r["item"]: r for r in db.query("select item, count(*) as n, max(sent_at) as last, sum(case when read_at is null then 0 else 1 end) as opened from deliveries group by item")}
    cal, weeks = course.calendar(), {}
    for i in ITEMS:
        ready, wait, have = course.reach(i.key) if i.when else ([], [], [])
        weeks.setdefault(i.week, []).append(dict(item=i, words=course.when_words(i), change=changes.get(i.key), sent=sent.get(i.key), due=cal.due(i, changes.get(i.key)), ready=len(ready), wait=len(wait)))
    custom = db.query("select * from custom order by at desc")
    return show(request, "team_timeline.html", me, weeks=weeks, custom=custom, sent=sent, cal=cal, characters=CHARACTERS, mentors=db.query("select id, name from people where role <> 'learner' and active = 1 order by name"),
                people=[p for p in my_class(me) if p["joined_at"] and p["active"]], demo=course.DEMO, now=course.now())


@app.post("/team/timeline/{key}/{action}")
def change_item(key: str, action: str, on: str = Form(""), me=Depends(admin)):
    if key not in BY_KEY or BY_KEY[key].when is None:
        raise HTTPException(404)
    title, by = BY_KEY[key].title, me["name"]
    if action == "send":
        ready, wait, _ = course.reach(key)
        with db.transaction() as run:
            n = sum(course.send(run, p["id"], key, f"by hand, {by}", course.now()) for p in ready)
            course.log(by, f"Sent '{title}' to {n} learners", run)
        return go("/team/timeline", f"Sent to {n} learner{'s' if n != 1 else ''}." + (f" Learners who haven't reached this point yet: {len(wait)}. Theirs will wait." if wait else ""))
    with db.transaction() as run:
        run("insert into changes (item) values (?) on conflict (item) do nothing", (key,))
        if action in ("hold", "release"):
            run("update changes set held = ? where item = ?", (int(action == "hold"), key))
            course.log(by, f"{'Held back' if action == 'hold' else 'Put back on the timeline:'} '{title}'", run)
        elif action == "move":
            try:
                at = course.text(course.datetime.combine(date.fromisoformat(on), course.time(9), ZoneInfo(course.settings()["timezone"]))) if on else None
            except ValueError:
                return go("/team/timeline", "Choose a date.")
            run("update changes set send_at = ? where item = ?", (at, key))
            course.log(by, f"Moved '{title}' to {on or 'its usual time'}", run)
        else:
            raise HTTPException(404)
    return go("/team/timeline", "Saved.")


@app.get("/team/preview/{key}")
def preview(request: Request, key: str, me=Depends(team)):
    if key not in BY_KEY:
        raise HTTPException(404)
    s = course.settings()
    return show(request, "team_preview.html", me, item=BY_KEY[key], mails=[content.mail(key, n, "kenneth_sterling", s) for n in range(len(BY_KEY[key].mails))], files=content.files(key))


@app.get("/team/preview/{key}/{n}")
def preview_file(request: Request, key: str, n: int, me=Depends(team)):
    if key not in BY_KEY:
        raise HTTPException(404)
    return open_file(request, me, key, n)


@app.post("/team/message")
def message(who: str = Form(""), dated: str = Form(""), subject: str = Form(""), body: str = Form(""), to: str = Form(""), me=Depends(admin)):
    if who not in CHARACTERS or not subject.strip() or not body.strip() or len(body) > 20_000:
        return go("/team/timeline", "Not sent. A message needs a sender, a subject and some words.")
    group = [p for p in my_class(me) if p["joined_at"] and p["active"] and (to == "all" or to in (p["id"], f"mentor:{p['mentor_id']}"))]
    if not group:
        return go("/team/timeline", "Not sent. Nobody in that group has joined yet.")
    c, at = course.new_id(), course.now()
    with db.transaction() as run:
        run("insert into custom (id, who, dated, subject, body, at) values (?, ?, ?, ?, ?, ?)", (c, who, dated.strip()[:60], subject.strip()[:120], body.replace("\r\n", "\n"), course.text(at)))
        for p in group:
            course.send(run, p["id"], f"custom_{c}", f"by hand, {me['name']}", at)
        course.log(me["name"], f"Sent a message from {who} to {len(group)} learners: {subject.strip()[:80]}", run)
    return go("/team/timeline", f"Sent to {len(group)} learner{'s' if len(group) != 1 else ''}.")


@app.get("/team/progress")
def progress(request: Request, week: int = 0, me=Depends(team)):
    s, at = course.settings(), course.now()
    now_week = course.Calendar(s).week(at)
    w = week if 1 <= week <= LAST_WEEK else max(1, now_week)
    group = [p for p in my_class(me) if p["active"]]
    ids, joined = {p["id"] for p in group}, [p for p in group if p["joined_at"]]
    did, read, last = {}, set(), {}
    see = lambda who, stamp: last.__setitem__(who, max(last.get(who, ""), stamp or ""))
    for e in db.query("select * from events"):
        did.setdefault(e["name"], set()).add(e["person_id"])
        see(e["person_id"], e["at"])
    for d in db.query("select * from deliveries where read_at is not null"):
        read.add((d["person_id"], d["item"]))
        see(d["person_id"], d["read_at"])
    for r in db.query("select person_id, max(at) as at from turns group by person_id") + db.query("select person_id, max(sent_at) as at from notes group by person_id"):
        see(r["person_id"], r["at"])
    noted = {r["person_id"] for r in db.query("select distinct person_id from notes where week = ?", (w,))}
    opened = lambda key: {i for i, k in read if k == key}
    rows = [("Opened the first email", opened(f"w{w}_start"))]
    rows += {1: [("Finished the interview", did.get("interview", set())), ("Added their tool's link", did.get("tool_link", set())), ("Opened Luke's midweek email", opened("w1_friday"))],
             2: [("Added their CRM's link", did.get("crm_link", set())), ("Said their letters work", did.get("letters_work", set())), ("Opened Grace's email about Linda", opened("w2_linda"))],
             3: [("Opened Howard's second email", opened("w3_howard"))], 4: [("Opened what staff said", opened("w4_staff"))]}[w]
    rows += [(f"Sent the note to {NOTES[w][0]}", noted), ("Made their zip", did.get(f"zip_{w}", set()))]
    rows = [(what, len(who & ids), [p for p in joined if p["id"] not in who]) for what, who in rows]
    old, needs = course.text(at - timedelta(days=2)), []
    for p in group:
        if not p["joined_at"]:
            needs.append((p, "hasn't joined yet"))
        elif now_week and max(last.get(p["id"], ""), p["joined_at"]) < old and at < course.calendar(p["id"]).ends[now_week]:
            needs.append((p, "hasn't done anything here for two days"))
    return show(request, "team_progress.html", me, week=w, rows=rows, joined=len(joined), needs=needs, weeks=range(1, LAST_WEEK + 1))


@app.get("/team/settings")
def settings_page(request: Request, me=Depends(admin), problem="", given=None):
    return show(request, "team_settings.html", me, values=given or course.settings(), problem=problem, weeks=range(1, LAST_WEEK + 1), log=db.query("select * from log order by at desc, id limit 100"), status=400 if problem else 200)


@app.post("/team/settings")
async def save_settings(request: Request, me=Depends(admin)):
    form = {k: str(v).strip() for k, v in (await request.form()).items() if k in course.DEFAULTS and k != "clock_minutes"}
    try:
        new = course.settings() | form
        ZoneInfo(new["timezone"])
        before = None
        for w in range(1, LAST_WEEK + 1):
            a, b = new[f"start_{w}"], new[f"end_{w}"]
            if not a and not b:
                before = date.max
                continue
            if not (a and b):
                raise Problem(f"Week {w} needs both a start and a deadline.")
            a, b = date.fromisoformat(a), date.fromisoformat(b)
            if b < a or (before and a <= before):
                raise Problem(f"Week {w}'s dates are out of order. Each week starts after the one before it ends.")
            before = b
        for k in form:
            if (k.startswith("olympus") or k in ("repo_link", "donorbase_url")) and form[k] and not re.match(r"https?://\S+$", form[k]):
                raise Problem("Links start with https://")
    except Problem as e:
        return settings_page(request, me, str(e), new)
    except (ValueError, KeyError, OSError):
        return settings_page(request, me, "Check the dates, and the time zone. A time zone looks like America/New_York.", new)
    course.save_settings(form)
    course.log(me["name"], "Changed the course settings")
    return go("/team/settings", "Saved.")


@app.post("/team/clock")
def clock(hours: int = Form(0), me=Depends(admin)):
    if not course.DEMO:
        raise HTTPException(404)
    minutes = int(course.settings()["clock_minutes"]) + hours * 60 if 0 < hours <= 24 * 40 else 0
    course.save_settings({"clock_minutes": str(minutes)})
    n = course.deliver()
    return go("/team/timeline", f"The clock now says {local(course.now(), course.settings()['timezone'])}. {n} sent.")
