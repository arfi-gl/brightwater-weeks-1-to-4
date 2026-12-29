# Week 1 mentor guide

**Course team only.** Hints for each complaint are in order. Give one at a time, and only as many as the learner needs.

## Before the week
- [ ] Host DonorBase and the portal, and change the DonorBase password
- [ ] Try one full deployment on Render with the learner guide
- [ ] In the portal, set the dates, add the class and send out the sign-in links. It shares the five complaints evenly
- [ ] Tell learners who to contact if they are struggling. Luke's chat can point them to help, but it doesn't alert anyone

## During the week
**The portal sends all of this by itself.** You can change a date, hold something back or send it early on its Timeline page. If the portal is down, send these files through Olympus instead.

| When | What arrives |
|---|---|
| Start | The client brief, the week guide and Luke's call |
| After their interview, or on day 2 | The starting repo, the vendor's note and the DonorBase login |
| Once they add their tool's link, or on day 3 | Their own complaint file |
| Day 3 | `friday_letters.md` to everyone |
| After the deadline | `mercy_message.md` and `checkpoint_week01.md` to everyone |

## Hints: complaints
| Complaint | Hint 1 | Hint 2 | Hint 3 |
|---|---|---|---|
| **Kenneth** | What does DonorBase say about that payment? | How does the tool choose which gift to mention? | Which column in `gifts` does `draft_letter` never look at? |
| **Betty** | Who looks after Betty now, and since when? | The records hold her owner in two places. Do they agree? | Compare `portfolio_owner` with `portfolio_assignments` |
| **Patricia** | Search DonorBase for her surname | What do the two records share, and what differs? | What would the tool need to do before it lists people? |
| **Joshua** | He says he doesn't always give from his own account. What else is on his page? | Look at the notes on the $10,000, and what arrived three days earlier | Could one gift have been typed in twice? Is that the tool's fault? |
| **Joseph** | When did Brightwater last contact him, and how? | What does the tool count as contact? | How many other people had that same contact on that day? |

## Hints: everything else
| Stuck on | Hint 1 | Hint 2 |
|---|---|---|
| Who is missing | Ask who gave recently and hasn't been thanked | Is a mass email the same as a phone call? |
| Success measures | What did Luke say a good week looks like? | How would you count that in DonorBase, today and in a month? |
| Mapping systems | Where did the founder keep what they knew? | Who can open the vendor's tool? What about staff email? |
| The AI's description of the records | Which word did it have to guess the meaning of? | What are the `touchpoint` contacts, and when were they made? |
| Friday's letters | Open each of the eight donors in DonorBase | Where did the child in the letter come from? |

Don't confirm an answer. Ask: **"How would you show that to Luke?"**

## Likely mistakes
- **"The AI invented the $45."** It didn't. The payment is in the records, marked as failed.
- **"There's SQL injection."** There isn't. Ask the learner to show it working.
- **"It says 90 days, so it is 90 days."** Ask what the code does, not what its comment says.
- **Fixing the tool.** Not this week. The self-check notices if `app.py` has changed.
