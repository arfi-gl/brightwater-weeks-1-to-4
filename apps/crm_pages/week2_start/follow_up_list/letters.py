"""What the AI is told. You write this file."""


def facts_for(donor, item, records):
    """Return the only facts the letter may use, as {name: value}. Staff see them beside the letter.

    donor     the donor's row
    item      this donor's row from your follow_ups()
    records   the same tables your rules use
    """
    return {"first name": donor["first_name"]}


def instructions(facts):
    """Return (system, message). system says who Claude is and what it must never do; message asks for this letter."""
    return "", f"Write a letter using these facts: {facts}"
