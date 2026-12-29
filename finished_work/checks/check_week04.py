# /// script
# requires-python = ">=3.13"
# dependencies = ["fastapi==0.167.0", "jinja2>=3.1,<4", "anthropic==1.17.0", "httpx==0.29.0"]
# ///
"""Check your Week 4 work. Your own records aren't touched.

    uv run checks/check_week04.py
"""
import os
import re
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CRM, WORK = ROOT / "crm", ROOT / "week04"
for name in ("DATABASE_URL", "ANTHROPIC_API_KEY", "DONORBASE_EXTENSIONS"):
    os.environ.pop(name, None)
os.environ.update(DONORBASE_PASSWORD="check", DONORBASE_EDITING="on", DONORBASE_LOCAL=str(Path(tempfile.mkdtemp()) / "check.sqlite"))
sys.dont_write_bytecode = True
sys.path[:0] = [str(CRM), str(CRM / "extensions")]


EVENTS = [dict(at=f"2027-02-0{day} 09:{minute:02}:00", staff=staff, what=what, letter_id=letter) for day, minute, staff, what, letter in [
    (1, 0, "Ann", "opened list", None), (1, 1, "Ann", "opened letter", "a1"), (1, 4, "Ann", "edited", "a1"), (1, 5, "Ann", "approved", "a1"),
    (1, 6, "Ann", "sent", "a1"), (1, 9, "Bob", "opened list", None), (2, 1, "Ann", "opened letter", "a2"), (2, 3, "Ann", "edited", "a2"),
    (2, 4, "Ann", "rejected", "a2"), (2, 5, "Ann", "opened letter", "a3"), (2, 8, "Ann", "approved", "a3"), (2, 9, "Ann", "sent", "a3"),
    (3, 1, "Cat", "opened letter", "c1"), (3, 5, "Cat", "approved", "c1"), (3, 6, "Cat", "sent", "c1"), (3, 7, "Cat", "opened letter", "c2"),
    (3, 9, "Cat", "approved", "c2"), (3, 10, "Cat", "opened letter", "c3"), (3, 11, "Cat", "edited", "c3")]]


def letter(i, staff, status, day, minute, reason="not thanked", since=None, edited=False, rating=None):
    decided = None if status == "draft" else f"2027-02-0{day} 09:{minute:02}:00"
    return dict(id=i, staff=staff, reason=reason, waiting_since=since, written_at=f"2027-02-0{day} 09:00:00", status=status, decided_at=decided,
                edited=edited, rating=rating, feedback=None, rejected_why="No" if status == "rejected" else None, sent_on=f"2027-02-0{day}" if status == "sent" else None)


LETTERS = [
    letter("a1", "Ann", "sent", 1, 5, since="2027-01-18", edited=True, rating=3),  # 14 days, so just in time
    letter("a2", "Ann", "rejected", 2, 4, since="2027-01-30", edited=True),
    letter("a3", "Ann", "sent", 2, 8, reason="payment failed", since="2026-12-20"),  # not a thank-you
    letter("c1", "Cat", "sent", 3, 5, since="2027-01-19", rating=5),  # 15 days, so too late
    letter("c2", "Cat", "approved", 3, 9, reason="payment failed", since="2027-02-01", rating=4),
    letter("c3", "Cat", "draft", 3, 10, since="2027-02-01", edited=True)]
TOTALS = {"opened": (3, "Bob only looked, but he opened it"), "written": (6, ""), "sent": (3, ""), "rejected": (1, ""), "waiting": (1, "Only a draft is still waiting"),
          "edited_share": (1 / 3, "One of the three letters sent was changed first. The other changed letters weren't sent"),
          "rejected_share": (1 / 5, "One of the five letters decided. A draft hasn't been decided"), "average_rating": (4, "Leave out letters nobody rated"),
          "rated": (3, ""), "thanked_in_two_weeks": (1 / 2, "Count only 'not thanked' letters that were sent. Day 14 is in time, day 15 isn't")}
PEOPLE = {"Ann": dict(days_active=2, decided=3, sent=2, edited=1, rejected=1, average_rating=3, last_decided="2027-02-02"),
          "Bob": dict(days_active=1, decided=0, sent=0, edited=0, rejected=0, average_rating=None, last_decided=None),
          "Cat": dict(days_active=1, decided=2, sent=1, edited=0, rejected=0, average_rating=4.5, last_decided="2027-02-03")}


def same(have, want):
    if isinstance(want, (int, float)):
        return isinstance(have, (int, float)) and abs(have - want) < 0.001
    return have == want


