"""Our finished version. Course team only."""
from datetime import date

NAMES = {"s_ben": "Ben Adeyemi", "s_carla": "Carla Mendes", "s_grace": "Grace Liu"}


def facts_for(donor, item, records):
    long = lambda iso: f"{date.fromisoformat(iso).day} {date.fromisoformat(iso):%B %Y}"
    facts = {"first name": donor["first_name"], "purpose": "say thank you" if item["reason"] == "not thanked" else "offer help",
             "signed by": NAMES[item["owner_id"]]}
    if item["reason"] == "not thanked":
        gifts = [g for g in records["gifts"] if g["id"] in item["gift_ids"]]
        facts["gifts to thank them for"] = "; ".join(f"${g['amount'] / 100:,.2f} on {long(g['gift_date'])}" for g in gifts)
    else:
        plan = next(p for p in records["recurring_plans"] if p["donor_id"] == donor["id"] and p["status"] == "failing")
        facts["monthly gift"] = f"${plan['amount'] / 100:,.2f}"
        facts["last payment that didn't go through"] = long(plan["last_failed_on"])
    return facts


SYSTEM = """You write short letters to donors for Brightwater Children's Trust, which runs a children's home in Zambia. \
A member of staff checks each letter and sends it.

Use only the facts you are given. If something isn't there, leave it out. Never mention a child or tell a story about one. \
Never ask for money, or for a bigger gift. Don't say what a gift paid for, because we don't know.

If the purpose is to say thank you, thank them for the gift, with its amount and date. \
The thank-you is always late, so say sorry for that once, without giving a reason.
If the purpose is to offer help, say gently that the payment didn't go through, that this happens often, and that pausing or \
stopping is completely fine. Don't guess at a reason, or say \
whether they need to do anything. Offer a call.

Write 60 to 120 words of plain, warm English. Start with "Dear [first name]," and end with "[signed by]" on a line of its own. \
Write both exactly like that, with the square brackets: the CRM fills them in. Return only the letter."""
KEPT_HERE = ("first name", "signed by")  # Claude can write the letter without knowing who it is to


def instructions(facts):
    return SYSTEM, "Write this letter.\n\n" + "\n".join(f"{k}: {v}" for k, v in facts.items() if k not in KEPT_HERE)


def finish(text, facts):
    """Runs on the letter when it comes back, before anyone sees it."""
    for name in KEPT_HERE:
        text = text.replace(f"[{name}]", facts[name])
    return text
