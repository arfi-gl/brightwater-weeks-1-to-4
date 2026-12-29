"""Luke's chat with saved answers. The real chat app, but replies come from a real test call with Claude on 23 December 2026."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "luke_chat"))
import app as chat  # noqa: E402

SAVED = json.loads((HERE / "luke_recorded.json").read_text(encoding="utf-8"))
SKIP = set("a an the do does did is are was were you your i to of in on at for it this that and what how who have has with about say".split())


def words(text):
    return set(re.findall(r"[a-z']+", text.lower())) - SKIP


def ask_luke(turns, question):
    mine = words(question)
    best = max(SAVED, key=lambda x: len(mine & words(x["question"])) / (len(mine | words(x["question"])) or 1))
    theirs = words(best["question"])
    if question.strip() != best["question"] and (not mine or len(mine & theirs) / len(mine | theirs) < .5):
        raise chat.Unavailable("This tour replays saved answers, and there isn't one for that question. Pick one below. To ask anything, start it with --live-luke.")
    return best["reply"]


def page(body, status=200):
    if 'id="ask"' in body:
        picks = "".join(f'<button type="button" class="pick">{chat.escape(x["question"])}</button>' for x in SAVED if x["topic"] != "paste code")
        body = body.replace("<script>", f"""<details open><summary>Saved questions for this tour</summary><div class="picks">{picks}</div></details>
<style>details{{margin-top:22px}}summary{{cursor:pointer;font-weight:600}}.picks{{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}}
.pick{{margin:0;background:#fff;color:#17494d;border:1px solid #83939b;font-weight:400;text-align:left;padding:7px 12px}}</style><script>
document.querySelectorAll('.pick').forEach(b=>b.onclick=()=>{{const q=document.getElementById('q');q.value=b.textContent;q.focus()}});""", 1)
    return plain(body, status)


plain, chat.page, chat.ask_luke = chat.page, page, ask_luke
app = chat.app
