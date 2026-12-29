"""Who should we follow up with this week, and why? You write this file.

Work out your rules in plain words first, in week02/rules.md.
"""
from datetime import date


def days_between(earlier, later):
    """days_between("2026-11-01", "2026-11-30") is 29."""
    return (date.fromisoformat(later) - date.fromisoformat(earlier)).days


def follow_ups(records, as_of):
    """Return the donors who need follow-up, most important first.

    records   six tables, each a list of rows: donors, gifts, contacts, recurring_plans, portfolio_assignments, staff.
              Open a donor's page in the CRM beside the tables to see what each column means.
              Money is in cents. Dates are text, like "2026-11-30".
    as_of     today's date, as text

    Return a list of rows like this one. The page shows each person their first ten, in your order.
        {"donor_id": "d0001",
         "reason": "not thanked",      # or "payment failed", "second gift", "usual date passed"
         "next_step": "letter",        # or "call", "check-in"
         "owner_id": "s_ben",          # who should do it; None shows under "Nobody"
         "why": "Gave $1,500 on 2 Oct and hasn't been thanked",
         "gift_ids": ["g00001"]}       # the gifts a thank-you letter is for; [] for other reasons

    Later weeks build on this function, so keep its name and what it returns.
    """
    return []
