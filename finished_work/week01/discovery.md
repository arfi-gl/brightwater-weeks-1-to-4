# What we're working with

## Systems and data

| System or place | What it holds | Who can get at it | What limits us |
|---|---|---|---|
| DonorBase | Donors, gifts, contacts, tasks and who looks after whom | All staff. We can look but not change anything | It only knows what somebody typed in |
| FollowUp Assistant | A copy of the DonorBase records, and 30 sent letters | Anyone with the link. There is no sign-in | The vendor's support ended in August |
| Staff email and the post | What was really sent, and what donors wrote back | Each person, for their own | We can't see it. Luke forwards what he has |
| The founder's messages and memory | Why some donors matter, and what they care about | Nobody now | Much of it left when the founder did |

## What the records look like

**What I asked:** "Describe every table in this SQLite file: what it holds, how many rows, which values each status or type column has, and anything unusual. Show the query behind each number."

| What the AI said | Right, wrong or misleading? | How I checked |
|---|---|---|
| "7,528 gifts, of which 27 failed" | Right | `select status, count(*) from gifts group by status` |
| "The 496 `touchpoint` contacts are personal conversations with donors" | Wrong. All 496 are the Thanksgiving email | `select campaign, count(*) from contacts where contact_type = 'touchpoint' group by campaign` |

It guessed what `touchpoint` meant from the word. If I'd believed it, I'd have thought almost everyone had been spoken to this month.

## The two biggest risks to fixing this
1. **The records may not show what really happened.** Calls and letters that nobody logged look like silence, so any new list would suggest people who have already been contacted.
2. **Staff may not come back.** They've been let down once, so one more wrong name could finish it. Whatever we build has to show why each person is on the list.
