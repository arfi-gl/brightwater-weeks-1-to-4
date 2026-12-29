"""The call with Luke. His character, his rules and the second check on his replies are the ones in luke_chat/."""
import importlib.util
import threading
from pathlib import Path

from . import db
from .course import happened, log, now, text

_spec = importlib.util.spec_from_file_location("luke_chat_app", Path(__file__).resolve().parent.parent / "content/luke/app.py")
chat = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(chat)
FEWEST = 5  # questions before a learner can finish
_busy, _lock, _lines = set(), threading.Lock(), threading.Semaphore(20)


def turns(person_id):
    return db.query("select n, question, answer from turns where person_id = ? order by n", (person_id,))


def finished(person_id):
    return bool(db.one("select 1 as x from events where person_id = ? and name = 'interview'", (person_id,)))


def ask(person_id, question):
    """Returns a reply to show once and never save (a learner in distress), or None. Raises chat.Unavailable."""
    question = question.strip()[:chat.MAX_LENGTH]
    if not question or finished(person_id):
        return None
    with _lock:
        if person_id in _busy:
            raise chat.Unavailable("Luke is still answering your last question.")
        _busy.add(person_id)
    try:
        said = turns(person_id)
        if len(said) >= chat.MAX_QUESTIONS:
            return None
        if not _lines.acquire(blocking=False):
            raise chat.Unavailable("Luke is on another call. Please try again in a minute.")
        try:
            answer = chat.ask_luke([[t["question"], t["answer"]] for t in said], question)
        finally:
            _lines.release()
        if answer.startswith(chat.PAUSE):
            return answer
        n = len(said) + 1
        db.query("insert into turns (person_id, n, question, answer, at) values (?, ?, ?, ?, ?) on conflict (person_id, n) do nothing", (person_id, n, question, answer, text(now())))
        if n >= chat.MAX_QUESTIONS:
            happened(person_id, "interview")
    finally:
        with _lock:
            _busy.discard(person_id)


def finish(person_id):
    if len(turns(person_id)) >= FEWEST:
        happened(person_id, "interview")
        return True


def reopen(person, by):
    if len(turns(person["id"])) >= chat.MAX_QUESTIONS:
        return False
    db.query("delete from events where person_id = ? and name = 'interview'", (person["id"],))
    log(by, f"Reopened {person['name']}'s call with Luke")
    return True


def transcript(person):
    said = turns(person["id"])
    if not said:
        return ""
    lines = [f"# Interview with Luke Harmon\n\n**Interviewer:** {person['name']}  \n**Questions asked:** {len(said)}\n\nLuke was played by AI.\n", f"**Luke:** {chat.OPENING}\n"]
    for t in said:
        lines += [f"**{person['name']}:** {t['question']}\n", f"**Luke:** {t['answer']}\n"]
    if len(said) >= chat.MAX_QUESTIONS:
        lines.append(f"**Luke:** {chat.CLOSING}\n")
    return "\n".join(lines)
