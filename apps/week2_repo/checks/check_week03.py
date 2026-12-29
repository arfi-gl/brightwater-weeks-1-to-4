# /// script
# requires-python = ">=3.13"
# dependencies = ["fastapi==0.167.0", "jinja2>=3.1,<4", "anthropic==1.17.0", "httpx==0.29.0"]
# ///
"""Check your Week 3 work. Your own records aren't touched.

    uv run checks/check_week03.py
"""
import csv
import os
import re
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CRM, WORK = ROOT / "crm", ROOT / "week03"
for name in ("DATABASE_URL", "ANTHROPIC_API_KEY", "DONORBASE_EXTENSIONS"):
    os.environ.pop(name, None)
os.environ.update(DONORBASE_PASSWORD="check", DONORBASE_EDITING="on", DONORBASE_LOCAL=str(Path(tempfile.mkdtemp()) / "check.sqlite"))
sys.dont_write_bytecode = True
sys.path[:0] = [str(CRM), str(CRM / "extensions")]


def near(a, b):
    return isinstance(a, (int, float)) and abs(a - b) < 0.0001


def check_costs(costs, check):
    prices = {"big": {"input": 10, "output": 100}, "small": {"input": 1, "output": 2}}
    call = lambda model: dict(id="c", made_at="2026-12-14T09:00:00", purpose="letter", model=model, input_tokens=1000, output_tokens=500, seconds=2.0, finished=1)
    check(near(costs.call_cost(call("big"), prices), 0.06), "The cost of one call is right",
          f"call_cost: 1,000 tokens in at $10 a million and 500 out at $100 a million is $0.06. You have: {costs.call_cost(call('big'), prices)}")
    check(costs.call_cost(call("unknown"), prices) is None, "A model with no price gives no figure", "call_cost should return None when the model isn't in prices")
    letters = [dict(id=str(n), status=s) for n, s in enumerate(["sent", "sent", "rejected", "draft"])]
    row = lambda i, how, start, end, result="sent": dict(id=i, date="2026-12-07", staff="Ben", how=how, letter="thank-you", started=start, finished=end, result=result, note="")
    times = [row("z1", "by hand", "09:00", "09:20"), row("z2", "by hand", "09:50", "10:00"), row("z3", "by hand", "11:00", ""),
             row("z4", "with the page", "09:00", "09:04"), row("z5", "with the page", "09:04", "09:08", "rejected"), row("z6", "with the page", "09:58", "10:02")]
    got = costs.summary([call("big"), call("big"), call("small"), call("small")], letters, times, prices, 30) or {}
    for key, want, good, fix in (
            ("cost_per_sent_letter", 0.062, "Rejected letters count towards the cost of the ones you send", "four calls cost $0.124 and two letters were sent, so each sent letter cost $0.062"),
            ("minutes_by_hand", 15, "Staff minutes by hand are right", "20 and 10 minutes for two letters is 15 each. A row with no finishing time can't be counted"),
            ("minutes_with_page", 6, "Time spent on rejected letters is counted", "12 minutes went into two letters that were sent, so 6 each"),
            ("hours_saved_a_month", 4.5, "Hours saved are right", "9 minutes saved on each of 30 letters is 4.5 hours"),
            ("ai_cost_a_month", 1.86, "The monthly AI cost is right", "30 letters at $0.062 is $1.86")):
        check(near(got.get(key), want), good, f"summary, {key}: {fix}. You have: {got.get(key, 'nothing')}")
    month = costs.LETTERS_A_MONTH
    check(isinstance(month, (int, float)) and month > 0, "You chose a number of letters a month", "Set LETTERS_A_MONTH in costs.py")
    if isinstance(month, (int, float)) and month > 45:
        check(False, "", f"{month} letters a month is high. Look at several months, not only the latest. Was there anything unusual in them?")
    with open(CRM / "extensions/ai_costs/timings.csv", encoding="utf-8", newline="") as f:
        real = costs.summary([], [], list(csv.DictReader(f)), prices, 30) or {}
    by_hand = real.get("minutes_by_hand")
    check(by_hand is not None and by_hand < 20, "The staff timing sheet gives a sensible time by hand",
          f"The timing sheet gives {by_hand and round(by_hand, 1)} minutes by hand. Read every row. Does each one show time spent on a letter?")


