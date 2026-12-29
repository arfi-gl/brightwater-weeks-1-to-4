"""FollowUp Assistant v0.9

Suggests which donors staff should follow up with and drafts a letter for each.
"""
import datetime
import json
import os
import sqlite3
from html import escape
from pathlib import Path

import anthropic
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

app = FastAPI(title="FollowUp Assistant")

DATA = Path(__file__).parent / "data" / "brightwater.sqlite"
MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")
TODAY = datetime.date(2026, 11, 30)
LAPSED_DAYS = 60

DONORS = """
    select d.*, s.name as owner_name,
           (select sum(amount) from gifts g where g.donor_id = d.id) / 100.0 as lifetime,
           (select max(contact_date) from contacts c where c.donor_id = d.id) as last_contact
    from donors d left join staff s on s.id = d.portfolio_owner
    where d.donor_type = 'individual'
"""


def query(sql, params=()):
    con = sqlite3.connect(f"file:{DATA}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, params)]
    finally:
        con.close()


def get_candidates(staff_id=None, limit=None):
    # donors with no contact in 90 days, biggest givers first
    out = []
    for d in query(DONORS):
        if staff_id and d["portfolio_owner"] != staff_id:
            continue
        if d["lifetime"] is None:
            continue
        if d["last_contact"] is None or \
                (TODAY - datetime.date.fromisoformat(d["last_contact"])).days > LAPSED_DAYS:
            out.append(d)
    out.sort(key=lambda d: d["lifetime"], reverse=True)
    return out[:limit]


def find_donors(text):
    return query(DONORS + " and d.first_name || ' ' || d.last_name like ? order by d.last_name, d.first_name limit 25",
                 (f"%{text.strip()}%",))


SYSTEM = "You are a warm, persuasive fundraising writer for Brightwater Children's Trust, a children's home in Zambia."

drafts = {}  # letters already written, so the same one is not paid for twice


def draft_letter(d):
    if d["id"] in drafts:
        return drafts[d["id"]]
    gifts = query("select * from gifts where donor_id = ? order by gift_date desc, id desc limit 1", (d["id"],))
    g = gifts[0] if gifts else {"amount": 0, "gift_date": None, "channel": None}
    print("DRAFTING FOR", json.dumps({**d, "last_gift": g}))  # debug
    amount = f"${g['amount'] / 100:,.2f}"
    prompt = f"""Write a follow up letter to {d['first_name']} {d['last_name']}.
They have given ${d['lifetime'] or 0:,.2f} in total. Thank them for their most recent gift of {amount}
on {g['gift_date']} (given by {g['channel']}). Mention a specific child they are helping by name and a recent
story about that child, and ask them to consider increasing their giving this year.
Sign it from {d['owner_name']}. Return only the letter."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        return f"""[SAMPLE DRAFT: no Claude key is set]

Dear {d['first_name']},

Thank you so much for your recent gift of {amount} on {g['gift_date']}! Thanks to you, little Chipo now has new \
shoes and is thriving. Would you consider doubling your gift this Christmas?

With gratitude,
{d['owner_name']}"""
    reply = anthropic.Anthropic(timeout=60).messages.create(
        model=MODEL, max_tokens=4000, system=SYSTEM, output_config={"effort": "low"},
        messages=[{"role": "user", "content": prompt}])
    letter = "".join(b.text for b in reply.content if b.type == "text").strip()
    if reply.stop_reason != "end_turn" or not letter:
        raise RuntimeError(f"Claude stopped early: {reply.stop_reason}")
    drafts[d["id"]] = letter
    return letter


STYLE = """
body{font:16px/1.55 Verdana,Arial,sans-serif;margin:0;background:#f6f4fb;color:#25203a}
header{background:#4b3a8f;color:#fff;padding:14px 24px;display:flex;gap:22px;align-items:baseline;flex-wrap:wrap}
header b{font-size:19px}header a{color:#fff}header a.on{font-weight:bold;text-decoration:none}
main{max-width:860px;margin:0 auto;padding:22px}h1{font-size:23px;margin:0 0 6px}h2{font-size:18px;margin:0}
p{margin:6px 0}.soft{color:#5d5775}
.c{background:#fff;border:1px solid #ddd7ee;border-radius:8px;padding:14px 18px;margin:12px 0}
.row{display:flex;justify-content:space-between;gap:14px;align-items:center;flex-wrap:wrap}
form{margin:0}.find{display:flex;gap:10px;align-items:end;flex-wrap:wrap;margin:16px 0}label{font-size:14px;flex:1 1 220px}
input,select{display:block;font:inherit;width:100%;box-sizing:border-box;padding:8px;margin-top:4px;border:1px solid #8f87ab;border-radius:5px;background:#fff}
button{font:inherit;background:#4b3a8f;color:#fff;border:0;border-radius:5px;padding:9px 16px;cursor:pointer}
.letter{white-space:pre-wrap;margin-top:10px}summary{cursor:pointer}
:focus-visible{outline:3px solid #d9822b;outline-offset:2px}
"""


def page(title, body, status=200):
    links = "".join(f'<a href="{u}"{" class=on" if t == title else ""}>{t}</a>' for u, t in
                    (("/", "This week"), ("/search", "Find a donor"), ("/sent", "Sent letters")))
    return HTMLResponse(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<link rel="icon" href="data:,"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} - FollowUp Assistant</title>
<style>{STYLE}</style></head><body><header><b>FollowUp Assistant</b>{links}</header>
<main><h1>{title}</h1>{body}</main></body></html>""", status)


def card(d):
    return f"""<div class="c row"><div><h2>{escape(d['first_name'])} {escape(d['last_name'])}</h2>
<p class="soft">{d['id']} &middot; Owner: {d['owner_name']} &middot; Lifetime ${d['lifetime'] or 0:,.0f}
&middot; Last contact {d['last_contact'] or 'never'}</p></div>
<form method="post" action="/draft"><button name="donor_id" value="{d['id']}">Draft letter</button></form></div>"""


@app.get("/")
def this_week(staff_id: str = "", all: bool = False):
    found = get_candidates(staff_id)
    shown = found if all else found[:8]
    options = "".join(f'<option value="{s["id"]}"{" selected" if s["id"] == staff_id else ""}>{s["name"]}</option>'
                      for s in query("select id, name from staff order by name"))
    more = f'<p><a href="/?all=true&amp;staff_id={escape(staff_id)}">Show all {len(found)}</a></p>' \
        if len(found) > len(shown) else ""
    return page("This week", f"""<p class="soft">Top donors to follow up, biggest givers first.</p>
<form class="find"><label>Owner<select name="staff_id"><option value="">Everyone</option>{options}</select></label>
<button>Show</button></form>{"".join(map(card, shown)) or "<p>No donors to follow up.</p>"}{more}""")


@app.get("/search")
def search(q: str = ""):
    found = find_donors(q) if q.strip() else []
    none = "<p>No donors match that name.</p>" if q.strip() and not found else ""
    return page("Find a donor", f"""<p class="soft">Draft a letter for any individual donor.</p>
<form class="find"><label>Name<input name="q" value="{escape(q)}"></label><button>Search</button></form>
{"".join(map(card, found))}{none}""")


@app.post("/draft")
def draft(donor_id: str = Form()):
    rows = query(DONORS + " and d.id = ?", (donor_id,))
    if not rows:
        return page("Draft letter", "<p>We could not find that donor.</p>", 404)
    try:
        letter = draft_letter(rows[0])
    except (anthropic.AnthropicError, RuntimeError) as e:
        print("DRAFT FAILED", type(e).__name__, e)
        return page("Draft letter", "<p>The letter could not be written. Check the Claude key, then try again.</p>", 502)
    return page("Draft letter", f"""<p class="soft">Copy this into an email to
{escape(rows[0]['first_name'])} {escape(rows[0]['last_name'])} ({escape(rows[0]['email'] or 'no email')}).</p>
<div class="c letter">{escape(letter)}</div>""")


@app.get("/sent")
def sent():
    rows = query("""select l.*, d.first_name || ' ' || d.last_name as name from sent_letters l
                    join donors d on d.id = l.donor_id order by l.sent_on desc, l.id desc""")
    return page("Sent letters", f'<p class="soft">{len(rows)} letters, newest first. Select one to read it.</p>' + "".join(
        f"""<details class="c"><summary>{r['sent_on']} &middot; <b>{escape(r['name'])}</b> ({r['donor_id']})</summary>
<div class="letter">{escape(r['body'])}</div></details>""" for r in rows))


@app.get("/health")
def health():
    return {"ok": True}
