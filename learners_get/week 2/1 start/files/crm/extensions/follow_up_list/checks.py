"""What stops a letter. You write this file.

Each function returns a list of problems in plain words, for the member of staff to read. An empty list means go ahead.

donor     the donor as the CRM has them at this moment
letter    text, reason, facts (from facts_for), gift_ids, status
"""


def before_approval(donor, letter):
    """Runs as soon as the AI has written a letter, and again when someone clicks Approve.

    If you return a problem, the AI gets one more try and is told what you said. So say what is wrong, in words it can act on.
    """
    return []


def before_sending(donor, letter, sent_by):
    """Runs when someone marks an approved letter as sent. sent_by is "email" or "post"."""
    return []
