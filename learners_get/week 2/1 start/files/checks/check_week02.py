# /// script
# requires-python = ">=3.13"
# dependencies = ["fastapi==0.167.0", "jinja2>=3.1,<4", "anthropic==1.17.0"]
# ///
"""Check your Week 2 work with 12 made-up donors. Your own records aren't touched.

    uv run checks/check_week02.py
"""
import os
import re
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CRM, WORK, TODAY = ROOT / "crm", ROOT / "week02", "2026-11-30"
for name in ("DATABASE_URL", "ANTHROPIC_API_KEY", "DONORBASE_EXTENSIONS"):
    os.environ.pop(name, None)
os.environ.update(DONORBASE_PASSWORD="check", DONORBASE_EDITING="on", DONORBASE_LOCAL=str(Path(tempfile.mkdtemp()) / "check.sqlite"))
sys.dont_write_bytecode = True
sys.path[:0] = [str(CRM), str(CRM / "extensions")]


def made_up():
    """Returns (records, {donor: (what they test, reason or None)}). z01 and z02 are one person."""
    t = dict(donors=[], gifts=[], contacts=[], recurring_plans=[], portfolio_assignments=[], staff=[
        dict(id="s_ben", name="Ben Adeyemi", role="Donor Relations Manager", active=1, left_on=None),
        dict(id="s_carla", name="Carla Mendes", role="Major Gifts Officer", active=1, left_on=None),
        dict(id="s_grace", name="Grace Liu", role="Sponsorship Coordinator", active=1, left_on=None),
        dict(id="s_peter", name="Peter Owusu", role="Donor Relations Associate", active=0, left_on="2026-03-13")])
    want = {}

    def donor(i, first, what, reason, gifts=(), contacts=(), plan=None, owner="s_ben", **other):
        want[i] = (what, reason)
        t["donors"].append({**dict(id=i, donor_type="individual", first_name=first, last_name=f"Test{i}", org_name=None,
                                   email=f"{i}@example.org", city="Testville", state="OH", country="US", care_level="standard",
                                   do_not_contact=0, email_opt_out=0, portfolio_owner=owner, source="Website", is_sponsor=int(bool(plan)),
                                   first_gift_date=gifts[0][0] if gifts else None, created_at="2020-01-01"), **other})
        if owner:
            t["portfolio_assignments"].append(dict(donor_id=i, staff_id=owner, start_date="2026-01-01", end_date=None))
        if plan:
            t["recurring_plans"].append(dict(id=f"rp_{i}", donor_id=i, amount=4500, frequency="monthly", status=plan,
                                             started_on="2024-01-05", last_failed_on="2026-11-05" if plan == "failing" else None))
        for n, (day, amount, thanked, *status) in enumerate(gifts):
            t["gifts"].append(dict(id=f"g_{i}_{n}", donor_id=i, amount=amount * 100, gift_date=day, fund="general", channel="online",
                                   status=status[0] if status else "posted", recurring_plan_id=None, is_capital=0, daf_advisor_id=None,
                                   thank_you_sent_on=thanked, notes=None))
        for n, (day, kind) in enumerate(contacts):
            t["contacts"].append(dict(id=f"c_{i}_{n}", donor_id=i, staff_id="s_ben", contact_date=day, contact_type=kind, campaign=None, notes=None))

    donor("z01", "Ann", "one person with two records", "not thanked", [("2023-02-01", 50, "2023-02-03"), ("2026-10-20", 1500, None)])
    donor("z02", "Annie", "one person with two records", "not thanked", [("2026-10-22", 1200, None)], last_name="Testz01", email="Z01@EXAMPLE.ORG")
    donor("z03", "Bob", "a small first gift, never thanked, from someone nobody looks after", "not thanked", [("2026-11-05", 25, None)], owner=None)
    donor("z04", "Cat", "a small later gift, and a large payment that failed", None,
          [("2024-03-01", 100, "2024-03-05"), ("2025-06-01", 100, "2025-06-04"), ("2026-10-25", 200, None), ("2026-10-26", 1500, None, "failed")])
    donor("z05", "Dan", "a gift only five days old", None, [("2026-11-25", 2000, None)])
    donor("z06", "Eve", "a failed monthly payment, and a mass email since", "payment failed", [], [("2026-11-19", "mass_email")], "failing", "s_grace")
    donor("z07", "Flo", "a failed monthly payment somebody has already called about", None, [], [("2026-11-12", "call")], "failing", "s_grace")
    donor("z08", "Gus", "a second gift last month", "second gift", [("2026-04-02", 80, "2026-04-04"), ("2026-11-01", 90, "2026-11-04")])
    donor("z09", "Hal", "a usual date that has passed, and an imported mass email since", "usual date passed",
          [("2023-10-03", 700, "2023-10-05"), ("2024-10-09", 700, "2024-10-12"), ("2025-10-01", 800, "2025-10-04")], [("2026-11-19", "touchpoint")])
    donor("z10", "Ida", "an unthanked gift from someone who asked not to be contacted", None, [("2026-10-10", 3000, None)], do_not_contact=1)
    donor("z11", None, "a church", None, [("2026-10-10", 4000, None)], donor_type="church", org_name="Test Church", last_name=None)
    donor("z12", "Jo", "a gift from last spring that is too old to thank for now", None, [("2023-01-01", 90, "2023-01-03"), ("2026-04-10", 5000, None)])
    # looked after by someone who has left, with the old name still on the record
    t["donors"][5]["portfolio_owner"] = "s_peter"
    t["portfolio_assignments"].insert(0, dict(donor_id="z06", staff_id="s_peter", start_date="2024-01-01", end_date="2026-03-13"))
    return t, want


