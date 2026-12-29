"""Our finished version. Course team only."""
from collections import defaultdict
from datetime import date

PERSONAL = {"call", "meeting", "email", "letter"}  # not mass emails, imports or unanswered calls
SHORT = {"Pat": "Patricia", "Tom": "Thomas", "Liz": "Elizabeth", "Joe": "Joseph"}
STEP = {"not thanked": "letter", "payment failed": "letter", "second gift": "call", "usual date passed": "check-in"}


def days_between(earlier, later):
    return (date.fromisoformat(later) - date.fromisoformat(earlier)).days


def same_person(donors):
    """{donor_id: the id used for that person}. Two records match on email, or on surname, city and first name."""
    seen, out = {}, {}
    for d in sorted(donors, key=lambda d: d["id"]):
        first = SHORT.get(d["first_name"], d["first_name"])
        keys = [("name", first, d["last_name"], d["city"])] + ([("email", d["email"].lower())] if d["email"] else [])
        main = next((seen[k] for k in keys if k in seen), d["id"])
        out[d["id"]] = main
        for k in keys:
            seen.setdefault(k, main)
    return out


def reason_for(once, plans, last_contact, as_of):
    """once: received one-off gifts, oldest first. Returns (reason, why, gifts) or None."""
    ago = lambda day: days_between(day, as_of)
    spoken_since = lambda day: last_contact and last_contact >= day
    waiting = [g for g in once if not g["thank_you_sent_on"] and 14 < ago(g["gift_date"]) <= 90
               and (g["amount"] >= 100000 or g is once[0])]
    if waiting:
        g = waiting[0]
        first = "First gift: " if g is once[0] else ""
        return "not thanked", f"{first}${g['amount'] / 100:,.0f} on {g['gift_date']}, no thank-you after {ago(g['gift_date'])} days", waiting
    failing = [p for p in plans if p["status"] == "failing" and not spoken_since(p["last_failed_on"])]
    if failing:
        return "payment failed", f"Monthly ${failing[0]['amount'] / 100:,.0f} last failed on {failing[0]['last_failed_on']}", []
    if len(once) == 2 and ago(once[1]["gift_date"]) <= 60 and not spoken_since(once[1]["gift_date"]):
        return "second gift", f"Gave again on {once[1]['gift_date']}, after a first gift on {once[0]['gift_date']}", []
    if last_contact and ago(last_contact) <= 30:
        return None
    for g in once:
        late = ago(g["gift_date"]) - 365
        near = lambda years: any(abs(days_between(x["gift_date"], g["gift_date"]) - 365 * years) <= 30 for x in once)
        if 30 < late <= 120 and near(1) and near(2) and not any(ago(x["gift_date"]) <= late + 45 for x in once):
            return "usual date passed", f"Usually gives around {g['gift_date'][5:]}; {late} days late this year", []
    return None


def follow_ups(records, as_of):
    who = same_person([d for d in records["donors"] if d["donor_type"] == "individual"])
    people = defaultdict(lambda: dict(rows=[], once=[], plans=[], contacts=[]))
    for d in records["donors"]:
        if d["id"] in who:
            people[who[d["id"]]]["rows"].append(d)
    for g in records["gifts"]:
        if g["donor_id"] in who and g["status"] == "posted" and not g["recurring_plan_id"]:
            people[who[g["donor_id"]]]["once"].append(g)
    for p in records["recurring_plans"]:
        if p["donor_id"] in who:
            people[who[p["donor_id"]]]["plans"].append(p)
    for c in records["contacts"]:
        if c["donor_id"] in who and c["contact_type"] in PERSONAL:
            people[who[c["donor_id"]]]["contacts"].append(c["contact_date"])
    active = {s["id"] for s in records["staff"] if s["active"]}
    owners = {who.get(a["donor_id"]): a["staff_id"] for a in records["portfolio_assignments"]
              if not a["end_date"] and a["staff_id"] in active}

    found = []
    for person, p in people.items():
        if any(d["do_not_contact"] for d in p["rows"]):
            continue
        once = sorted(p["once"], key=lambda g: (g["gift_date"], g["id"]))
        hit = reason_for(once, p["plans"], max(p["contacts"], default=None), as_of)
        if hit:
            reason, why, gifts = hit
            # thanks first, first-time givers ahead of others; then families in difficulty; then second gifts; then the rest
            rank = {"not thanked": 0 if why.startswith("First") else 1, "payment failed": 2, "second gift": 3, "usual date passed": 4}[reason]
            found.append((rank, -sum(g["amount"] for g in once), dict(
                donor_id=person, reason=reason, next_step=STEP[reason], owner_id=owners.get(person), why=why,
                gift_ids=[g["id"] for g in gifts])))
    items = [i for *_, i in sorted(found, key=lambda f: (f[0], f[1], f[2]["donor_id"]))]

    # donors nobody looks after go to whoever has the shortest list
    load = {s: sum(i["owner_id"] == s for i in items) for s in ("s_ben", "s_carla", "s_grace")}
    for i in items:
        if not i["owner_id"]:
            i["owner_id"] = min(load, key=load.get)
            load[i["owner_id"]] += 1
    return items
