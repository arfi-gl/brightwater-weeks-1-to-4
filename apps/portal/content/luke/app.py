"""Interview Luke: the Week 1 client call. Hosted by the course team, so the Claude key stays here.

The whole interview travels with the page in a signed block, so nothing is stored on the server,
a restart loses nothing, and a downloaded transcript cannot contain words Luke did not say.
"""
import base64
import datetime
import hashlib
import hmac
import json
import os
import re
import secrets
import zlib
from html import escape
from pathlib import Path

import anthropic
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, Response

app = FastAPI(title="Interview Luke", docs_url=None, redoc_url=None, openapi_url=None)

MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-6")
PASSWORD = os.getenv("CHAT_PASSWORD", "brightwater")
SECRET = (os.getenv("CHAT_SECRET") or secrets.token_hex(32)).encode()
MAX_QUESTIONS = int(os.getenv("MAX_QUESTIONS", "25"))
MAX_LENGTH = 600
DAILY_REPLIES = int(os.getenv("DAILY_REPLIES", "1500"))  # stops a runaway bill

OPENING = ("Hi, thanks for making the time. We've got this tool that's meant to help us look after our donors, "
           "and people here have stopped trusting it. I can't tell whether they're right. Can you make it work?")
CLOSING = "I'm sorry, my next meeting is starting, so I'll have to stop there. Thank you, this was useful. Send me what you find."
SYSTEM = (Path(__file__).parent / "luke.md").read_text().replace("{opening}", OPENING)
RULES = re.sub(r"[^a-z ]", "", SYSTEM.split("# How to play him")[1].split("You have already opened")[0].lower()).split()
RULE_RUNS = {tuple(RULES[i:i + 9]) for i in range(len(RULES) - 8)}
# Lines Luke is told to say, so they may appear in a reply.
SPOKEN = {tuple(w[i:i + 9]) for w in (re.sub(r"[^a-z ]", "", s.lower()).split() for s in re.findall('"([^"]+)"', SYSTEM))
          for i in range(len(w) - 8)}
PAUSE = "[Pausing the call]"
CARE = (PAUSE + " I'm an AI, so I can't give you the help a person can, but what you've said matters more than this "
        "interview. Please talk to someone you trust, or your mentor, today. If you might harm yourself, or you feel "
        "unsafe, contact your local emergency services or a crisis line now. The interview can wait.")
used = {"day": None, "replies": 0}


class Unavailable(Exception):
    """Luke cannot answer; the message is safe to show."""


# ---------- the signed interview ----------
def pack(call):
    body = base64.urlsafe_b64encode(zlib.compress(json.dumps(call).encode())).decode()
    return body + "." + hmac.new(SECRET, body.encode(), hashlib.sha256).hexdigest()


def unpack(text):
    body, _, mark = text.partition(".")
    if not hmac.compare_digest(mark.encode(), hmac.new(SECRET, body.encode(), hashlib.sha256).hexdigest().encode()):
        return None
    return json.loads(zlib.decompress(base64.urlsafe_b64decode(body)))


# ---------- Luke ----------
def out_of_character(text):
    """A second check after the model: Luke never recites his rules, writes code or lists, or talks at length."""
    words = re.sub(r"[^a-z ]", "", text.lower().replace("\n", " ")).split()
    runs = {tuple(words[i:i + 9]) for i in range(len(words) - 8)}
    if "```" in text or runs & (RULE_RUNS - SPOKEN):
        return True
    # A learner in distress: never block a kind reply for its length or layout.
    if text.startswith(PAUSE) or re.search(r"crisis line|emergency services", text, re.I):
        return len(words) > 400
    return bool(len(words) > 170 or re.search(r"^\s*(#+ |[-*\u2022] |\d+[.)] )", text, re.M))


