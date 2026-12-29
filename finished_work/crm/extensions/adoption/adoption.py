"""Is anyone using the follow-up page, and is it any good? Our finished version. Course team only."""
from datetime import date, datetime
from statistics import mean, median

DECIDED = ("approved", "rejected", "sent")


def is_using(events, letters):
    """Decided letters on at least two days that week. Opening the page doesn't count."""
    return len({x["decided_at"][:10] for x in letters}) >= 2


def average(values):
    values = [v for v in values if v is not None]
    return mean(values) if values else None


def share(rows, test):
    return sum(map(test, rows)) / len(rows) if rows else None


def in_time(x):
    return (date.fromisoformat(x["sent_on"]) - date.fromisoformat(x["waiting_since"])).days <= 14


def minutes_open(events):
    """{letter: minutes between first opening it and deciding}."""
    opened, out = {}, {}
    for e in events:
        if e["what"] == "opened letter":
            opened.setdefault(e["letter_id"], e["at"])
        elif e["what"] in ("approved", "rejected") and e["letter_id"] in opened:
            out[e["letter_id"]] = (datetime.fromisoformat(e["at"]) - datetime.fromisoformat(opened[e["letter_id"]])).total_seconds() / 60
    return out


def adoption(events, letters):
    sent = [x for x in letters if x["status"] == "sent"]
    decided = [x for x in letters if x["status"] in DECIDED]
    thanks = [x for x in sent if x["reason"] == "not thanked" and x["waiting_since"]]
    took, people = minutes_open(events), []
    for name in sorted({e["staff"] for e in events}):
        mine = [x for x in decided if x["staff"] == name]
        times = [took[x["id"]] for x in mine if x["id"] in took]
        people.append({
            "name": name, "days_active": len({e["at"][:10] for e in events if e["staff"] == name}), "decided": len(mine),
            "sent": sum(x["status"] == "sent" for x in mine), "edited": sum(x["status"] == "sent" and x["edited"] for x in mine),
            "rejected": sum(x["status"] == "rejected" for x in mine), "average_rating": average(x["rating"] for x in mine),
            "last_decided": max((x["decided_at"][:10] for x in mine), default=None),
            "minutes_open": median(times) if times else None, "open_under_30_seconds": sum(t < 0.5 for t in times)})
    return {"people": people, "totals": {
        "opened": len({e["staff"] for e in events if e["what"].startswith("opened")}), "written": len(letters), "sent": len(sent),
        "rejected": sum(x["status"] == "rejected" for x in letters), "waiting": sum(x["status"] == "draft" for x in letters),
        "edited_share": share(sent, lambda x: x["edited"]), "rejected_share": share(decided, lambda x: x["status"] == "rejected"),
        "average_rating": average(x["rating"] for x in letters), "rated": sum(x["rating"] is not None for x in letters),
        "thanked_in_two_weeks": share(thanks, in_time)}}