def check_list(follow_ups, check):
    records, want = made_up()
    items = follow_ups(records, TODAY)
    if not check(items, "Your list has donors on it", "Write follow_ups() in crm/extensions/follow_up_list/rules.py"):
        return
    got = {}
    for i in items:
        got.setdefault(i["donor_id"], []).append(i["reason"])
    pair = got.pop("z01", []) + got.pop("z02", [])
    check(pair == ["not thanked"], "One person with two records is listed once",
          f"One person has two records here. They should be listed once, as not thanked. You have: {', '.join(pair) or 'nobody'}")
    for donor, (what, reason) in want.items():
        if donor in ("z01", "z02"):
            continue
        have = got.get(donor, [])
        check(have == ([reason] if reason else []), f"Right about {what}",
              f"Look again at {what}. You have: {', '.join(have) or 'not listed'}")
    steps = {"not thanked": "letter", "payment failed": "letter", "second gift": "call", "usual date passed": "check-in"}
    check(all(i.get("next_step") == steps.get(i["reason"]) for i in items), "Each reason has the right next step", "A next step doesn't match what the team asked for")
    check(all(i.get("owner_id") in ("s_ben", "s_carla", "s_grace") for i in items), "Everyone on the list has a current member of staff",
          "Somebody on your list has no owner, or one who has left")
    check(all(i.get("why") for i in items), "Every row says why", "Some rows have an empty 'why'")
    check(all(i.get("gift_ids") for i in items if i["reason"] == "not thanked"), "Thank-yous say which gift they are for", "A 'not thanked' row has no gift_ids")


def check_letters(checks, letters, items, records, check):
    donor = {**next(d for d in records["donors"] if d["id"] == "z03"), "name": "Bob Testz03"}
    item = next((i for i in items if i["donor_id"] == "z03"), None)
    if not item:
        return
    facts = letters.facts_for(donor, item, records)
    system, message = letters.instructions(facts)
    check(len(system.split()) >= 30, "The AI has instructions", "Tell the AI what it must and must not do, in letters.py")
    check("25" in str(facts) and "25" in message, "The AI is given the gift", "The AI isn't told which gift to thank the donor for")
    letter = dict(id="x", donor_id="z03", reason="not thanked", facts=facts, gift_ids=["g_z03_0"], status="draft",
                  text="Dear Bob,\n\nThank you for your gift of $25.00.\n\nBen Adeyemi")
    check(not checks.before_approval(donor, letter), "A good letter can be approved", f"A good letter was stopped: {checks.before_approval(donor, letter)}")
    check(checks.before_approval({**donor, "do_not_contact": 1}, letter), "Do-not-contact stops approval", "A letter to someone who asked not to be contacted can be approved")
    check(checks.before_approval(donor, {**letter, "text": letter["text"].replace("$25.00", "$9,999.00")}), "A made-up amount is caught",
          "A letter that thanks Bob for $9,999 can be approved. He gave $25")
    sent = {**letter, "status": "approved"}
    check(checks.before_sending({**donor, "email_opt_out": 1}, sent, "email") and not checks.before_sending({**donor, "email_opt_out": 1}, sent, "post"),
          "An email opt-out stops email, not post", "Someone who opted out of email should still get a letter by post, but never by email")


def vendors_rules(records, as_of):
    """Picks people the way the vendor's tool did, mistakes included."""
    old = {i["id"]: i for i in records["staff"]}
    rows = []
    for d in records["donors"]:
        gifts = sorted((g for g in records["gifts"] if g["donor_id"] == d["id"]), key=lambda g: g["gift_date"])
        recent = [c for c in records["contacts"] if c["donor_id"] == d["id"] and c["contact_date"] >= "2026-10-01"]
        if gifts and not recent:
            rows.append(dict(donor_id=d["id"], reason="not thanked", next_step="letter", gift_ids=[gifts[-1]["id"]], why="",
                             owner_id=d["portfolio_owner"] if d["portfolio_owner"] in old else None))
    return rows