def ask_luke(turns, question):
    """turns is [[question, reply], ...]."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        return "[SAMPLE REPLY: no Claude key is set] Good question. What else would you like to know?"
    today = datetime.date.today()
    if used["day"] != today:
        used.update(day=today, replies=0)
    if used["replies"] >= DAILY_REPLIES:
        raise Unavailable("Luke has taken all the calls he can today. Please try again tomorrow.")
    used["replies"] += 1
    messages = [m for q, a in turns for m in ({"role": "user", "content": q}, {"role": "assistant", "content": a})]
    try:
        r = anthropic.Anthropic(timeout=60).beta.messages.create(
            model=MODEL, max_tokens=3000, system=SYSTEM, output_config={"effort": "low"},
            cache_control={"type": "ephemeral"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            messages=messages + [{"role": "user", "content": question}])
    except anthropic.AnthropicError as e:
        print("LUKE FAILED", type(e).__name__, getattr(e, "status_code", ""))
        raise Unavailable("The line dropped. Your question is still in the box, so please send it again.")
    text = "".join(b.text for b in r.content if b.type == "text").strip()
    print("LUKE", r.model, r.stop_reason, "in", r.usage.input_tokens, "cached", r.usage.cache_read_input_tokens,
          "stored", r.usage.cache_creation_input_tokens,
          "out", r.usage.output_tokens)
    if r.stop_reason != "end_turn" or not text:
        raise Unavailable("Luke didn't catch that. Please ask it another way.")
    if out_of_character(text):
        print("LUKE BLOCKED")
        if text.startswith(PAUSE):
            return CARE
        return "I don't think I can help with that one. What else do you need from me?"
    return text


# ---------- pages ----------
STYLE = """
:root{color-scheme:light}*{box-sizing:border-box}
body{margin:0;background:#f3f6f6;color:#1b2a33;font:16px/1.55 system-ui,"Segoe UI",sans-serif}
main{max-width:720px;margin:0 auto;padding:24px 18px 40px}h1{font-size:24px;margin:0}.soft{color:#566670;margin:4px 0 18px}
.turn{padding:12px 16px;border-radius:10px;margin:0 0 12px;white-space:pre-wrap;overflow-wrap:anywhere;max-width:88%}
.turn b{display:block;font-size:14px}.luke{background:#fff;border:1px solid #d9e0e3}.you{background:#dcebea;margin-left:auto}
label{display:block;font-weight:600;margin:14px 0 4px}
input,textarea{font:inherit;width:100%;padding:10px;border:1px solid #83939b;border-radius:6px;background:#fff;color:inherit}
button{font:inherit;font-weight:600;padding:10px 18px;border:0;border-radius:6px;background:#17494d;color:#fff;cursor:pointer;margin-top:12px}
button:disabled{opacity:.6;cursor:wait}.quiet{background:none;color:#0f6068;text-decoration:underline;padding:10px 0}
.row{display:flex;gap:18px;align-items:center;flex-wrap:wrap;justify-content:space-between}
.note{background:#fdf0d5;color:#7a4d00;padding:10px 14px;border-radius:6px;margin:12px 0}
:focus-visible{outline:3px solid #e0a530;outline-offset:2px}
"""


def page(body, status=200):
    return HTMLResponse(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,">
<title>Interview Luke Harmon</title><style>{STYLE}</style></head><body><main>{body}</main></body></html>""", status)


def note(text):
    return f'<p class="note" role="alert">{escape(text)}</p>' if text else ""


def call_page(call, message="", draft="", status=200):
    state, turns = pack(call), call["turns"]
    left = MAX_QUESTIONS - len(turns)
    said = "".join(f'<div class="turn you"><b>{escape(call["name"])}</b>{escape(q)}</div>'
                   f'<div class="turn luke"><b>Luke</b>{escape(a)}</div>' for q, a in turns)
    if left:
        form = f"""{note(message)}<form method="post" action="/ask" id="ask"><input type="hidden" name="state" value="{state}">
<label for="q">Your question</label><textarea id="q" name="question" rows="3" maxlength="{MAX_LENGTH}" required autofocus>{escape(draft)}</textarea>
<div class="row"><button>Ask Luke</button><span class="soft">{left} question{"s" if left != 1 else ""} left</span></div></form>"""
    else:
        form = f'<div class="turn luke"><b>Luke</b>{escape(CLOSING)}</div>'
    save = f"""<form method="post" action="/transcript"><input type="hidden" name="state" value="{state}">
<button class="quiet">Download the transcript</button></form>""" if turns else ""
    return page(f"""<h1>Call with Luke Harmon</h1>
<p class="soft">Executive Director, Brightwater Children's Trust. Luke is played by AI.</p>
<div class="turn luke"><b>Luke</b>{escape(OPENING)}</div>{said}{form}{save}<script>
const s={json.dumps(state)};try{{localStorage.setItem('luke_call',s)}}catch(e){{}}
const f=document.getElementById('ask');
if(f){{f.scrollIntoView({{block:'end'}});f.addEventListener('submit',()=>{{const b=f.querySelector('button');b.disabled=true;b.textContent='Luke is answering...'}});
f.q.addEventListener('keydown',e=>{{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){{e.preventDefault();f.requestSubmit()}}}})}}
</script>""", status)


def start_page(message="", status=200):
    return page(f"""<h1>Interview Luke Harmon</h1>
<p class="soft">Read the client brief first. You have up to {MAX_QUESTIONS} questions, and most people need 10 to 15.</p>
{note(message)}<form method="post" action="/start"><label for="n">Your name</label><input id="n" name="name" maxlength="60" required>
<label for="p">Course password</label><input id="p" name="password" type="password" required><button>Start the call</button></form>
<form method="post" action="/resume" id="resume" hidden><input type="hidden" name="state"><button class="quiet">Go back to the call you started on this computer</button></form>
<p class="soft">Luke is played by AI, and your questions are sent to Claude. Please don't share personal information. Your transcript is part of what you hand in.</p>
<script>try{{const s=localStorage.getItem('luke_call'),f=document.getElementById('resume');if(s){{f.state.value=s;f.hidden=false}}}}catch(e){{}}</script>""", status)


EXPIRED = "That call can't be opened any more. Please start a new one."


@app.get("/")
def home():
    return start_page()


@app.post("/start")
def start(name: str = Form(), password: str = Form()):
    if not hmac.compare_digest(password.encode(), PASSWORD.encode()):
        return start_page("That password isn't right.", 403)
    name = " ".join(name.split())[:60] or "Learner"
    return call_page({"name": name, "date": str(datetime.date.today()), "turns": []})


@app.post("/resume")
def resume(state: str = Form()):
    call = unpack(state)
    return call_page(call) if call else start_page(EXPIRED, 400)


@app.post("/ask")
def ask(state: str = Form(), question: str = Form("")):
    call = unpack(state)
    if not call:
        return start_page(EXPIRED, 400)
    question = question.strip()[:MAX_LENGTH]
    if not question or len(call["turns"]) >= MAX_QUESTIONS:
        return call_page(call)
    try:
        call["turns"].append([question, ask_luke(call["turns"], question)])
    except Unavailable as e:
        return call_page(call, str(e), question, 503)
    return call_page(call)


@app.post("/transcript")
def transcript(state: str = Form()):
    call = unpack(state)
    if not call:
        return start_page(EXPIRED, 400)
    ended = len(call["turns"]) >= MAX_QUESTIONS
    # A learner's distress is private, so it is left out of the file they hand in.
    call["turns"] = [t for t in call["turns"] if not t[1].startswith(PAUSE)]
    lines = [f"# Interview with Luke Harmon\n\n**Interviewer:** {call['name']}  \n**Date:** {call['date']}  \n"
             f"**Questions asked:** {len(call['turns'])}\n\nLuke was played by AI.\n", f"**Luke:** {OPENING}\n"]
    for q, a in call["turns"]:
        lines += [f"**{call['name']}:** {q}\n", f"**Luke:** {a}\n"]
    if ended:
        lines.append(f"**Luke:** {CLOSING}\n")
    lines.append("---\n\n## The problem in my own words\n\n(Write three or four sentences here.)\n")
    return Response("\n".join(lines), media_type="text/markdown; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="interview.md"'})


@app.get("/health")
def health():
    return {"ok": True, "live": bool(os.getenv("ANTHROPIC_API_KEY"))}
