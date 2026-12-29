# Week 2: "Who should I follow up with this week, and why?"

This week you build your first feature inside the client's own system. Plan for about **5.75 hours**.

Start with [Luke's message](luke_message.md) and [what his team said](staff_replies.md).

**In the records, today is still Monday 30 November 2026.** The CRM treats that as today.

## What to do
| Step | Time | What you do |
|---|---|---|
| 1 | 50 min | Decide what you're building in `week02/scope.md`. Then write the rules in plain words and work out five donors by hand, in `week02/rules.md` |
| 2 | 1 hour | Run the CRM on your computer and put your own copy online, using the [setup guide](setup_guide.md) |
| 3 | 1 hr 30 | Build the follow-up list |
| 4 | 1 hr 15 | Write the AI letters, and the checks that stop a bad one |
| 5 | 20 min | Write tests for three Week 1 defects you've fixed |
| 6 | 30 min | On day 4, something will change. Deal with it |
| 7 | 20 min | Reply to Luke, run the self-check, make your zip and hand it in |

## Step 1: agree it, then do it by hand
**Start with `scope.md`.** Say what is in this version, what isn't, and how you'll know it's done. Then answer the question clients ask most: how much should the AI decide for itself?

**Next, the rules.** Use DonorBase to find **five donors who need follow-up**, before you write any code. Cover all four reasons. Your finished page should agree with you. Where it doesn't, find out which of you is wrong.

## Steps 3 and 4: three files to write
The page and its buttons are ready, in `crm/extensions/follow_up_list/`. It's empty until you write:

| File | What it decides |
|---|---|
| `rules.py` | Who is on the list, why, in what order, and who should do it |
| `letters.py` | Which facts the AI gets, and what it's told |
| `checks.py` | What stops a letter being approved or sent |

`crm/extensions/recent_large_gifts/` is a small finished example, if you'd like to see how a page is made.

- **Remember what went wrong in Week 1.** The records haven't changed.
- **Letters are for two reasons only:** a gift that wasn't thanked, and a failed payment. The others get a call or a check-in.
- **Finish step 4 before day 4.** The change that arrives that day needs your letters and checks to be working. If you finish early, press "My letters work" in the portal and it will arrive sooner.
- **Keep your first letter, even if it's bad.** Then improve it:
  1. Draft a letter with your *first* instructions. Compare every sentence with the facts beside it. What is made up, missing or badly put?
  2. Copy it into `week02/letters.md`, say what is wrong with it, then reject it in the CRM.
  3. Improve `letters.py` and draft a letter to the same donor again. Approve it when it's right, and copy that one in too.
- **The AI gets a second try.** If your `before_approval` finds a problem, the CRM sends your reason back to the AI and asks once more. The letter's page tells you when that has happened. So write reasons it can act on: "It mentions $500, which isn't in the facts" beats "Bad amount".
- **Read every letter after that.** Your checks won't catch everything.
- Nothing is sent from the CRM. Staff send the letter themselves, then mark it as sent.

## Step 5: prove it stays fixed
In Week 1 you listed what was wrong with the vendor's tool. Write short tests in `week02/test_my_fixes.py` for the ones your version fixes. **Write at least three**, and choose the ones that would do most harm if they came back. The file has an example, and `helpers.py` makes up donors for you.

```sh
uv run week02/test_my_fixes.py
```

A good test **fails on the vendor's tool and passes on yours**. The self-check tries both. In Week 7 these tests will guard your CRM every time you change it.

## What to hand in
| File in your repo | What it holds |
|---|---|
| `week02/scope.md` | What's in, what's out, and how much the AI decides |
| `week02/rules.md` | Your rules, your five donors and the link to your CRM |
| `crm/extensions/follow_up_list/` | Your three files |
| `week02/test_my_fixes.py` | At least three tests, one for each defect |
| `week02/letters.md` | Your first letter and what was wrong with it, what you changed in `letters.py`, and the improved letter you approved |
| `week02/midweek.md` | What changed on day 4, what your CRM did and what you did about it |

**Your note to Luke:** reply to his email in the portal. Less than a page: who goes first, who has to wait, and what your page can't do.

**Before you hand in, save your finished work to GitHub** with the same three commands as in step 1 of the [setup guide](setup_guide.md). Your online CRM then updates by itself in a few minutes. Check that your follow-up list shows there too. Then go to **Hand in** in the portal. It puts these files and your note into one zip, which you **upload to Olympus**.

## Using AI
Use it as much as you like, and say where you did. It will write `rules.py` quickly and sound sure about it. **Your five donors are how you find out whether it's right.**
