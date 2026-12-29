# Week 3 mentor guide

**Course team only.** Give one hint at a time.

## Before the week
- [ ] Check today's prices against `extensions/ai_costs/prices.py`, and the retention facts in `ANSWER_KEY.md`. Both can change
- [ ] If a price changed, update that file and its date, rebuild the zip and rerun the tests
- [ ] Score a few of the 15 letters yourself, so you know how it feels

## During the week
**The portal sends all of this by itself.** You can change a date, hold something back or send it early on its Timeline page. If the portal is down, send these files through Olympus instead.

| When | What arrives |
|---|---|
| Start | `week03.zip`, and `checkpoint_week02.md` if they don't have it |
| Day 4 | `learner_docs/day4/howard_reply.md` to everyone |
| After the deadline | `checkpoint_week03.md` to everyone |
| Only to learners you choose, from their page in the portal | The files in `finished/` |

**Learners without a working Week 2 list** can still score the recorded letters and write the sums. They need our Week 2 files to see figures on the page.

## Hints
| Stuck on | Hint 1 | Hint 2 |
|---|---|---|
| "All the letters look fine" | Which sentence can't you find in the facts? | Does it say what the gift paid for? Do we know that? |
| Time by hand looks high | Which row takes the longest? | What else happened in that hour? |
| The cost on their page looks high | How many letters did you write, and how many did you send? | Would Brightwater's staff reject as many? |
| A dash on the costs page | Has a letter been marked as sent? | Is every model in the log also in `prices.py`? |
| A normal month | Look at 12 months, not one | What happened in October? |
| Their online CRM has no AI costs page | Did they push the files to GitHub? | What does the Render log say? |
| "Thanking brings more gifts" | Who would you compare thanked donors with? | How many first gifts weren't thanked before September? |
| "no such column: rating" | When was the table made, and by which version? | What does `create table if not exists` do to a table that's already there? Look at `add_column()` |
| Their online CRM broke after version 1.1 | What does the Render log say? | Did they try it on a database that already had letters? |
| "Local means private" | Where is the donor database? | Where does the CRM itself run? |
| What to stop sending | Read the message with `compare.py sent`. Which words does the letter need? | Who could fill in the name afterwards? |
| When it pays for itself | What does it save in a month? | Is that why Luke wanted it? |
| Stages after the trial | What would you want to know before letting it run every week? | What happened with the vendor's tool that should have stopped it sooner? |
| How to be paid | Who loses if it doesn't work? | Could Howard and you both measure "results"? |
| Which model to recommend | What did your pass mark say you needed? | What does a bad letter cost Brightwater, next to half a cent? |

## Likely mistakes
- **Writing the pass mark afterwards.** Compare the file's history with the scores.
- **Picking the cheapest because it's cheapest.** At this size the difference is cents a month.
- **Claiming one model is better by one letter.** Five letters can't show that, and nor can ten.
- **Multiplying Ben's half hour.** The sheet says nine minutes.
- **Hiding a slow payback.** A year isn't bad, and Howard will do the sum himself.
- **Stages that are only dates.** Ask what would have to be true to move on.
- **Calling $6,840 "saved".** It's at risk.
- **Making the rating compulsory.** Luke asked them not to. Staff will pick any number to get past it.
- **Deleting the database to make a new column work.** That loses staff's letters. Ask how they'd do it for a real client.
- **Asking an AI to score the letters.** Ask why they failed a particular one.

## Checking quickly
`./course_team/check_submission.sh path/to/their/repo` runs their sums on the real timing sheet, shows what they send to the AI, and compares their scores with ours. It runs their code, so read it first.
