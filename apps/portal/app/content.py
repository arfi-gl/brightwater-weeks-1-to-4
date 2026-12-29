"""Turns the week folders' documents into emails and pages."""
import re
from functools import lru_cache
from html import escape
from pathlib import Path

import markdown

from . import db
from .story import BY_KEY, ITEMS

ROOT = Path(__file__).resolve().parent.parent / "content"
SUMMARY_DATES = {1: "Monday 7 December 2026", 2: "Monday 14 December 2026", 3: "Monday 21 December 2026", 4: "Monday 25 January 2027"}
STAFF = {"who": "Grace, Carla and Ben", "date": "Thursday 21 January 2027", "subject": "How we got on with it"}


def html(text, email=False):
    text = re.sub(r"<([^@\s<>]+@[^@\s<>]+)>", r"&lt;\1&gt;", text)  # made-up people: their addresses must not be links
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"] + ["nl2br"] * email)


@lru_cache(maxsize=None)
def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def relink(text, week):
    """Links between a week's documents point at files in a repo. Point them at the portal's own pages."""
    where = {}
    for item in ITEMS:
        if item.week == week:
            where |= {Path(p).name: f"/inbox/{item.key}/{n}" for n, p in enumerate(item.mails)}
            where |= {Path(p).name: f"/files/{item.key}/{n}" for n, p in enumerate(item.files.values())}
    return re.sub(r"\[([^\]]+)\]\((?!https?:|#)([^)]+)\)", lambda m: f"[{m[1]}]({where[Path(m[2]).name]})" if Path(m[2]).name in where else m[1], text)


def subject(key, n=0, complaint=None):
    """(who, story date, subject) for the inbox list."""
    m = mail(key, n, complaint, {})
    return m["who"], m["date"], m["subject"]


def mail(key, n, complaint, settings):
    if key.startswith("custom_"):
        c = db.one("select * from custom where id = ?", (key[7:],))
        return dict(who=c["who"], date=c["dated"], subject=c["subject"], task="", html="".join(f"<p>{escape(p).replace(chr(10), '<br>')}</p>" for p in re.split(r"\n\s*\n", c["body"].strip())))
    item = BY_KEY[key]
    text = read(item.mails[n].format(complaint=complaint))
    head = dict(re.findall(r"^\*\*(From|Date|Subject):\*\* (.+)$", text.split("\n\n", 1)[0], re.M))
    if "From" in head:
        text = text.split("\n\n", 1)[1]
        who, when, title = re.sub(r"\s*<.*", "", head["From"]), head.get("Date", SUMMARY_DATES[item.week]), head["Subject"]
    else:
        who, when, title = STAFF.values()
        text = re.sub(r"^\*\*[^*]+\*\* ", "", text)
    body, _, task = text.partition("\n---\n\n**Your task")
    if key == "w1_tool":
        repo, crm = settings.get("repo_link"), settings.get("donorbase_url")
        body = body.replace("{{REPO}}", f"Make your own private copy of [this repo]({repo})." if repo else "Unzip `starting_repo.zip`, attached below, and save it to a new **private** repo on GitHub.")
        body = body.replace("{{DONORBASE}}", f"- **Link:** <{crm}>\n- **Password:** {settings.get('donorbase_password')}" if crm else "Your mentor will send you the link and password.")
    fill = lambda t: relink(t.replace("{{WEEK}}", str(item.week)), item.week)
    return dict(who=who, date=when, subject=title.replace("{{WEEK}}", str(item.week)), html=html(fill(body), True), task=html(fill("**Your task" + task)) if task else "")


def files(key):
    """[(title, path, opens as a page)]"""
    return [(t, p, p.endswith(".md")) for t, p in BY_KEY[key].files.items()] if key in BY_KEY else []


@lru_cache(maxsize=None)
def steps(week):
    """[(number, time, what)] from the table in the week guide, and the guide's title."""
    guide = read(next(p for i in ITEMS for p in i.files.values() if p.endswith("week_guide.md") and i.week == week))
    table = guide.split("## What to do")[1].split("\n## ")[0]
    rows = re.findall(r"^\| (\d+) \| ([^|]+) \| (.+) \|$", table, re.M)
    return re.sub(r"^# ", "", guide.split("\n")[0]), [(int(n), t.strip(), html(relink(w, week)).removeprefix("<p>").removesuffix("</p>")) for n, t, w in rows]