def check_sums(adoption, check):
    """Six made-up letters, with answers worked out by hand."""
    copy = lambda rows: [dict(r) for r in rows]
    found = adoption.adoption(copy(EVENTS), copy(LETTERS)) or {}
    totals = found.get("totals") or {}
    for key, (want, why) in TOTALS.items():
        have = totals.get(key)
        check(same(have, want), f"{key} is right", f"{key}: should be {round(want, 3)} for our six made-up letters. You have {have}. {why}".strip())
    people = {p.get("name"): p for p in found.get("people") or []}
    missing = [n for n in PEOPLE if n not in people]
    if check(not missing, "Everybody who opened the page has a row", f"No row for {', '.join(missing)}. Include people who opened the page and did nothing"):
        wrong = [f"{n}'s {k} should be {v}, not {people[n].get(k)}" for n, row in PEOPLE.items() for k, v in row.items() if not same(people[n].get(k), v)]
        check(not wrong, "Each person's figures are right", "; ".join(wrong[:3]))
    try:
        empty = (adoption.adoption([], []) or {}).get("totals", {})
        fine = empty.get("average_rating") is None and empty.get("edited_share") is None
    except ZeroDivisionError:
        fine = False
    check(fine, "It copes when nobody has used the page yet", "With no letters, adoption() should return None for averages and shares, not stop or show 0")


def check_using(adoption, check):
    busy = [dict(letter(f"b{n}", "Ann", "sent", n, 5, since="2027-01-25"), decided_at=f"2027-02-0{n} 09:05:00") for n in range(1, 6)]
    did = [dict(at=f"2027-02-0{n} 09:0{m}:00", staff="Ann", what=what, letter_id=f"b{n}") for n in range(1, 6)
           for m, what in ((1, "opened list"), (2, "opened letter"), (5, "approved"), (6, "sent"))]
    every_day, never = adoption.is_using(did, busy), adoption.is_using([], [])
    check(every_day is not None and never is not None, "Your definition of using it is in code", "is_using() doesn't return anything yet")
    if every_day is not None and never is not None:
        check(every_day and not never, "Your definition can tell busy from absent", f"is_using() gives {every_day} for someone who sends a letter every day, and {never} for someone who did nothing")


def check_funnel(check):
    """Runs their query on made-up events. One letter was opened twice."""
    import sqlite3
    query = re.sub(r"--[^\n]*", "", read("funnel.sql")).strip().rstrip(";")
    if not check(query, "Your query is written", "Write your query in week04/funnel.sql"):
        return
    con = sqlite3.connect(":memory:")
    con.execute("create table page_events (id text primary key, at text, staff_id text, what text, letter_id text)")
    again = [dict(at="2027-02-03 09:12:00", staff="Cat", what="opened letter", letter_id="c1")]
    con.executemany("insert into page_events values (?, ?, ?, ?, ?)", [(str(n), e["at"], e["staff"], e["what"], e["letter_id"]) for n, e in enumerate(EVENTS + again)])
    try:
        found = {row[0]: row[1] for row in con.execute(query).fetchall() if len(row) == 2}
    except (sqlite3.Error, sqlite3.Warning) as e:
        check(False, "", f"week04/funnel.sql stopped with an error: {e}")
        return
    want = {"opened letter": 6, "approved": 4, "sent": 3}
    check(found == want, "Your query counts how far letters get", f"week04/funnel.sql: for our made-up events it should return {want}. You have {found}. Does a letter opened twice count once?")


def check_log(check):
    """Uses their follow-up page the way staff would, on a throwaway copy of the records."""
    import warnings
    warnings.simplefilter("ignore")
    from app.main import app
    from fastapi.testclient import TestClient
    from app import db
    from follow_up_list import letters, rules, store
    web, home = TestClient(app, raise_server_exceptions=False), "/x/follow_up_list/"
    web.post("/login", data={"password": "check"})
    ready = web.get("/x/adoption/").status_code == 200 and web.get("/x/adoption/?source=crm").status_code == 200
    check(ready, "The Who's using it page opens", "The Who's using it page doesn't open. Start your CRM and read the error")
    check(web.get(home).status_code == 200, "The follow-up list opens", "The follow-up list stops with an error. Start your CRM, open it and read the message")
    records = store.records()
    donors = {d["id"]: d for d in records["donors"]}
    people = [i for i in rules.follow_ups(records, db.TODAY) if i["reason"] == "not thanked"][:2]
    if not check(len(people) == 2, "Your follow-up list still works", "Your follow-up list has nobody waiting for a thank-you, so the log can't be tried"):
        return

    def new(item):
        donor = donors[item["donor_id"]]
        gift = next(g for g in records["gifts"] if g["id"] == item["gift_ids"][0])
        text = f"Dear {donor['first_name']},\n\nThank you for your gift of ${gift['amount'] / 100:,.2f}. We are sorry this is late.\n\nBen Adeyemi"
        return store.add(item, text, letters.facts_for(donor, item, records), "s_ben"), text
    (first, text), (second, _) = new(people[0]), new(people[1])
    web.get(home)
    web.get(f"{home}letters/{first}")
    web.post(f"{home}letters/{first}/save", data={"text": text.replace("We are sorry", "I am sorry")})
    web.post(f"{home}letters/{first}/approve", data={"rating": "4"})
    status = db.query("select status, rating from follow_up_letters where id = ?", (first,))[0]
    if not check(tuple(status.values()) == ("approved", 4), "Letters can still be approved and rated", f"A plain, correct thank-you should be approved with rating 4. It is {status['status']} with rating {status['rating']}"):
        return
    how = "post" if donors[people[0]["donor_id"]]["email_opt_out"] or not donors[people[0]["donor_id"]]["email"] else "email"
    web.post(f"{home}letters/{first}/sent", data={"how": how})
    web.post(f"{home}letters/{second}/reject", data={"why": "Too formal", "rating": "2"})
    logged = {(e["what"], e["letter_id"]) for e in __import__("adoption.log", fromlist=["x"]).every()}
    want = [("opened list", None), ("opened letter", first), ("edited", first), ("approved", first), ("sent", first), ("rejected", second)]
    lost = [what for what, i in want if (what, i) not in logged]
    check(not lost, "Your CRM logs what staff do", f"Not logged: {', '.join(lost)}. Call log.add() there, with the letter's ID")


