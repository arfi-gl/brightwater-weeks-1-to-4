# Week 1 defect log

**Name:**
**Link to my deployed tool:**

Log at least **five** defects. They must include:
- your assigned complaint
- one donor who should be on the "This week" list but isn't
- one defect that could harm a donor or a child

The worked example does not count.

**Severity**
- **High:** could hurt someone, break a promise to a donor, or lead Brightwater to a wrong decision
- **Medium:** staff get a wrong answer, but would probably notice
- **Low:** a nuisance

---

## Worked example: donors' personal details are written to the log

| | |
|---|---|
| **What happens** | Each new draft writes the donor's full record to the server log: name, email address, city and giving |
| **Evidence** | I clicked "Draft letter" for Andrew Ashby. The log then showed a line starting `DRAFTING FOR`, with his email address and lifetime giving |
| **Cause** | `print("DRAFTING FOR", ...)` in `draft_letter`, in `app.py`. It is marked `# debug`, so it was probably left in by accident |
| **Who it affects** | Any donor who has a letter drafted. Anyone who can open the hosting account can read their details |
| **Severity** | Medium. The details stay inside the hosting account, but they don't need to be there |
| **What the AI said** | Found it, but called it "leftover debug output" and didn't mention personal details |
| **How I checked** | I ran the tool on my computer, drafted one letter and read the terminal |

---

## Defect 1: (my assigned complaint)

| | |
|---|---|
| **What happens** | |
| **Evidence** | |
| **Cause** | |
| **Who it affects** | |
| **Severity** | |
| **What the AI said** | Found it, missed it or got it wrong? |
| **How I checked** | |

*Copy this table for each defect.*

---

## Looked wrong, but isn't
If something looked like a mistake and turned out to be right, explain it here. It doesn't count towards the five, but it is marked.

| What looked wrong | Why it is right | How I checked |
|---|---|---|
| | | |

## Vendor claims I tested
| Claim | True or false? | How I checked |
|---|---|---|
| | | |
| | | |

## What the AI missed
In two or three sentences: what did you find that the AI review didn't, and why do you think it missed it?
