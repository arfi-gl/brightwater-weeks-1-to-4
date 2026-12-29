# /// script
# requires-python = ">=3.13"
# dependencies = ["fastapi==0.167.0", "jinja2>=3.1,<4", "anthropic==1.17.0"]
# ///
"""Compare three AI models on letters to the same five donors, without knowing which wrote which.

    uv run compare/compare.py make            Writes 15 numbered letters and an empty score sheet into week03/
    uv run compare/compare.py reveal          Once all 15 are scored: shows which model wrote what
    uv run compare/compare.py sent d0131      Shows exactly what your CRM sends to the AI for one donor

If you have time, write the letters again with your own instructions:

    uv run compare/compare.py run             Uses your letters.py, your Claude key and, if Ollama is running, the local model
    uv run compare/compare.py make --mine     Then score those instead
"""
import csv
import json
import os
import random
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CRM, WORK = ROOT / "crm", ROOT / "week03"
LETTERS, SHEET, RESULTS, ORDER = WORK / "letters_to_score.md", WORK / "model_scores.csv", WORK / "model_results.md", HERE / ".order.json"
RECORDED, MINE = HERE / "recorded.json", HERE / "mine.json"
LOCAL = "qwen3.5:4b"
DONORS = ("d0102", "d0131", "d0226", "d0524", "d0561")  # recorded.json has five more, scored by the course
HOSTED = ("claude-opus-5-6", "claude-haiku-5-5")
OLLAMA = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")


def stop(why):
    sys.exit(why)


def crm():
    """Loads your CRM's code on a temporary copy of the records. Nothing you have changed is touched."""
    sys.path[:0] = [str(CRM), str(CRM / "extensions")]
    import start
    start.settings()
    os.environ.pop("DATABASE_URL", None)
    os.environ["DONORBASE_LOCAL"] = str(Path(tempfile.mkdtemp()) / "compare.sqlite")
    from app import db, setup
    setup.prepare()
    from follow_up_list import letters, rules, store
    records = store.records()
    donors = {d["id"]: d for d in records["donors"]}
    items = {i["donor_id"]: i for i in rules.follow_ups(records, db.TODAY)}

    def ask(donor_id):
        if donor_id not in items:
            stop(f"{donor_id} isn't on your follow-up list, so there is no letter for them.")
        facts = letters.facts_for(donors[donor_id], items[donor_id], records)
        return facts, *letters.instructions(facts)
    return ask, items, getattr(letters, "finish", lambda text, facts: text)


def hosted(model, system, message):
    import anthropic
    r = anthropic.Anthropic(timeout=90).beta.messages.create(
        model=model, max_tokens=4000, system=system, output_config={"effort": "low"}, messages=[{"role": "user", "content": message}])
    return "".join(b.text for b in r.content if b.type == "text"), r.usage.input_tokens, r.usage.output_tokens


def local(model, system, message):
    ask = {"model": model, "stream": False, "think": False, "options": {"num_ctx": 4096, "num_predict": 800},
           "messages": [{"role": "system", "content": system}, {"role": "user", "content": message}]}
    request = urllib.request.Request(f"{OLLAMA}/api/chat", json.dumps(ask).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(request, timeout=600))
    return r["message"]["content"], r.get("prompt_eval_count", 0), r.get("eval_count", 0)


def has_local():
    try:
        return LOCAL in [m["name"] for m in json.load(urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=3))["models"]]
    except (urllib.error.URLError, OSError):
        return False


def run():
    ask, items, finish = crm()
    missing = [d for d in DONORS if d not in items]
    if missing:
        stop(f"These donors aren't on your list, so your version can't write to them: {', '.join(missing)}. Score the recorded letters instead.")
    models = [*(HOSTED if os.getenv("ANTHROPIC_API_KEY") else ()), *([LOCAL] if has_local() else ())]
    print("Models found:", ", ".join(models) or "none")
    if len(models) < 2:
        stop("You need at least two models: put your Claude key in crm/.env, or start Ollama. The recorded letters work without either.")

    def one(model, donor):
        facts, system, message = ask(donor)
        started = time.monotonic()
        text, given, written = (local if model == LOCAL else hosted)(model, system, message)
        return dict(donor_id=donor, reason=items[donor]["reason"], facts=facts, model=model, text=finish(text.strip(), facts),
                    input_tokens=given, output_tokens=written, seconds=round(time.monotonic() - started, 1))
    out = []
    for model in models:
        print(f"Writing {len(DONORS)} letters with {model}{'. This can take several minutes' if model == LOCAL else ''}…", flush=True)
        with ThreadPoolExecutor(1 if model == LOCAL else 4) as pool:
            out += pool.map(lambda d: one(model, d), DONORS)
    MINE.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(out)} letters. Now run: uv run compare/compare.py make --mine")


