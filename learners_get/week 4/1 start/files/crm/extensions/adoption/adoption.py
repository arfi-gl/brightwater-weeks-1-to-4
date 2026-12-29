"""Is anyone using the follow-up page, and is it any good? You write this file.

Two lists come in. Open trial_events.csv and trial_letters.csv beside this file to see real rows.

events    what staff did, oldest first:
          {"at": "2027-01-04 09:12:31", "staff": "Ben Adeyemi", "what": "opened letter", "letter_id": "r01"}
          what is one of: opened list, opened letter, edited, approved, rejected, sent
letters   one row for each letter the AI wrote:
          {"id": "r01", "staff": "Ben Adeyemi", "reason": "not thanked", "status": "sent", "edited": True, "rating": 3, ...}
          status is draft (nobody has decided yet), approved (but not sent), rejected or sent
          rating is a whole number, or None if they skipped it
"""


def is_using(events, letters):
    """One person's events for one week, and the letters they decided that week. Are they using the page?

    Return True or False. This is your definition from week04/definitions.md. Both lists can be empty.
    """
    return None


def adoption(events, letters):
    """Return the figures the page shows. Leave out any you can't work out yet. Use None where there is nothing to count.

    A letter is "decided" once it is approved, sent or rejected. Shares are from 0 to 1.
    """
    return {
        "totals": {
            # "opened": how many people opened the page
            # "written", "sent", "rejected", "waiting": letters. Waiting means still a draft
            # "edited_share": of the letters sent, how many staff changed first
            # "rejected_share": of the letters decided, how many were rejected
            # "average_rating": of the letters that were rated
            # "rated": how many letters were rated
            # "thanked_in_two_weeks": of the "not thanked" letters sent, how many went within 14 days of waiting_since
        },
        "people": [
            # one for everybody in events, such as
            # {"name": "Ben Adeyemi", "days_active": 9, "decided": 16, "sent": 13, "edited": 9, "rejected": 3,
            #  "average_rating": 3.1, "last_decided": "2027-01-15"}
            # days_active counts days with any event. edited counts letters they sent after a change
            # Add any other column you find useful. The page will show it
        ],
    }