def check_sent(letters, check):
    """Nothing the letter doesn't need should go to the AI."""
    donor = dict(id="d9999", donor_type="individual", first_name="Zelda", last_name="Quill", org_name=None, email="zq@example.org", city="Oddtown",
                 state="OH", country="US", care_level="standard", do_not_contact=0, email_opt_out=0, portfolio_owner="s_ben", source="Website",
                 is_sponsor=0, first_gift_date="2024-01-05", created_at="2024-01-05")
    gift = lambda i, day, amount, thanked: dict(id=i, donor_id="d9999", amount=amount, gift_date=day, fund="general", channel="online", status="posted",
                                                recurring_plan_id=None, is_capital=0, daf_advisor_id=None, thank_you_sent_on=thanked, notes="Met at the gala")
    records = dict(donors=[donor], gifts=[gift("g1", "2024-01-05", 777700, "2024-01-09"), gift("g2", "2026-10-10", 123400, None)], contacts=[], recurring_plans=[],
                   portfolio_assignments=[dict(donor_id="d9999", staff_id="s_ben", start_date="2024-01-01", end_date=None)],
                   staff=[dict(id="s_ben", name="Ben Adeyemi", role="Donor Relations Manager", active=1, left_on=None)])
    item = dict(donor_id="d9999", reason="not thanked", next_step="letter", owner_id="s_ben", why="", gift_ids=["g2"])
    facts = letters.facts_for(donor, item, records)
    sent = "\n".join(letters.instructions(facts))
    check(re.search(r"1,?234", sent), "The AI is still told about the gift", "The AI is no longer told which gift the letter is for")
    extra = [what for what, find in (("surname", "Quill"), ("email address", "zq@"), ("town", "Oddtown"), ("donor ID", "d9999"), ("earlier gifts", r"7,?777"), ("staff notes", "gala"))
             if re.search(find, sent)]
    check(not extra, "The AI gets nothing the letter doesn't need", f"The AI is still sent the donor's {', '.join(extra)}. Does the letter need it?")
    if "Zelda" not in sent:
        text = letters.finish(re.sub(r"\[[^\]]*\]", lambda m: m[0], "Dear [first name],"), facts) if hasattr(letters, "finish") else ""
        print("NOTE    The AI isn't told the donor's name. " + ("Good. Draft one letter in the CRM to check that the name is filled in."
              if text else "Add finish(text, facts) to letters.py, so the CRM can fill it in."))
    else:
        print("NOTE    The AI is told the donor's first name. Could it write the letter without it?")


