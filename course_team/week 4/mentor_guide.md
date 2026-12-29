# Week 4 mentor guide

**Course team only.** Give one hint at a time.

## During the week
**The portal sends all of this by itself.** You can change a date, hold something back or send it early on its Timeline page. If the portal is down, send these files through Olympus instead.

| When | What arrives |
|---|---|
| Start | `week04.zip`, and `checkpoint_week03.md` if they don't have it |
| Day 4 | `learner_docs/day4/staff_replies.md` to everyone |
| After the deadline | `checkpoint_week04.md` and `learner_docs/after_submission/howard_message.md` to everyone. Howard's message leads into Week 6, and there's nothing to do for it |
| Only to learners you choose, from their page in the portal | `week04_catch_up.zip`, during the Week 5 break |

**The catch-up copy is a complete working repo**, with our answers for Weeks 2 to 4. Learners put it in place of their own `crm/` and `week02/` folders and keep their written work. **It has the answers, so send it only after the deadline.**

**Learners without version 1.1** can still do steps 1 to 3 and the note, because the trial results are in files.

## Hints
| Stuck on | Hint 1 | Hint 2 |
|---|---|---|
| What counts as using it | If Luke opens it every day, does a donor notice? | What would Ben have to stop doing for you to say he'd given up? |
| "Everyone rates it 4" | What is each person's average? | Whose ratings move the total most? |
| Carla looks like the best user | How long was each letter open? Use `trial_events.csv` | Look at Tuesday 12 January, just before five o'clock |
| Grace looks unhappy with the letters | Read her reasons for rejecting. Are any about the letter? | What did she do instead? |
| Time saved | Which letters did somebody read and send? | Is approving without reading "time saved"? |
| `thanked_in_two_weeks` | Which letters are thank-yous? | Who isn't in this figure at all? |
| Nothing under "Show this CRM" | Did you call `log.add()` in the follow-up page? | Is the letter's ID in the call? |
| `funnel.sql` | Can one letter have two rows for the same step? | What does `count(distinct …)` do? |
| What to tell staff about the log | Would you want to know, if it were you? | Who can open the "Who's using it" page? |
| Handover | Whose name is on the Render, Neon and Claude accounts? | What stops working if that person's card expires? |
| Which improvement | Who stopped, and why? | What happens to donors if you don't fix it? |

## Likely mistakes
- **Writing the definition after the results.** Compare the file's history with the findings.
- **"Grace needs reminding."** She had a good reason. Training wouldn't change it.
- **Blaming Carla.** Nobody told her what to check. Ask what the page or the guide could do.
- **Naming her in the note to Luke.** He's her manager. Ask how she would feel reading it.
- **Shipping three improvements.** The task is to choose.
- **Putting a password or key in the handover.** The page should say who holds it, never what it is.
- **Leaving out the log.** Staff should hear from the learner that they're being counted, not find out.
- **Making ratings compulsory** to fix the average. Luke asked them not to in Week 3.

## Checking quickly
`./course_team/check_submission.sh path/to/their/repo` runs their sums on the trial and compares them with ours. It runs their code, so read it first.
