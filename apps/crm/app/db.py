"""Every question the CRM asks of its records. Money is in whole cents and dates are text, like 2026-11-30.

The same SQL runs in two places:
- on your computer, in the file data/local.sqlite
- online, in the Postgres database named by DATABASE_URL
"""
import atexit
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SEED = DATA / "donorbase.sqlite"  # the records as Brightwater handed them over
LOCAL = Path(os.getenv("DONORBASE_LOCAL") or DATA / "local.sqlite")  # your own copy, made on the first run
EDITING = os.getenv("DONORBASE_EDITING") == "on"
URL = os.getenv("DATABASE_URL", "") if EDITING else ""
PATH = LOCAL if EDITING else SEED
PAGE_SIZE = 50
TODAY = "2026-11-30"  # the records stop here
PERSONAL = ("call", "meeting", "email", "letter")  # mass emails, imports and unanswered calls are not personal contact
_pool = None


def _postgres():
    global _pool
    if _pool is None:
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool
        # check: a sleeping database drops old connections, so test each one before using it
        _pool = ConnectionPool(URL, min_size=0, max_size=4, timeout=30, check=ConnectionPool.check_connection,
                               kwargs={"row_factory": dict_row, "prepare_threshold": None}, open=True)
        atexit.register(_pool.close)  # without this, stopping the app takes 20 seconds
    return _pool


def _dialect(sql):
    return sql.replace("%", "%%").replace("?", "%s") if URL else sql


@contextmanager
def transaction():
    """Yields run(sql, params). Everything inside is saved together, or not at all."""
    if URL:
        with _postgres().connection() as con:
            def run(sql, params=()):
                cur = con.execute(_dialect(sql), tuple(params))
                return cur.fetchall() if cur.description else []
            yield run
        return
    con = sqlite3.connect(PATH if EDITING else f"file:{PATH}?mode=ro", uri=not EDITING)
    con.row_factory = sqlite3.Row
    try:
        with con:
            yield lambda sql, params=(): [dict(r) for r in con.execute(sql, params)]
    finally:
        con.close()


def query(sql, params=()):
    with transaction() as run:
        return run(sql, params)


# "Received" means posted: failed and refunded payments are shown but never counted.
DONOR = """
  select d.*, coalesce(d.org_name, d.first_name || ' ' || d.last_name) as name,
         s.id as owner_id, s.name as owner,
         coalesce(g.received, 0) as received, coalesce(g.gifts, 0) as gifts, g.last_gift,
         l.contact_every_days
  from donors d
  left join portfolio_assignments a on a.donor_id = d.id and a.end_date is null
  left join staff s on s.id = a.staff_id
  left join care_levels l on l.level = d.care_level
  left join (select donor_id, sum(amount) received, count(*) gifts, max(gift_date) last_gift
             from gifts where status = 'posted' group by donor_id) g on g.donor_id = d.id"""

SORTS = {"name": "lower(coalesce(last_name, org_name)), lower(first_name), id",
         "received": "received desc, id", "recent": "coalesce(last_gift, '') desc, id"}
FLAGS = {"dnc": "do_not_contact = 1", "optout": "email_opt_out = 1", "sponsor": "is_sponsor = 1",
         "personal": "care_level = 'personal'", "close": "care_level = 'close'"}


def staff():
    return query("""select s.*, (select count(*) from portfolio_assignments a
                    where a.staff_id = s.id and a.end_date is null) as donors
                    from staff s order by s.active desc, s.name""")


