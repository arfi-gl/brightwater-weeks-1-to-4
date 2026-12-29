# The walkthrough: Weeks 1 to 4 in pictures

Follow one donor, Kenneth Sterling, and you've followed the project. In Week 1, an AI tool thanks him for a gift that never arrived. By Week 4, a person has phoned him.

To click through this yourself, see [Run it](../README.md#run-it).

## Before the first week: where learners start
Learners sign in to a portal that feels like joining the client's team. Emails arrive there as the week goes on, and so do files and calls.

![A learner's inbox in the portal](../screenshots/18-portal-inbox.jpg)

This learner, Jordan, is on day 3 of Week 2. Nobody can read ahead.

## Week 1: find out what's wrong
**It starts with a conversation, not code.** Luke runs the charity. He's played by AI. He describes what his staff complain about, but he doesn't know the causes, and he won't help learners get a good mark.

![An interview with Luke](../screenshots/01-week-1-lukes-chat.jpg)

**Then learners get the tool nobody trusts.** They put it online themselves. It looks fine.

![The vendor's tool](../screenshots/02-week-1-vendor-tool-this-week.jpg)

**Each learner gets one donor's complaint to trace.** Kenneth's letter thanks him for a gift of $45. (The tool runs without an AI key here, so it shows its own sample draft.)

![The vendor's letter to Kenneth](../screenshots/03-week-1-vendor-tool-kenneths-letter.jpg)

**The client's own records say otherwise.** That payment failed. The tool never checks.

![Kenneth's gifts, with failed payments](../screenshots/05-week-1-kenneths-gifts.jpg)

Neither system flags a problem. Learners find it by comparing the two, then reading the tool's code. They log at least five defects like this, with evidence. One must be able to harm a donor or a child, and one must be about someone missing from the list.

*See a sample: [defect log](../finished_work/week01/defect_log.md) and [note to Luke](../course_team/week%201/strong/note_to_luke.md).*

## Week 2: build the replacement
**Luke cancels the tool, and now nobody knows who to contact on a Monday.** Learners get the CRM's code and an empty page.

![The empty follow-up page](../screenshots/06-week-2-empty-list.jpg)

**They write the rules.** Ordinary code picks the people, gives a reason for each, and shares them out among staff.

![The finished follow-up list](../screenshots/07-week-2-finished-list.jpg)

**The AI only drafts letters, and it gets things wrong.** So learners also write the checks. Here, someone has changed $16,500 to $61,500, and the page won't approve it.

![A wrong amount is blocked](../screenshots/09-week-2-wrong-amount-blocked.jpg)

**On day 4, a donor called Linda asks to be left alone,** just after her letter was approved. The page checks again at the moment of sending.

![Linda's letter is blocked](../screenshots/10-week-2-linda-blocked.jpg)

**A letter can pass every check and still be wrong.** Kenneth's new letter offers help with his failed payment, but opens by thanking him for his $45. Mentors use it to discuss why a person must read every letter.

![Kenneth's new letter](../screenshots/08-week-2-kenneths-letter.jpg)

*See a sample: [rules](../finished_work/week02/rules.md) and [tests for the old faults](../finished_work/week02/test_my_fixes.py).*

## Week 3: make the case
**Howard, the treasurer, won't pay for something he can't explain.** Learners score letters from three AI models without knowing which wrote which: a large one, a small one, and a free one that runs on an ordinary computer. They set their pass mark first.

**Then they work out what it costs and what it saves.**

![The AI costs page](../screenshots/12-week-3-ai-costs.jpg)

**They also trace where donors' information goes,** and send the AI less of it. In our version, it no longer gets anybody's name. Staff can now rate each letter too, which Week 4 depends on.

![A letter with a rating](../screenshots/11-week-3-rating.jpg)

*See a sample: [note to Howard](../finished_work/week03/note_to_howard.md) and [data map](../finished_work/week03/data_map.md).*

## Week 4: is anyone using it?
**After a two-week trial, Luke is delighted.** Everyone has used it, and letters score 4 out of 5. He wants to tell the board it's a success.

![Trial results](../screenshots/13-week-4-trial-results.jpg)

**The details say something else.** By our definition, only Ben is still using it in the second week. Carla gave every letter she rated a 5, but approved eight of them in under 30 seconds each.

![What each person did](../screenshots/14-week-4-each-person.jpg)

**Grace had a good reason to stop.** When a payment fails, she'd rather phone. The page made that look like unfinished work, so our version adds a button.

![Kenneth's call is logged](../screenshots/16-week-4-kenneths-call-logged.jpg)

That's how Kenneth's story ends: a person rings him. Learners then write a guide for staff and a handover page, and give Luke honest words for the board.

*See a sample: [findings](../finished_work/week04/findings.md), [note to Luke](../finished_work/week04/note_to_luke.md) and [handover](../finished_work/week04/handover.md).*

## Behind the scenes
The course team sets the dates, sees who has done what, and can send anything early.

![The course team's timeline](../screenshots/19-portal-timeline.jpg)

After the break, the board asks what the next 90 days look like. That's where Week 6, and the first agent, begins.
