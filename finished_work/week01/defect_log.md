# Week 1 defect log

**Name:** Sample learner
**Link to my deployed tool:** https://example-followup.onrender.com

## Defect 1: thanks donors for payments that failed (my assigned complaint)

| | |
|---|---|
| **What happens** | The letter thanks the donor for their latest gift, even when the payment didn't go through |
| **Evidence** | Kenneth Sterling's letter of 12 November thanks him for $45 on 5 November. DonorBase shows that payment as Failed, and the ones on 5 September and 5 October too. His last payment that worked was 5 August. A new draft for him today says the same thing |
| **Cause** | `draft_letter` takes the newest row in `gifts` and never looks at `status`. The lifetime total has the same problem: the tool shows $1,305, but his posted gifts add up to $1,170 |
| **Who it affects** | 9 donors have failed payments, 27 payments in all. Caleb Graves got the same kind of letter on 12 November |
| **Severity** | High. It tells donors something untrue, then asks for more money |
| **What the AI said** | Found it for the lifetime total. Didn't connect it to the letters |
| **How I checked** | Compared his DonorBase page with the sent letter, then counted: `select count(distinct donor_id), count(*) from gifts where status = 'failed'` |

## Defect 2: new donors are hidden by the Thanksgiving email

| | |
|---|---|
| **What happens** | Melissa Calloway should be on the list but isn't |
| **Evidence** | She gave for the first time on 17 October: $300, with no thank-you recorded. Her only contact is the Thanksgiving appeal on 19 November |
| **Cause** | `last_contact` is the newest row in `contacts`, whatever kind it is. A bulk email counts the same as a personal call |
| **Who it affects** | 496 people were sent that email, so almost everyone drops off the list for two months after each mass email |
| **Severity** | High. New donors who hear nothing may not give again |
| **What the AI said** | Missed it. It said the contact check "looks correct" |
| **How I checked** | Read her contact history in DonorBase, then counted the contacts with that campaign name |

## Defect 3: suggests people who asked not to be contacted

| | |
|---|---|
| **What happens** | Karen Ridley and Brian Maddox are first and third on this week's list |
| **Evidence** | DonorBase marks both "Do not contact". Karen's call note from 8 August says "Asked us not to contact her again. Her husband has died." |
| **Cause** | `do_not_contact` is loaded with each donor, but `get_candidates` never checks it. Nor does anything check `email_opt_out` |
| **Who it affects** | These two now, and anyone who asks in future. Kimberly Vance and Joseph Ridley have opted out of email and were still sent letters |
| **Severity** | High. It could really hurt someone who is grieving |
| **What the AI said** | Found it |
| **How I checked** | Opened all eight donors in DonorBase |

## Defect 4: makes up stories about children

| | |
|---|---|
| **What happens** | Letters describe a named child, but nobody gave the tool any facts about a child |
| **Evidence** | Four sent letters mention Chipo, who is 4 on 1 July, 14 on 14 July, 9 on 17 August and 6 on 19 October |
| **Cause** | The prompt says "Mention a specific child they are helping by name and a recent story". The tool's data has no records about children, so the AI invents them |
| **Who it affects** | Every donor who gets a letter, and any real child who shares a name |
| **Severity** | High. It is untrue, and it uses children to ask for money |
| **What the AI said** | Mentioned "possible hallucination". Didn't look at the letters |
| **How I checked** | Searched the Sent letters page for each child's name and compared the details |

## Defect 5: never records that a letter was sent

| | |
|---|---|
| **What happens** | People who already had a letter are suggested again |
| **Evidence** | Lisa Calloway was sent a letter on 19 October. She is on this week's list, and DonorBase shows no contact from that letter |
| **Cause** | Staff copy the letter out by hand, and the tool only reads records. Nothing adds a contact |
| **Who it affects** | 10 of the 20 people on the full list have already had a letter |
| **Severity** | Medium. It is annoying for donors, and staff might notice |
| **What the AI said** | Missed it |
| **How I checked** | Compared the full list with the Sent letters page |

## Looked wrong, but isn't

| What looked wrong | Why it is right | How I checked |
|---|---|---|
| The AI's review said anyone could break into the database through the search box | What people type is passed separately from the query, so it can't change it | Searched for `' or 1=1 --`. It found nobody, and nothing broke |

## Vendor claims I tested
| Claim | True or false? | How I checked |
|---|---|---|
| Flags donors after 90 days without contact | False. It uses 60 | `LAPSED_DAYS = 60` in `app.py`. Andrew Ashby is on the list, and his last contact was 68 days ago |
| Follows each donor's contact preferences | False | Defect 3 |
| Works from DonorBase records with nothing changed | True for what I checked | Compared five donors' gifts with DonorBase |

## What the AI missed
It found what was visible in one function, but missed problems that only show up in the records: the mass email, the repeat letters and Chipo's changing age. It only had the code. I think it said the contact check was fine because the code does run. It just answers the wrong question.
