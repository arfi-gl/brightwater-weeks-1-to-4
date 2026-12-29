"""Notes to the client, links, and what goes in the hand-in zip."""
import re

from . import db, luke
from .course import new_id, now, text
from .people import Problem
from .story import HAND_IN, LINKS, NOTES, WEEK_LINKS

SECRET = r"sk-ant-\w|postgres(?:ql)?://[^\s:]+:[^\s@]+@"  # the same pattern is used in the browser, see hand_in.html


def note(person_id, week):
    """What was last sent, and the draft if there is one."""
    sent = db.one("select body, sent_at from notes where person_id = ? and week = ? order by sent_at desc, id desc limit 1", (person_id, week))
    draft = db.one("select body from drafts where person_id = ? and week = ?", (person_id, week))
    return dict(sent=sent and sent["body"], sent_at=sent and sent["sent_at"], draft=draft["body"] if draft else sent["body"] if sent else "")


def save_note(person_id, week, body, send):
    body = body.replace("\r\n", "\n").strip()
    if len(body) > 20_000:
        raise Problem("That's far too long for a note.")
    if re.search(SECRET, body):
        raise Problem("There's a key or a database password in your note. Take it out, and tell your mentor so it can be replaced.")
    if send and not body:
        raise Problem("Write your note first.")
    with db.transaction() as run:
        run("insert into drafts (person_id, week, body) values (?, ?, ?) on conflict (person_id, week) do update set body = excluded.body", (person_id, week, body))
        if send:
            run("insert into notes (id, person_id, week, body, sent_at) values (?, ?, ?, ?, ?)", (new_id(), person_id, week, body, text(now())))


def note_advice(week, body):
    """Things worth checking in a note that has been sent. None of them stops a learner."""
    who, _, most, _ = NOTES[week]
    words, out = len(body.split()), []
    if not 100 <= words <= most:
        out.append(f"Your note is {words} words. Aim for 100 to {most}.")
    if week == 3:
        if not re.search(r"1,?500", body):
            out.append("Howard has set aside $1,500. Tell him how long before that pays for itself.")
        if not re.search(r"fixed|results|trial|pilot", body, re.I):
            out.append("Howard asked how to get from a trial to everyday use, and how to pay for the work.")
        if "400" not in body:
            out.append("Howard asked about 400 letters on day 4.")
    if week == 4 and "board" not in body.lower():
        out.append("Luke asked what he can tell the board.")
    return out


def save_links(person_id, given):
    clean = {}
    for name in LINKS:
        if name in given:
            link = given[name].strip()
            if link and not re.fullmatch(r"https://[\w.-]+\.[a-z]{2,}(?:/[^\s\"'<>]*)?", link, re.I) or len(link) > 300:
                raise Problem(f"{LINKS[name]}: paste the full link, starting with https://")
            if name == "repo_url" and link and "github.com/" not in link.lower():
                raise Problem("Your repo link should be on github.com.")
            if name != "repo_url" and "github.com/" in link.lower():
                raise Problem(f"{LINKS[name]}: that's a GitHub link. Paste the address where the site is running.")
            clean[name] = link or None
    if clean:
        db.query(f"update people set {', '.join(f'{n} = ?' for n in clean)} where id = ?", (*clean.values(), person_id))
    return [n for n, link in clean.items() if link]


def pack(person, week):
    """The parts of the zip that the portal holds. The learner's browser adds the files from their repo."""
    who, held, missing = NOTES[week][0], {}, []
    sent = note(person["id"], week)
    if sent["sent"]:
        held[f"note_to_{who.lower()}.md"] = f"# Note to {who}\n\nSent {sent['sent_at'].replace('T', ' ')} UTC\n\n{sent['sent']}\n"
    else:
        missing.append(f"Note to {who}")
    if week == 1:
        said = luke.transcript(person)
        held |= {"interview_with_luke.md": said} if said else {}
        missing += [] if said else ["Interview with Luke"]
    links = [f"- **{LINKS[n]}:** {person[n] or 'not given'}" for n in WEEK_LINKS[week]]
    slug = re.sub(r"[^a-z0-9]+", "_", person["name"].lower()).strip("_") or "learner"
    return dict(name=f"week0{week}_{slug}", files=held, missing=missing, start=f"# Week {week}: {person['name']}\n\nMade {text(now()).replace('T', ' ')} UTC\n\n" + "\n".join(links) + "\n")


def ready(person, week):
    """The parts the portal can already see, for the Hand in page: [(what, where, ready)]"""
    p, who = pack(person, week), NOTES[week][0]
    rows = [(f"Note to {who}", "Your reply to the email", f"Note to {who}" not in p["missing"])]
    if week == 1:
        rows.insert(0, ("Interview with Luke", "Saved from your call", "Interview with Luke" not in p["missing"]))
    return rows, HAND_IN[week]
