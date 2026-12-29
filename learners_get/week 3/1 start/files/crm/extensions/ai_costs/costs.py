"""What the AI costs, and what Brightwater gets for it. You write this file."""

# How many letters does Brightwater need in a normal month? Work it out from the records, and say how in your note.
LETTERS_A_MONTH = None

# Rows of timings.csv that shouldn't be counted, and why: {"t01": "the reason"}
LEAVE_OUT = {}


def call_cost(call, prices):
    """The cost of one AI call in dollars, or None if the model isn't in prices.

    call      {"model": "claude-opus-5-6", "input_tokens": 350, "output_tokens": 200, ...}
    prices    {"claude-opus-5-6": {"input": 4.0, "output": 20.0}, ...}   dollars for a MILLION tokens
    """
    return None


def summary(calls, letters, timings, prices, letters_a_month):
    """Return the five figures the page shows. Leave out any you can't work out yet.

    calls     every AI call so far
    letters   every letter, each with a "status": draft, approved, rejected or sent
    timings   the rows of timings.csv, all as text
    """
    return {
        # "cost_per_sent_letter": dollars. Rejected letters cost money too
        # "minutes_by_hand": staff minutes for each letter sent, without the page
        # "minutes_with_page": staff minutes for each letter sent, with the page
        # "hours_saved_a_month":
        # "ai_cost_a_month": dollars
    }
