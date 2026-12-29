# Week 4: "Is anyone really using it?"

Staff have had your page for two weeks, and Luke wants to tell the board it's a success. This week you find out whether it is, make it better, and leave it in a state where the team can manage without you. Plan for about **5.75 hours**.

Start with [Luke's message](luke_message.md).

**In your CRM, today is still Monday 30 November 2026.** The trial ran from 4 to 15 January 2027, and its results come in their own files.

## What to do
| Step | Time | What you do |
|---|---|---|
| 1 | 30 min | Add this week's files. Then decide what counts as "using it", **before you look at the results** |
| 2 | 1 hr 40 | Write the sums behind a new page, "Who's using it" |
| 3 | 45 min | Work out what each person really did, and what the trial can't tell you |
| 4 | 1 hour | On day 4, staff will tell you why. Ship one improvement as version 1.2 |
| 5 | 50 min | Write a page for staff and a page for Sam, so they can manage without you |
| 6 | 45 min | Tell Luke what he can say to the board |
| 7 | 15 min | Push, run the self-check, make your zip and hand it in |

## Step 1: decide first, then look
Unzip `week04.zip` into the **top folder** of your repo. It adds new files and doesn't replace any of yours.

**Fill in `week04/definitions.md` now, before you open anything else.** The results are in `trial_events.csv` and `trial_letters.csv`, and the "Who's using it" page shows some of them too. Leave all three until you've finished.

Then save everything to GitHub, as you did last week, and open "Who's using it" in your online CRM.

## Step 2: who's using it
Write `crm/extensions/adoption/adoption.py`. The page shows what your sums return.

| File, in the same folder | What it holds |
|---|---|
| `trial_events.csv` | Each thing staff did: opened the list, opened a letter, changed it, approved, rejected or sent it |
| `trial_letters.csv` | What happened to each letter, with the rating and comment |

- `is_using()` is **your definition** from step 1, in code.
- `adoption()` returns the totals and a row for each person. Add any other column that helps you. The page will show it.
- The results name staff, but no donors.

**Then make it work for real.** The "Show this CRM" button shows your own CRM, but nothing is logged yet. In `crm/extensions/follow_up_list/__init__.py`, add this near the top:

```python
from adoption import log
```

Then call it wherever staff do something, for example when a letter is approved:

```python
log.add(me(request), "approved", letter_id)
```

Use the same words as the trial: `opened list`, `opened letter`, `edited`, `approved`, `rejected`, `sent`. Then use your page for a minute and look at "Show this CRM".

**Last, ask your database directly.** How many letters were opened, how many were approved and how many were sent? Write one query in `week04/funnel.sql`. The biggest drop shows where staff give up. In your online CRM's database, you can run it in the SQL Editor on [neon.com](https://neon.com).

## Step 3: what really happened
Fill in `week04/findings.md`, one person at a time. **Look at what people did as well as what they said.**

- What does each person's average rating hide?
- How long did each letter stay open before somebody decided?
- Your Week 3 note says how many minutes a letter saves. Which of the 40 letters should that count for?
- Go back to your measures in `week01/success_measures.md`. Add a column called `After the trial` and fill in every row. "The trial can't show this" is a fair answer, if you say why.

## Step 5: two pages, for two kinds of reader
**For staff:** Write `week04/staff_guide.md` for Carla, Ben, Grace, and whoever joins next. Say what to do each morning, what to check before approving, what to do when something looks wrong, and what changed in version 1.2. Write it for someone who has never met you.

**Tell them what the page records about them, too.** It has logged who did what since you added `log.add()`, and it shows figures by name. Say what is kept, who can see it and what it's for. Would you be happy to read it about yourself?

**For Sam:** fill in `week04/handover.md`. Whose accounts are the website, the database and the AI in today? What happens to Brightwater if you lose interest, or your card expires?

## Step 6: tell Luke
Reply to his email in the portal, in one page or less. He asked, "Can I say that?" Answer first. Then give him **words he could read out to the board**, and say what should happen next.

Be fair to people. Luke is their manager, and they were honest with you.

## What to hand in
| File in your repo | What it holds |
|---|---|
| `week04/definitions.md` | What counts as using it, written first |
| `crm/extensions/adoption/adoption.py` | Your sums |
| `week04/funnel.sql` | How far letters get |
| `crm/extensions/follow_up_list/` | The log, and version 1.2 |
| `week04/findings.md` | What each person did, and the improvement you chose |
| `week01/success_measures.md` | A new column, `After the trial` |
| `week04/staff_guide.md` | One page for the team |
| `week04/handover.md` | One page for Sam |

**Your note to Luke:** reply to his email in the portal, with what he can say to the board.

Save everything to GitHub, then run the self-check:

```sh
uv run checks/check_week04.py
```

Then go to **Hand in** in the portal. It puts these files and your note into one zip, which you **upload to Olympus**.

**Next week is a break.** There's nothing to do. Make sure your work is pushed before you go.

## Using AI
Use it as much as you like, and say where you did. It can write the sums quickly. It can't tell you what "using it" should mean at Brightwater, so decide that yourself.
