"""Our finished version. Course team only."""
from datetime import datetime

# Thank-yous due (first gifts, and gifts of $1,000 or more) were 15 to 28 in 10 of the last 12 months. October had 72, after an event.
# A new failed payment now and then brings a normal month to about 25.
LETTERS_A_MONTH = 25
LEAVE_OUT = {"t06": "includes Ben's lunch", "t08": "no finishing time"}


def call_cost(call, prices):
    price = prices.get(call["model"])
    if price is None:
        return None
    return (call["input_tokens"] * price["input"] + call["output_tokens"] * price["output"]) / 1_000_000


def minutes_a_letter(timings, how):
    """All the time spent, including rejected letters, shared over the letters that were sent."""
    clock = lambda t: datetime.strptime(t, "%H:%M")
    rows = [t for t in timings if t["how"] == how and t["id"] not in LEAVE_OUT and t["started"] and t["finished"]]
    sent = sum(t["result"] == "sent" for t in rows)
    spent = sum((clock(t["finished"]) - clock(t["started"])).seconds / 60 for t in rows)
    return spent / sent if sent else None


def summary(calls, letters, timings, prices, letters_a_month):
    out = {"minutes_by_hand": minutes_a_letter(timings, "by hand"), "minutes_with_page": minutes_a_letter(timings, "with the page")}
    sent = sum(x["status"] == "sent" for x in letters)
    costs = [call_cost(c, prices) for c in calls]
    if sent and costs and None not in costs:
        out["cost_per_sent_letter"] = sum(costs) / sent
        if letters_a_month:
            out["ai_cost_a_month"] = out["cost_per_sent_letter"] * letters_a_month
    if letters_a_month and out["minutes_by_hand"] is not None and out["minutes_with_page"] is not None:
        out["hours_saved_a_month"] = (out["minutes_by_hand"] - out["minutes_with_page"]) * letters_a_month / 60
    return out