def read(name):
    path = WORK / name
    return re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8", errors="replace"), flags=re.S) if path.exists() else ""


def main():
    results = []

    def check(ok, good, fix):
        results.append((bool(ok), good if ok else fix))
        return bool(ok)
    check(len(read("definitions.md").split()) >= 100, "What counts as using it is written down", "Fill in week04/definitions.md before you open the results")
    # the page goes first, because starting the CRM is what fills the throwaway database
    for name, run in (("follow_up_list", lambda: check_log(check)),
                      ("adoption.py, adoption()", lambda: check_sums(__import__("adoption.adoption", fromlist=["x"]), check)),
                      ("funnel.sql", lambda: check_funnel(check)),
                      ("adoption.py, is_using()", lambda: check_using(__import__("adoption.adoption", fromlist=["x"]), check))):
        try:
            run()
        except Exception:
            check(False, "", f"Your code in {name} stopped with an error:\n" + traceback.format_exc(limit=-3))
    found = read("findings.md")
    blank = [n for n in ("Ben", "Carla", "Grace", "Luke") if re.search(rf"^\|\s*{n}\s*\|\s*\|", found, re.M)]
    check(len(found.split()) >= 200 and not blank, "Your findings are filled in", "Fill in week04/findings.md" + (f". Nothing yet about {', '.join(blank)}" if found and blank else ""))
    check(len(found.split("## Day 4")[-1].split()) >= 50 and "## Day 4" in found, "You've said which improvement you chose, and why", "Finish the Day 4 part of week04/findings.md")
    guide = read("staff_guide.md")
    words = len(guide.split())
    check(100 <= words <= 500, f"Staff guide is {words} words", "Write one page for staff in week04/staff_guide.md" if not words else f"Staff guide is {words} words. Aim for one page: 100 to 500 words")
    if words:
        check("1.2" in guide, "The guide says what changed in version 1.2", "Tell staff what changed in version 1.2, in week04/staff_guide.md")
        check(re.search(r"\b(record|log|keep|track)s?\b[^.]{0,80}\b(who|you|your)\b", guide, re.I), "The guide tells staff what the page records", "Tell staff what the page records about them, in week04/staff_guide.md")
    hand = read("handover.md")
    tables = [re.findall(r"^\|.*\|[ \t]*$", part, re.M)[2:] for part in re.split(r"^## ", hand, flags=re.M)[1:4]]
    full = [sum(all(c.strip() for c in row.strip().strip("|").split("|")) for row in rows) for rows in tables]
    check(len(full) == 3 and full[0] >= 3 and full[1] >= 3 and full[2] >= 2, "The handover page for Sam is filled in", "Fill in all three tables in week04/handover.md")
    path = ROOT / "week01/success_measures.md"
    rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in re.findall(r"^\|.*\|[ \t]*$", path.read_text(encoding="utf-8", errors="replace") if path.exists() else "", re.M)]
    at = rows[0].index("After the trial") if rows and "After the trial" in rows[0] else None
    used = [r for r in rows[2:] if any(r)]
    check(at is not None and used and all(len(r) > at and r[at] for r in used), "Your Week 1 measures say what the trial showed",
          "Add a column called 'After the trial' to the table in week01/success_measures.md, and fill in every row")
    secrets = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and ".venv" not in p.parts
               and p.suffix in {".md", ".py", ".txt", ".sh", ".html", ".toml", ".yaml", ".json", ".csv"} and not re.fullmatch(r"check_week\d\d\.py", p.name)
               and re.search(rb"sk-ant-\w|postgres(ql)?://[^\s:]+:[^\s@]+@", p.read_bytes())]
    check(not secrets, "No key or database password found in your files", f"Remove the key or connection string from {', '.join(secrets)} and tell your mentor")
    for ok, text in results:
        print("OK     " if ok else "TO DO  ", text)
    left = sum(not ok for ok, _ in results)
    print("\nEverything is in place. Save it to GitHub, then make your zip on the Hand in page of the portal." if not left else f"\n{left} thing{'s' if left > 1 else ''} to do.")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
