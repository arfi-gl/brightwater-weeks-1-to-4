"""What every page shares: templates, number and date formats, and who is using the CRM."""
from datetime import date
from pathlib import Path

from fastapi.templating import Jinja2Templates
from jinja2 import ChoiceLoader, FileSystemLoader

from app import db
from app.extensions import FOLDER

HERE = Path(__file__).resolve().parent
pages = Jinja2Templates(directory=HERE / "templates")
pages.env.loader = ChoiceLoader([FileSystemLoader(HERE / "templates"), FileSystemLoader(FOLDER)])

LABELS = {"daf": "Donor-advised fund", "mass_email": "Mass email", "verbal_yes": "Verbal yes"}


def money(cents):
    return f"${cents / 100:,.2f}"


def dollars(cents):
    return f"${cents / 100:,.0f}"


def change(now, before):
    return round((now - before) / before * 100) if before else None


def initials(name):
    words = name.split()
    return (words[0][0] + (words[-1][0] if len(words) > 1 else "")).upper()


def day(iso):
    if not iso:
        return "–"
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b %Y}"


pages.env.filters.update(money=money, dollars=dollars, day=day, initials=initials, hue=lambda name: sum(map(ord, name)) % 6,
                         label=lambda v: LABELS.get(v, str(v or "–").replace("_", " ").capitalize()))


def me(request):
    """The member of staff chosen at the top of the page. Everyone shares one password, so this is a label, not a login."""
    who = request.cookies.get("staff", "")
    return who if who in {s["id"] for s in db.staff() if s["active"]} else "s_ben"


pages.env.globals.update(editing=db.EDITING, me=me, current_staff=lambda: [s for s in db.staff() if s["active"]], temporary=False, extensions=[],
                         staff_names=lambda: {s["id"]: s["name"] for s in db.staff()})
