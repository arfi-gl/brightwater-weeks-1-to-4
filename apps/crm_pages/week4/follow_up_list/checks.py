"""Our finished version. Course team only."""
import re

MONEY = re.compile(r"\$\s?([\d,]+(?:\.\d\d)?)")
CHILD = re.compile(r"\b(sponsored child|little (boy|girl)|your child|(he|she) is (now )?(\w+ )?years old|named [A-Z]\w+)\b", re.I)
ASK = re.compile(r"\b(donate again|give (more|again)|increas\w+ your|larger gift|another gift|consider (giving|a gift|doubling))\b", re.I)


def amounts(text):
    return {float(a.replace(",", "")) for a in MONEY.findall(text)}


def may_contact(donor):
    return ["This donor has asked not to be contacted."] if donor["do_not_contact"] else []


def before_approval(donor, letter):
    text, facts = letter["text"], " ".join(str(v) for v in letter["facts"].values())
    problems = may_contact(donor)
    if extra := amounts(text) - amounts(facts):
        problems.append("It mentions an amount that isn't in the facts: " + ", ".join(f"${a:,.2f}" for a in sorted(extra)))
    if CHILD.search(text):
        problems.append("It seems to mention a child. Letters must not, until Mercy has checked it.")
    if ASK.search(text):
        problems.append("It seems to ask for money.")
    if donor["first_name"] not in text:
        problems.append("It doesn't use the donor's first name.")
    return problems


def before_sending(donor, letter, sent_by):
    problems = may_contact(donor)  # again: things change between approving a letter and sending it
    if sent_by == "email" and donor["email_opt_out"]:
        problems.append("This donor has opted out of email. Send it by post.")
    return problems
