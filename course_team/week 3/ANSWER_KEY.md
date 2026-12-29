# Week 3 answer key

**Course team only.** Our finished version is in `finished/`. Tests check the figures from the records and the timing sheet.

## The figures
| Figure | Ours | Common wrong answer |
|---|---|---|
| Minutes by hand | 14.5 | 21, with Ben's lunch (row t06) |
| Minutes with the page | 5.5 for each letter sent | 4.9, if the two rejected letters are left out |
| Letters in a normal month | About 25. Any reasoned figure from 15 to 40 is fine | 72, which is October |
| Hours saved a month | 3.75, worth $120 at $32 an hour | 12.5, from Ben's half hour |
| AI cost of each letter written | About $0.0057 with Opus 5.6 | |
| AI cost of each letter sent | About $0.0066, with one in seven rejected as on the timing sheet. About 17 cents a month | A learner's own page, which counts their practice letters. Fine if they explain it |
| AI cost of 400 letters | About $2.65 with rejects, $2.27 without. Either is fine if they say which | |
| Paying back the $1,500 | About 12.5 months, at $120 a month. In the first year it returns $1,440, slightly less than it cost | 4 months, from Ben's half hour |
| Staff time for 400 letters | 37 hours with the page, 97 by hand | |

**A normal month:** first gifts, and gifts of $1,000 or more, were 15 to 28 in ten of the last 12 months. December had 38, October had 72 after an event. A few failed payments come on top.

## What happens after January
| Look for | Detail |
|---|---|
| An honest payback | Staff time alone takes about a year. The value Howard can't see in it is the sixteen people nobody had thanked |
| Stages with checks | Trial, a busier period, then everyday use. Each needs a check and a reason to stop, taken from the Week 1 measures |
| Who takes the risk | A fixed price suits a small charity with a small budget. **By results** sounds fair, but the P.S. shows nobody could measure the result |

Any way to pay is fine if they say who takes the risk. The $1,500 is made up for this exercise.

## The letters
Recorded on 23 December 2026 with the same facts and instructions. **Our scores are one reader's judgement**, in `course_team/our_scores.csv`. Learners score five letters from each model. When they reveal the names, they also see our totals for all ten.

| Model | We'd send, of their five | We'd send, of all ten | Seconds each | Cost of ten |
|---|---|---|---|---|
| Claude Opus 5.6 | 5 of 5 | 10 of 10 | 4 | $0.057 |
| Claude Haiku 5.5 | 3 of 5 | 7 of 10 | 2 | $0.001 |
| Qwen 3.5, 4B | 1 of 5 | 2 of 10 | 17 | No fee |

- **Haiku's faults are easy to miss.** Three letters say what the gift does, such as "helps us keep working toward a brighter future for the children". The instructions say not to.
- **The local model's faults matter more.** Two of the ten, one of them in the learners' set, thank donors for a payment that failed. Others invent excuses for being late.
- **Neither five letters nor ten can separate Opus from Haiku with confidence.** Better instructions might close the gap. A learner who recommends Haiku and says so has a good answer.
- **Rejecting costs more than the AI.** Rejecting three letters in ten at about four minutes each costs around $6 of staff time. Using Haiku for those ten saves six cents.

## Where the data goes
Checked on 23 December 2026. **Check again before each cohort.**

| Fact | Source |
|---|---|
| Anthropic deletes API inputs and outputs within 30 days, with exceptions for law, misuse, and files a customer chooses to store | https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data |
| It doesn't train on retained data without permission. Opus 5.6 needs 30-day retention; Haiku 5.5 isn't on that list | https://platform.claude.com/docs/en/manage-claude/api-and-data-retention |
| Processing can be kept in the US for 10% more | https://platform.claude.com/docs/en/manage-claude/data-residency |

**A local model wouldn't keep everything in the building.** The database and website are already hosted. It couldn't run on the free website either, so someone would have to look after an office computer.

**Sending less:** the best version leaves out the donor's name and fills it in afterwards with `finish()`. Leaving the first name in is acceptable if they can say why. Surnames, emails, towns and earlier gifts aren't needed.

**It works, and costs nothing in quality.** On 23 December 2026 we wrote ten letters this way with Claude Opus 5.6. Every name was filled in correctly, no name went to the AI, and we would send all ten.

## Version 1.1
Our finished version changes `store.py`, `__init__.py` and two templates. **The trap is the existing table:** `create table if not exists` leaves an old table as it is, so a learner who only edits that line has a page that works on their new local copy and fails online. `add_column()` avoids it.

Both answers are optional, and both work when rejecting too. The existing "Reason" box counts as feedback on a rejected letter.

## The P.S.
"Thanking people quickly brings in more money" can't be shown. Until 24 September 2026, every one-off gift was thanked within 14 days, so there is no slower group to compare with. Learners who say so are right. Learners who quote outside research should say that's what it is.
