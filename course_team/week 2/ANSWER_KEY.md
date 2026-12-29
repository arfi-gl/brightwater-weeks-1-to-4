# Week 2 answer key

**Course team only.** Our finished version is in `finished/`. Tests check every number here.

## The list
**50 people**, as of 30 November 2026.

| Reason | People | Next step |
|---|---|---|
| Gift not thanked (7 are first gifts) | 16 | Letter |
| Payment failed | 9 | Letter offering help |
| Second gift | 9 | Personal call |
| Usual date passed | 16 | Personal check-in |

Before anyone is reassigned: Grace 13, Ben 11, Carla 5, and **21 with nobody**.

The order and the reassignment are the learner's choice. Ours is thank-yous (first gifts first), failed payments, second gifts, then usual dates, with unowned donors going to whoever has the shortest list. That gives Ben 17, Carla 17 and Grace 16.

## Traps, and how they show
| If the learner forgets | What happens |
|---|---|
| People who asked not to be contacted | Kenneth Ridley appears. He has unthanked gifts |
| Two records for one person | Joseph Pruitt's unthanked gift is on his "Joe" record (`d0417`). Listing him under either record is fine; twice is not |
| Mass emails aren't contact | The Thanksgiving appeal hides second gifts, failed payments and usual dates |
| Failed payments aren't gifts | Failed amounts show up as unthanked or second gifts |
| Monthly gifts get one statement a year | Hundreds of extra thank-yous |
| The old owner field | Peter Owusu is given work |
| Checking email opt-out when sending | Barbara Foster's letter goes by email. Hers must go by post |

## Scope
Any clear scope is fine. Look for what is **left out**: organisations, children, and sending letters. Luke's message rules out all three.

**Workflow or agent:** a fixed workflow is the better answer here. The rules can be written down, every name has to be explained to Luke, and staff have just lost trust in a tool nobody could explain. A learner who chooses an agent needs a strong reason.

**Who else has a say:** the treasurer, the DonorBase supplier, and Mercy for anything about children. Learners haven't met the treasurer yet. Howard writes in Week 3.

## Tests for the Week 1 defects
Six defects can be tested here: mass emails counted as contact, do-not-contact ignored, failed payments thanked, the old owner used, two records for one person, and stories about children. Learners need three. Ours are in `course_team/strong/test_my_fixes.py`. The self-check runs each test twice, on the learner's work and on a copy of the vendor's mistakes. A test counts if it passes the first and fails the second.

## The AI's second try
If `before_approval` finds a problem in a new letter, the CRM asks the AI once more and passes on the reasons, but not the old letter. If the second letter has problems too, it stays a draft and can't be approved. **Not yet tried with real Claude:** none of the 60 letters it has written for us was stopped by our checks, so it should be rare with good instructions.

## Midweek: Linda Hargrove
`before_approval` runs when a letter is approved. A learner who checks "do not contact" only there will see Linda's letter go through. **The check has to run again in `before_sending`.** Other things that can change in between: an email opt-out, a payment that has since worked, or a colleague who has already thanked them.

## Letters
A good letter uses only the facts it was given, mentions no child, doesn't say what the gift paid for, and asks for nothing. A failed-payment letter never guesses why it failed.

**What Claude really wrote.** We ran our finished version on all 25 letters twice (23 December 2026, Claude Opus 5.6, about $0.13 each time). Both sets are in `course_team/real_letters.md`. The first set is useful for a debrief:
- **None of the 16 thank-yous said sorry for being late.** Our instructions said "if it is late, say sorry", but nothing told Claude that it was. Every check passed. We changed the instructions to say so, and in the second set all 16 said sorry, once each.
- One failed-payment letter (William, `d0365`) said "there may be nothing you need to do right now". Nobody told Claude that.
- One thank-you (Joseph, `d0242`) said the home "relies on the kindness of people". Probably true, but not in the facts.
- **Kenneth's second letter passes every check but may still upset him.** It opens by thanking him for $45, which is what he complained about. We kept it on purpose, as a discussion in the mentor guide.
- The letters are very alike. In the second set most thank-yous say the donor's kindness "deserved" a quicker reply. Staff may want to add a line of their own.
- In both sets, no letter had a wrong amount or date, mentioned a particular child or asked for money.

The lesson: automatic checks catch wrong amounts, not missing apologies. That is why a person reads every letter.