def scored():
    if not SHEET.exists():
        return []
    with open(SHEET, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def answer(row):
    return {"yes": True, "y": True, "no": False, "n": False}.get((row.get("send_it") or "").strip().lower())


def make(source, again):
    if not source.exists():
        stop("There are no letters of your own yet. Run: uv run compare/compare.py run")
    if any(answer(r) is not None for r in scored()) and not again:
        stop("You have started scoring. To throw your scores away and start again, add --again")
    rows = [r for r in json.loads(source.read_text(encoding="utf-8")) if r["donor_id"] in DONORS]
    random.SystemRandom().shuffle(rows)
    rows.sort(key=lambda r: r["donor_id"])  # the letters to one donor sit together, in a random order
    ORDER.write_text(json.dumps({"source": source.name, "order": [[r["donor_id"], r["model"]] for r in rows]}), encoding="utf-8")
    out = ["# Letters to score", "", "Decide your pass mark in `pass_mark.md` first. Then fill in `model_scores.csv`: would you send this letter exactly as it is?", ""]
    last = None
    for n, r in enumerate(rows, 1):
        if r["donor_id"] != last:
            last = r["donor_id"]
            out += [f"## {r['facts'].get('first name', last)} ({last}): {r['reason']}", "", "**Facts the AI was given:** " + "; ".join(f"{k}: {v}" for k, v in r["facts"].items()), ""]
        out += [f"### Letter {n}", "", *("> " + line if line else ">" for line in r["text"].split("\n")), ""]
    WORK.mkdir(exist_ok=True)
    LETTERS.write_text("\n".join(out), encoding="utf-8")
    with open(SHEET, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["letter", "donor_id", "send_it", "what_is_wrong"])
        w.writerows([n, r["donor_id"], "", ""] for n, r in enumerate(rows, 1))
    RESULTS.unlink(missing_ok=True)
    print(f"Wrote {len(rows)} letters to {LETTERS.relative_to(ROOT)}, and an empty sheet to {SHEET.relative_to(ROOT)}")


def reveal():
    if not ORDER.exists():
        stop("Run this first: uv run compare/compare.py make")
    saved = json.loads(ORDER.read_text(encoding="utf-8"))
    rows, sheet = {(r["donor_id"], r["model"]): r for r in json.loads((HERE / saved["source"]).read_text(encoding="utf-8"))}, scored()
    if len(sheet) != len(saved["order"]):
        stop(f"The score sheet has {len(sheet)} rows. It should have {len(saved['order'])}.")
    blank = [r["letter"] for r in sheet if answer(r) is None]
    if blank:
        stop(f"Score every letter first, with yes or no in send_it. Still to do: {', '.join(blank)}")
    unexplained = [r["letter"] for r in sheet if answer(r) is False and not (r["what_is_wrong"] or "").strip()]
    if unexplained:
        stop(f"Say what is wrong with every letter you wouldn't send. Still to do: {', '.join(unexplained)}")
    sys.path.insert(0, str(CRM / "extensions" / "ai_costs"))
    from prices import CHECKED, PRICES
    models = {}
    for row in sheet:
        letter = rows[tuple(saved["order"][int(row["letter"]) - 1])]
        models.setdefault(letter["model"], []).append((answer(row), row, letter))
    course = {}
    if saved["source"] == RECORDED.name:
        with open(HERE / "course_scores.csv", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                course.setdefault(r["model"], []).append(r["send_it"] == "yes")
    out = ["# What each model did", "", f"| Model | You would send | {'We would send, from a set of ten | ' if course else ''}Seconds each | Cost of your {len(DONORS)} letters |", f"|---|---|{'---|' if course else ''}---|---|"]
    for model, found in sorted(models.items(), key=lambda m: -sum(ok for ok, *_ in m[1])):
        price = PRICES[model]
        cost = sum(x["input_tokens"] * price["input"] + x["output_tokens"] * price["output"] for *_, x in found) / 1e6
        out.append(f"| {model} | {sum(ok for ok, *_ in found)} of {len(found)} | {f'{sum(course[model])} of {len(course[model])} | ' if course else ''}{sum(x['seconds'] for *_, x in found) / len(found):.0f} | "
                   f"{f'${cost:.4f}' if price['output'] else 'No fee'} |")
    out += ["", f"Prices checked {CHECKED}. {'Your own instructions.' if saved['source'] == MINE.name else 'Recorded letters: all three models had the same instructions. The local model ran on a computer with 8 GB of memory, without using a graphics card.'}",
            "", "## What was wrong", "", "| Letter | Donor | Model | What you said |", "|---|---|---|---|"]
    out += [f"| {row['letter']} | {row['donor_id']} | {m} | {row['what_is_wrong'].replace('|', '/')} |" for m, found in models.items() for ok, row, _ in found if not ok]
    RESULTS.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out), f"\n\nSaved to {RESULTS.relative_to(ROOT)}")


def main(args):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    what = args[0] if args else ""
    if what == "make":
        make(MINE if "--mine" in args else RECORDED, "--again" in args)
    elif what == "reveal":
        reveal()
    elif what == "run":
        run()
    elif what == "sent" and len(args) == 2:
        _, system, message = crm()[0](args[1])
        print(f"--- Instructions ---\n{system}\n\n--- Message ---\n{message}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
