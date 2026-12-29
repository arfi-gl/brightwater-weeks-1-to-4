"""Makes up donors for your tests. Supplied, so you shouldn't need to change it. No Claude key or database is used."""
import os
import sys
import tempfile
from pathlib import Path

CRM = Path(__file__).resolve().parent.parent / "crm"
if "app" not in sys.modules:
    for name in ("DATABASE_URL", "ANTHROPIC_API_KEY", "DONORBASE_EXTENSIONS"):
        os.environ.pop(name, None)
    os.environ.update(DONORBASE_PASSWORD="test", DONORBASE_EDITING="on", DONORBASE_LOCAL=str(Path(tempfile.mkdtemp()) / "test.sqlite"))
    sys.path[:0] = [str(CRM), str(CRM / "extensions")]

from follow_up_list import checks, rules  # noqa: E402

TODAY = "2026-11-30"
STAFF = [dict(id=i, name=n, role="", active=a, left_on=None if a else "2026-03-13") for i, n, a in (
    ("s_ben", "Ben Adeyemi", 1), ("s_carla", "Carla Mendes", 1), ("s_grace", "Grace Liu", 1), ("s_peter", "Peter Owusu", 0))]


def donor(id, gifts=(), contacts=(), monthly=None, owner="s_ben", **other):
    """One made-up person.

    gifts      [(date, dollars, thanked_on or None)], or add a status: ("2026-11-05", 45, None, "failed")
    contacts   [(date, kind)], such as ("2026-11-19", "mass_email") or ("2026-08-01", "call")
    monthly    "active" or "failing", if they give every month
    owner      who looks after them now, or None
    other      any column in the donors table, such as do_not_contact=1 or email="a@example.org"
    """
    row = {**dict(id=id, donor_type="individual", first_name=f"First{id}", last_name=f"Last{id}", org_name=None, email=f"{id}@example.org",
                  city=f"Town{id}", state="OH", country="US", care_level="standard", do_not_contact=0, email_opt_out=0, portfolio_owner=owner,
                  source="Website", is_sponsor=int(bool(monthly)), first_gift_date=min((g[0] for g in gifts), default=None), created_at="2020-01-01"), **other}
    return dict(
        donors=[row],
        gifts=[dict(id=f"g_{id}_{n}", donor_id=id, amount=round(g[1] * 100), gift_date=g[0], fund="general", channel="online", status=g[3] if len(g) > 3 else "posted",
                    recurring_plan_id=None, is_capital=0, daf_advisor_id=None, thank_you_sent_on=g[2], notes=None) for n, g in enumerate(gifts)],
        contacts=[dict(id=f"c_{id}_{n}", donor_id=id, staff_id="s_ben", contact_date=day, contact_type=kind, campaign=None, notes=None) for n, (day, kind) in enumerate(contacts)],
        recurring_plans=[dict(id=f"rp_{id}", donor_id=id, amount=4500, frequency="monthly", status=monthly, started_on="2024-01-05",
                              last_failed_on="2026-11-05" if monthly == "failing" else None)] if monthly else [],
        portfolio_assignments=[dict(donor_id=id, staff_id=owner, start_date="2026-01-01", end_date=None)] if owner else [])


def follow_ups(*people):
    """Runs your rules on these people. Returns your list."""
    tables = {t: [row for p in people for row in p[t]] for t in ("donors", "gifts", "contacts", "recurring_plans", "portfolio_assignments")}
    return rules.follow_ups({**tables, "staff": [dict(s) for s in STAFF]}, TODAY)


def problems_with(text, reason="not thanked", facts=None, **donor_columns):
    """Runs your before_approval() on a letter to First1. Returns the problems it finds."""
    person = donor("1", **donor_columns)["donors"][0]
    letter = dict(id="x", donor_id="1", reason=reason, facts=facts or {"first name": "First1", "gift": "$50.00 on 20 October 2026"}, gift_ids=[], status="draft", text=text)
    return checks.before_approval({**person, "name": "First1 Last1"}, letter)