def my_tests(rules, checks, check):
    """Runs their tests on their work, then on the vendor's mistakes. A useful test passes the first and fails the second."""
    import importlib.util
    sys.path.insert(0, str(WORK))

    def results():
        spec = importlib.util.spec_from_file_location("test_my_fixes", WORK / "test_my_fixes.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        out = {}
        for name, test in vars(module).items():
            if name.startswith("test_") and not name.startswith("test_example") and callable(test):
                try:
                    test()
                    out[name] = None
                except Exception as e:
                    out[name] = f"{type(e).__name__} {str(e).splitlines()[0] if str(e) else ''}".strip()
        return out
    mine = results()
    kept = rules.follow_ups, checks.before_approval, checks.before_sending
    rules.follow_ups, checks.before_approval, checks.before_sending = vendors_rules, lambda *a: [], lambda *a: []
    try:
        vendor = results()
    finally:
        rules.follow_ups, checks.before_approval, checks.before_sending = kept
    broken = [n for n, e in mine.items() if e]
    check(not broken, "Your tests pass on your work", f"These tests fail on your own work: {', '.join(broken)}. Run: uv run week02/test_my_fixes.py")
    useful = [n for n in mine if not mine[n] and vendor.get(n)]
    lazy = [n for n in mine if not mine[n] and not vendor.get(n)]
    check(len(useful) >= 3, f"{len(useful)} of your tests catch one of the vendor's mistakes",
          f"{len(useful)} of 3 tests in week02/test_my_fixes.py catch one of the vendor's mistakes."
          + (f" These would pass on the vendor's tool too: {', '.join(lazy)}" if lazy else ""))


def by_hand(follow_ups, check):
    text = read("rules.md")
    rows = re.findall(r"^\|\s*(d\d{4})\s*\|[^|\n]*\|\s*([^|\n]*?)\s*\|\s*([^|\n]*?)\s*\|", text, re.M)
    if not check(len({r[0] for r in rows}) >= 5, "Five donors worked out by hand", f"{len(rows)} of 5 donors by hand in week02/rules.md"):
        return
    import sqlite3
    con = sqlite3.connect(f"{(CRM / 'data' / 'donorbase.sqlite').as_uri()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    records = {t: [dict(r) for r in con.execute(f"select * from {t}")] for t in ("donors", "gifts", "contacts", "recurring_plans", "portfolio_assignments", "staff")}
    con.close()
    page = {i["donor_id"]: i["reason"] for i in follow_ups(records, TODAY)}
    differ = [f"{i}: you said {r.lower()}, your page says {page.get(i, 'not listed')}" for i, r, _ in rows if page.get(i) != r.lower()]
    explained = len(text.split("## Where my page and I disagreed")[-1].split("## Where I used AI")[0].split()) >= 25
    check(not differ or explained, "Your page agrees with you" if not differ else "You explained where your page and you disagreed",
          "Your page and you disagree. Find out which is wrong, then fix it or explain it in week02/rules.md:\n           " + "\n           ".join(differ))


def read(name):
    path = WORK / name
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def main():
    results = []

    def check(ok, good, fix):
        results.append((bool(ok), good if ok else fix))
        return bool(ok)
    try:
        import follow_up_list  # noqa: F401
        from follow_up_list import checks, letters, rules
        check_list(rules.follow_ups, check)
        records, _ = made_up()
        check_letters(checks, letters, rules.follow_ups(records, TODAY), records, check)
        by_hand(rules.follow_ups, check)
        my_tests(rules, checks, check)
    except Exception:
        check(False, "", "Your code stopped with an error:\n" + traceback.format_exc(limit=-3))

    scope = re.sub(r"<!--.*?-->", "", read("scope.md"), flags=re.S)
    blank = re.findall(r"^\|\s*\*\*([^|*]+)\*\*\s*\|\s*\|", scope, re.M)
    check(scope and not blank, "The scope table is filled in", "Fill in week02/scope.md before you build" + (f". Still blank: {', '.join(blank)}" if blank else ""))
    for title, good in (("Who else has to be happy", "You've said who else has a say"), ("How much should the AI decide?", "You've said how much the AI decides")):
        given = [line for line in scope.split(f"## {title}")[-1].split("\n## ")[0].splitlines()[1:]
                 if line.strip() and not line.startswith(("Luke asked for this, but", "This could be a **fixed workflow**"))] if title in scope else []
        check(len(" ".join(given).split()) >= 20, good, f"Answer '{title}' in week02/scope.md")
    check(re.search(r"\*\*Link to my CRM:\*\*\s*<?https://\S+", read("rules.md")), "Link to your CRM is in rules.md", "Add the link to your CRM at the top of week02/rules.md")
    check(len(read("letters.md").split()) >= 80, "Your two letters are saved", "Save your first letter, what was wrong with it, and the improved one in week02/letters.md")
    check(len(read("midweek.md").split()) >= 40, "Midweek change is written up", "Write up the midweek change in week02/midweek.md")
    secrets = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and ".venv" not in p.parts
               and p.suffix in {".md", ".py", ".txt", ".sh", ".html", ".toml", ".yaml", ".json"} and p != Path(__file__).resolve()
               and re.search(rb"sk-ant-\w|postgres(ql)?://[^\s:]+:[^\s@]+@", p.read_bytes())]
    check(not secrets, "No key or database password found in your files", f"Remove the key or connection string from {', '.join(secrets)} and tell your mentor")

    for ok, text in results:
        print("OK     " if ok else "TO DO  ", text)
    left = sum(not ok for ok, _ in results)
    print("\nEverything is in place. Save it to GitHub, then make your zip on the Hand in page of the portal." if not left else f"\n{left} thing{'s' if left > 1 else ''} to do.")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
