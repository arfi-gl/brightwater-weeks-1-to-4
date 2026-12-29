"""A made-up class of six for trying the portal, in the middle of Week 2."""
from datetime import timedelta

from app import course, db, people, work

PASSWORD = "brightwater"
CLASS = [("Jordan Lee", "jordan"), ("Alex Moreno", "alex"), ("Chris Tan", "chris"), ("Sasha Reed", "sasha"), ("Robin Clarke", "robin"), ("Morgan Diaz", "morgan")]
CALL = [("What do you want the tool to do for you?", "I want to open it on a Monday and know who we should be talking to. That's really it. At the moment I open it and I'm not sure I believe it."),
        ("Who uses it today?", "Carla does, mostly. Ben has a look now and then. Grace has more or less stopped, and I ought to have asked why sooner."),
        ("And Grace?", "Grace says the letters read beautifully, but she doesn't recognise the stories in them. She's our Sponsorship Coordinator and she's close to all that, so it stuck with me."),
        ("What happens if a donor is missed?", "They drift. Nobody rings to complain, they just stop giving, and we find out a year later."),
        ("Could we count how many people on the list the team agrees with?", "Yes, I like that. If Carla, Ben and Grace each looked at the list and said yes, I'd believe it.")]
NOTE = """No, please don't send all eight.

Two of the people on the list have asked us not to contact them. Every one of the letters also tells a story about a child that nobody at the home can vouch for, so I wouldn't send any of them as they are.

There is something you can do by Friday. Ask Carla and Ben to ring two or three of the donors they know best. A call needs no letter, and you can tell the board you're back in touch.

What I'd fix first is the check on who has asked not to be contacted, because that does the most harm. After that, the letters should use only what is in the record. I'll write up the rest of what I found this week."""


def fill(reset=False):
    if reset:
        with db.transaction() as run:
            for t in db.TABLES:
                run(f"delete from {t}")
    if db.one("select 1 as x from people"):
        return
    today = course.now().astimezone(course.ZoneInfo(course.DEFAULTS["timezone"])).date()
    monday = today - timedelta(days=today.weekday())
    first, dates = monday - timedelta(days=7), {}
    for w in range(1, 5):
        start = first + timedelta(days=7 * (w - 1))
        dates |= {f"start_{w}": str(start), f"end_{w}": str(start + timedelta(days=6))}
    # Move the clock to Wednesday morning of Week 2
    noon = course.datetime.combine(monday + timedelta(days=2), course.time(10), course.ZoneInfo(course.DEFAULTS["timezone"]))
    course.save_settings(dates | {"clock_minutes": str(int((noon - course.datetime.now(course.timezone.utc)).total_seconds() // 60)), "donorbase_url": "https://donorbase.example.org", "donorbase_password": "brightwater"})
    sealed, at = people.seal(PASSWORD), course.text(noon - timedelta(days=9))
    make = lambda name, email, role, mentor=None: people.add(f"{email}@example.org", name, role, mentor)
    make("Course admin", "admin", "admin")
    mentors = [make("Priya Shah", "priya", "mentor"), make("Daniel Osei", "daniel", "mentor")]
    ids = {email: make(name, email, "learner", mentors[n % 2]) for n, (name, email) in enumerate(CLASS)}
    db.query("update people set password = ?, joined_at = ? where email <> 'robin@example.org'", (sealed, at))
    for email, stop in (("jordan", 3), ("alex", 1), ("sasha", 2), ("morgan", 0)):
        who = ids[email]
        for n, (q, a) in enumerate(CALL, 1):
            db.query("insert into turns (person_id, n, question, answer, at) values (?, ?, ?, ?, ?)", (who, n, q, a, at))
        for name in ("interview", *(["tool_link", "zip_1"] if stop else []), *(["crm_link", "tick_2_1"] if stop > 1 else [])):
            db.query("insert into events (person_id, name, at) values (?, ?, ?)", (who, name, at if email == "alex" or not name.endswith(("link", "2_1")) else course.text(noon - timedelta(hours=20))))
        work.save_links(who, {"repo_url": "https://github.com/example/brightwater", **({"tool_url": "https://example-tool.onrender.com"} if stop else {}), **({"crm_url": "https://example-donorbase.onrender.com"} if stop > 1 else {})})
        if stop:
            work.save_note(who, 1, NOTE, True)
    db.query("insert into extra_time (person_id, week, days) values (?, 1, 3)", (ids["chris"],))
    course.deliver()
    for email in ("jordan", "alex", "sasha"):  # last week's email has been read
        db.query("update deliveries set read_at = ? where person_id = ? and item like 'w1%'", (at, ids[email]))