def donors(q="", owner="", kind="", flag="", sort="name", page=1):
    where, params = ["1=1"], []
    if q:
        like = "%" + q.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        where.append("(lower(name) like ? escape '\\' or lower(email) like ? escape '\\' or lower(city) like ? escape '\\' or id = ?)")
        params += [like, like, like, q.lower()]
    if owner == "none":
        where.append("owner_id is null")
    elif owner:
        where.append("owner_id = ?")
        params.append(owner)
    if kind:
        where.append("donor_type = ?")
        params.append(kind)
    if flag in FLAGS:
        where.append(FLAGS[flag])
    base = f"from ({DONOR}) x where {' and '.join(where)}"
    total = query(f"select count(*) n {base}", params)[0]["n"]
    pages = max(1, -(-total // PAGE_SIZE))
    page = min(max(page, 1), pages)
    rows = query(f"select * {base} order by {SORTS.get(sort, SORTS['name'])} limit ? offset ?",
                 [*params, PAGE_SIZE, (page - 1) * PAGE_SIZE])
    return dict(rows=rows, total=total, page=page, pages=pages)


def donor(donor_id):
    found = query(f"select * from ({DONOR}) x where id = ?", (donor_id,))
    if not found:
        return None
    d, p = found[0], (donor_id,)
    named = "coalesce(x.org_name, x.first_name || ' ' || x.last_name)"
    d["gift_rows"] = query(f"""select g.*, x.id as advisor_id, {named} as advisor from gifts g
        left join donors x on x.id = g.daf_advisor_id where g.donor_id = ? order by g.gift_date desc, g.id desc""", p)
    d["credits"] = query(f"""select c.amount, c.reason, g.id as gift_id, g.gift_date, x.id as from_id, {named} as from_name
        from soft_credits c join gifts g on g.id = c.gift_id join donors x on x.id = g.donor_id
        where c.donor_id = ? order by g.gift_date desc""", p)
    d["contact_rows"] = query("""select c.*, s.name as staff from contacts c left join staff s on s.id = c.staff_id
        where c.donor_id = ? order by c.contact_date desc, c.id desc""", p)
    d["owners"] = query("""select a.*, s.name as staff, s.active, s.left_on from portfolio_assignments a
        join staff s on s.id = a.staff_id where a.donor_id = ? order by a.start_date desc""", p)
    d["plans"] = query("select * from recurring_plans where donor_id = ? order by started_on desc", p)
    d["tasks"] = query("""select t.*, s.name as staff from tasks t left join staff s on s.id = t.staff_id
        where t.donor_id = ? order by t.due_date desc""", p)
    d["asks"] = query("""select k.*, s.name as staff from planned_asks k left join staff s on s.id = k.staff_id
        where k.donor_id = ? order by k.expected_date""", p)
    return d


def home():
    this, last = "gift_date like '2026%'", "gift_date between '2025-01-01' and '2025-11-30'"
    posted = "from gifts where status = 'posted'"
    first = f"(select donor_id, min(gift_date) d {posted} group by donor_id) x"
    one = lambda sql: query(sql)[0]["n"]
    money = {r["m"]: r["t"] for r in query(f"select substr(gift_date, 1, 7) m, sum(amount) t {posted} and gift_date >= '2025' group by 1")}
    new = {r["m"]: r["n"] for r in query(f"select substr(d, 1, 7) m, count(*) n from {first} where d >= '2025' group by 1")}

    def by_year(found):
        return [("2025", [found.get(f"2025-{m:02}", 0) for m in range(1, 13)]),
                ("2026", [found.get(f"2026-{m:02}", 0) for m in range(1, 12)] + [None])]
    named = "coalesce(d.org_name, d.first_name || ' ' || d.last_name) name"
    return dict(
        received=one(f"select sum(amount) n {posted} and {this}"), before=one(f"select sum(amount) n {posted} and {last}"),
        gave=one(f"select count(distinct donor_id) n {posted} and {this}"),
        gave_before=one(f"select count(distinct donor_id) n {posted} and {last}"),
        new=sum(v or 0 for v in by_year(new)[1][1]), pipeline=query("select count(*) n, sum(amount) t from planned_asks")[0],
        money=by_year(money), new_donors=by_year(new),
        sources=[(r["s"], r["n"]) for r in query("select coalesce(source, 'Not recorded') s, count(*) n from donors group by 1 order by 2 desc")],
        latest=query(f"""select g.donor_id, g.amount, g.gift_date, g.fund, {named} from gifts g join donors d on d.id = g.donor_id
                         where g.status = 'posted' order by g.gift_date desc, g.amount desc limit 7"""))


def giving(rows):
    """The figures at the top of a donor's page, from their gift rows (newest first)."""
    got = [g for g in rows if g["status"] == "posted"]
    if not got:
        return None
    total = lambda a, b: sum(g["amount"] for g in got if a <= g["gift_date"] <= b)
    return dict(this_year=total("2026-01-01", TODAY), last_year=total("2025-01-01", "2025-11-30"),
                largest=max(got, key=lambda g: g["amount"]), first=got[-1], latest=got[0])


def pipeline():
    rows = query("""select k.*, s.name staff, coalesce(d.org_name, d.first_name || ' ' || d.last_name) name from planned_asks k
        join donors d on d.id = k.donor_id left join staff s on s.id = k.staff_id order by k.expected_date, k.id""")
    return [(stage, [r for r in rows if r["stage"] == stage]) for stage in ("identified", "cultivating", "asked", "verbal_yes")]


def tasks(status="open"):
    return query("""select t.*, s.name staff, coalesce(d.org_name, d.first_name || ' ' || d.last_name) name from tasks t
        join donors d on d.id = t.donor_id left join staff s on s.id = t.staff_id where t.status = ?
        order by t.due_date, t.id""", (status,))


def team_money():
    return [(r["name"], r["t"]) for r in query("""select s.name, sum(g.amount) t from staff s
        join portfolio_assignments a on a.staff_id = s.id and a.end_date is null
        join gifts g on g.donor_id = a.donor_id and g.status = 'posted' and g.gift_date like '2026%'
        group by s.id order by t desc""")]


# ---------- from Week 2, in copies that can be edited ----------
def relationship(contacts, tasks):
    """contacts and tasks as donor() returns them, newest first."""
    def last(kinds):
        row = next((c for c in contacts if c["contact_type"] in kinds), None)
        return row and {**row, "days": (date.fromisoformat(TODAY) - date.fromisoformat(row["contact_date"])).days}
    waiting = sorted((t for t in tasks if t["status"] == "open"), key=lambda t: t["due_date"])
    return {"personal": last(PERSONAL), "attempt": last(("attempt",)), "task": waiting[0] if waiting else None}


def due(staff_id=""):
    """Close and personal care donors who are past, or within four weeks of, their contact date."""
    marks = ", ".join("?" * len(PERSONAL))
    rows = query(f"""select d.id, d.name, d.owner, d.owner_id, d.care_level, d.contact_every_days, c.last from ({DONOR}) d
        left join (select donor_id, max(contact_date) as last from contacts where contact_type in ({marks}) group by donor_id) c
        on c.donor_id = d.id
        where d.donor_type = 'individual' and d.care_level in ('close', 'personal') and d.do_not_contact = 0""", PERSONAL)
    today, groups = date.fromisoformat(TODAY), {name: [] for name in ("Overdue", "Week 1", "Week 2", "Week 3", "Week 4")}
    for r in rows:
        if staff_id and r["owner_id"] != staff_id:
            continue
        on = date.fromisoformat(r["last"]) + timedelta(days=r["contact_every_days"]) if r["last"] else None
        r["due"] = on.isoformat() if on else None
        days = (on - today).days if on else -1
        if days < 28:
            groups["Overdue" if days < 0 else f"Week {days // 7 + 1}"].append(r)
    for found in groups.values():
        found.sort(key=lambda r: (r["due"] or "", r["id"]))
    return groups
