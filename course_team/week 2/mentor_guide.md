# Week 2 mentor guide

**Course team only.** Give one hint at a time.

## Before the week
- [ ] Remind learners that they need their own Claude key and $5 of credit. The page shows sample letters until they have one
- [ ] Do the whole setup guide yourself once, with a new Neon and Render account
- [ ] Turn off the shared DonorBase login at the end of the week, once everyone's own copy works

## During the week
**The portal sends all of this by itself.** You can change a date, hold something back or send it early on its Timeline page. If the portal is down, send these files through Olympus instead.

| When | What arrives |
|---|---|
| Start | `week02.zip`, and `checkpoint_week01.md` if they don't have it |
| Day 4 | `learner_docs/midweek/linda_hargrove.md` to everyone. It needs their letters to be working, and comes sooner if they say they are |
| After the deadline | `checkpoint_week02.md` to everyone. Then discuss Kenneth's letter, below |
| Only to learners you choose, from their page in the portal | The three files in `finished/follow_up_list/` |

## Hints
| Stuck on | Hint 1 | Hint 2 |
|---|---|---|
| Too few people on the list | What are you counting as contact? | Look at 19 November in a few donors' histories |
| Hundreds of people | Which gifts get one statement a year? | What does `recurring_plan_id` tell you? |
| Someone is listed twice | Search DonorBase for their surname | Compare the email addresses. Is `A@B.org` the same as `a@b.org`? |
| Self-check: "Look again at…" | Find that donor in `made_up()` in the check and work them out by hand | Which of the team's rules covers them? |
| Workflow or agent | Could you write the rule for who to contact in one sentence? | If Luke asked "why is she on the list?", who would answer? |
| Who else has a say | Who pays for it after you've gone? | Who said the children's stories were wrong? |
| The order | Who is harmed most by waiting another week? | What would you say to the person whose donors wait? |
| The AI invents things | What did you tell it, and what did you tell it not to do? | What could your check compare the letter with? |
| "There's nothing wrong with my first letter" | Which sentence can't you find in the facts? | What should it say that it doesn't? In our own test, 16 late thank-yous never said sorry |
| Linda isn't on their list | What did she give, and when? | Has anybody thanked her, and how long ago was it? |
| Their tests pass on the vendor's tool too | What did the vendor's tool do with this person? | Change the made-up donor until the vendor's mistake would show |
| "This is the AI's second try" | What did your check object to? | Was the check right? Sometimes the letter was fine and the check is too strict |
| Midweek change | When does each of your two checks run? | What was true at approval that isn't true now? |

## Likely mistakes
- **Doing the five donors after the code.** Ask which day each was done. The point is to have something to compare with.
- **Asking the AI to check the AI's list.** Ask for a donor they worked out themselves.
- **"Biggest givers first" with no reason.** It's allowed. Ask what happens to the seven first-time givers.
- **Tests written by an AI that check nothing.** Ask what would have to break for the test to fail.
- **Changing files in `app/`.** Not needed. It makes later weeks harder to add.

## To discuss: a letter that passes every check (10 minutes)
**Use it after the deadline**, in a group session or as a post. It isn't marked. Only a fifth of learners traced Kenneth's complaint in Week 1, so show it first.

**What Kenneth Sterling wrote on 24 November:**

> You wrote to thank me for my $45 on November 5. My bank tells me that payment never went through.

**How our finished version's letter to him begins:**

> Thank you for your monthly gift of $45.00 to Brightwater Children's Trust. It is kind of you to support the children's home in Zambia in this way.
>
> I'm writing to let you know that your payment on 5 November 2026 didn't go through.

**Ask:** Every fact is right, and the page lets you approve it. Would you send it?

| If they say | Ask |
|---|---|
| "Yes, it's accurate" | How will he feel when he reads the first line? |
| "No, fix the instructions" | What would you change? Would that be enough for Kenneth? |
| "The check should catch it" | Could you write that check? What would it need to know? |

**What to listen for**
- It opens with thanks for $45, which is what he complained about.
- The AI doesn't know that he complained, or that his last three payments failed. It was only told about the latest one.
- **Checks catch wrong facts. They don't tell you whether a letter is right for this person.** That's why somebody reads each one.
- Better instructions would help, but a phone call might be kinder. If nobody suggests calling, leave it. Grace brings it up in Week 4.

## Checking the list quickly
`./course_team/check_submission.sh path/to/their/repo` compares their list with ours and tries the midweek change. It runs their code, so read their three files first.