def check_version(check):
    """Uses their follow-up page the way staff would, on a throwaway copy of the records."""
    import warnings
    warnings.simplefilter("ignore")
    from app.main import app
    from fastapi.testclient import TestClient
    import follow_up_list
    from app import db
    from follow_up_list import letters, rules, store
    web, home = TestClient(app), "/x/follow_up_list/"
    web.post("/login", data={"password": "check"})
    columns = lambda: set((db.query("select * from follow_up_letters limit 1") or [{}])[0])
    records = store.records()
    donors = {d["id"]: d for d in records["donors"]}
    people = [i for i in rules.follow_ups(records, db.TODAY) if i["reason"] == "not thanked"][:4]
    if not check(len(people) == 4, "Your follow-up list still works", "Your follow-up list has nobody waiting for a thank-you, so version 1.1 can't be tried"):
        return

    def new(item):
        donor = donors[item["donor_id"]]
        facts = letters.facts_for(donor, item, records)
        gift = next(g for g in records["gifts"] if g["id"] == item["gift_ids"][0])
        text = f"Dear {donor['first_name']},\n\nThank you for your gift of ${gift['amount'] / 100:,.2f}. We are sorry this is late.\n\nBen Adeyemi"
        return store.add(item, text, facts, "s_ben")
    row = lambda i: db.query("select * from follow_up_letters where id = ?", (i,))[0]
    say = lambda i, what, **data: web.post(f"{home}letters/{i}/{what}", data=data)

    first = new(people[0])
    if not check({"rating", "feedback"} <= columns(), "Letters have a rating and feedback", "The follow_up_letters table needs two new columns, rating and feedback. See store.py"):
        return
    with db.transaction() as run:  # a Week 2 database: the letter is there, the new columns aren't
        for column in ("rating", "feedback"):
            run(f"alter table follow_up_letters drop column {column}")
    try:
        follow_up_list.setup()
        kept = {"rating", "feedback"} <= columns() and row(first)["text"]
    except Exception:
        kept = False
    if not check(kept, "Letters saved before version 1.1 are kept", "On a database from Week 2, your new columns aren't added. Staff would lose the page or their letters. Use add_column() in setup()"):
        return
    page = web.get(f"{home}letters/{first}").text
    check('name="rating"' in page and 'name="feedback"' in page, "The letter's page asks for both", "The letter's page needs a field named rating and a field named feedback")
    say(first, "approve", rating="4", feedback="Good start")
    got = row(first)
    if got["status"] != "approved":
        check(False, "", "A plain, correct thank-you couldn't be approved, so version 1.1 can't be tried. Is one of your checks too strict?")
        return
    check((got["rating"], got["feedback"]) == (4, "Good start"), "A rating and feedback are saved when a letter is approved", f"Approving with rating 4 and \"Good start\" saved {got['rating']} and {got['feedback']}")
    second, third, fourth = (new(p) for p in people[1:])
    say(second, "approve")
    check(row(second)["status"] == "approved" and row(second)["rating"] is None, "Staff can skip the rating", "Approving without a rating should work, and save no rating")
    say(third, "reject", why="Too formal", rating="2")
    check((row(third)["status"], row(third)["rating"]) == ("rejected", 2), "A rejected letter can be rated too", "Rejecting a letter with rating 2 should save the rating")
    say(fourth, "approve", rating="9")
    check(row(fourth)["rating"] is None, "Only 1 to 5 is accepted", "A rating of 9 was saved")


def read(name):
    path = WORK / name
    return re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8", errors="replace"), flags=re.S) if path.exists() else ""


def main():
    results = []

    def check(ok, good, fix):
        results.append((bool(ok), good if ok else fix))
        return bool(ok)
    check(len(read("pass_mark.md").split()) >= 60, "Your pass mark is written down", "Fill in week03/pass_mark.md before you score anything")
    sheet = WORK / "model_scores.csv"
    rows = list(csv.DictReader(open(sheet, encoding="utf-8-sig", newline=""))) if sheet.exists() else []
    done = [r for r in rows if (r.get("send_it") or "").strip().lower() in ("yes", "y", "no", "n")]
    check(len(rows) >= 10 and len(done) == len(rows), f"{len(done)} letters scored", f"{len(done)} of {len(rows) or 15} letters scored in week03/model_scores.csv")
    check(read("model_results.md"), "You have revealed the models", "Run: uv run compare/compare.py reveal")
    # version 1.1 goes first, because starting the CRM is what fills the throwaway database
    for name, run in (("version 1.1", lambda: check_version(check)),
                      ("ai_costs", lambda: check_costs(__import__("ai_costs.costs", fromlist=["x"]), check)),
                      ("follow_up_list", lambda: check_sent(__import__("follow_up_list.letters", fromlist=["x"]), check))):
        try:
            run()
        except Exception:
            check(False, "", f"Your code in {name} stopped with an error:\n" + traceback.format_exc(limit=-3))
    data = read("data_map.md")
    check(len(data.split()) >= 120 and re.search(r"https://\S+", data.split("## What the provider says")[-1]), "The data map is filled in, with a link to the provider's own page",
          "Fill in week03/data_map.md, with a link to the page where the provider says what it keeps")
    team = read("version_1_1.md")
    check(len(team.split()) >= 40 and "1.1" in team, "The team has been told about version 1.1", "Tell staff what changed, in week03/version_1_1.md")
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
