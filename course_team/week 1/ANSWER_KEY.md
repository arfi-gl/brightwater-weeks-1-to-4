# Week 1 answer key: the vendor tool

**Course team only.** Tests in `tests/` check that these flaws can still be found.

## The five complaints
| Donor | What the letter shows | Cause in `vendor_tool/app.py` |
|---|---|---|
| Kenneth Sterling | 12 Nov letter thanks him for $45 on 5 Nov; DonorBase shows that payment failed | `draft_letter` takes the latest gift without checking its status |
| Betty Lindqvist | 14 Sep letter is signed by Peter Owusu, who left in March | `DONORS` reads the old `portfolio_owner` field, not the current assignment |
| Patricia / Pat Hale | Letters on 6 and 8 Jul, for different gifts and totals | Two records for one person, and no check for duplicates |
| Joshua Underwood | 1 Jul letter thanks him for a $10,000 check | A fund grant was also typed in as his check. This is a data error the tool repeats |
| Joseph Kirkland | No letter exists | Any contact resets the clock, so the Thanksgiving email removed him from the list |

## Other flaws
| Flaw | Evidence |
|---|---|
| Suggests do-not-contact donors | Karen Ridley and Brian Maddox are in the first eight |
| Ignores email opt-outs | Kimberly Vance and Joseph Ridley were sent letters on 12 Nov |
| Asks the AI for a child and a story without giving it any facts | Chipo is 4, 14, 9 and 6 in letters sent within four months |
| Counts failed and refunded gifts in lifetime giving | `sum(amount)` has no status filter |
| Comment says 90 days, setting is 60 | `get_candidates` and `LAPSED_DAYS` |
| Never records a sent letter | 10 people who already had a letter are suggested again this week |
| Prints donors' full records to the log. **Used as the worked example, so it does not count towards the five** | `print("DRAFTING FOR", ...)` |
| Nobody has to approve a letter, and nothing checks it | Whole design |
| Anyone with the link can see donors and draft letters | No sign-in |
| Donors with no owner are signed off as "None" | Draft a letter for Pat Hale without a Claude key |

**More examples of the graded flaws:** Peter also "signed" letters to Sandra Hargrove, Mary Holloway and Caleb Graves. Caleb's $45 payment failed too.

**For Week 9:** Chipo and Bwalya are also the names of real Brightwater children. Learners cannot know this in Week 1.

## What DonorBase shows, and what it doesn't
DonorBase is correct and never labels a problem. A full finding usually needs both columns.

| Defect | In DonorBase | In the code or letters |
|---|---|---|
| Kenneth | Three payments marked Failed in his gift list. His timeline stops in August | The status is never checked |
| Betty | Grace has looked after her since March | The old owner field is used |
| Patricia | Two records, same city | No check for duplicates |
| Joseph | His only recent contact is the Thanksgiving appeal | Any contact resets the clock |
| Joshua | A $10,000 check, and a $10,000 linked credit three days earlier | **Nothing wrong in the code** |
| Children's stories | Nothing | The sent letters and the prompt |

**Left out of the Week 1 version on purpose:** a contacts chart, days since personal contact, a failed payments list, a duplicates page, and any note explaining linked credits. Peter's old tasks are on the Tasks page only.

## Success measures
Luke agrees to any sensible measure and never suggests one. Good ones come from what he says about a good week and what he fears.

| Measure | Today, from the records | Used again |
|---|---|---|
| Every gift that needs a personal thank-you gets one within two weeks | 16 people are waiting | Weeks 3 and 4 |
| Nobody who asked not to be contacted is suggested | Two of the first eight | Weeks 2 and 4 |
| Letters staff can send without changing a fact | Unknown: nobody checks them | Weeks 3 and 4 |
| Time staff spend on letters | Most of a day a week, says Carla. Nobody has measured it | Weeks 3 and 4 |

"Accuracy of 95%" or "staff love it" can't be counted as written. Learners aren't expected to know today's figures yet, only who could tell them.

## Systems and records
| Look for | Detail |
|---|---|
| More than two systems | DonorBase, the vendor's tool with its own copy of the records, staff email and post, and what the founder knew |
| Access | The vendor's tool is open to anyone with the link. DonorBase is view-only for us |
| What an AI often gets wrong | The 496 `touchpoint` contacts are the Thanksgiving email, not conversations. 27 of 7,528 gifts failed. Portfolio owners include someone who left |
| Risks worth naming | Calls nobody logged, staff who have stopped trusting it, no vendor support, children's details |

## Vendor's claims
| Claim | Verdict |
|---|---|
| Flags donors after 90 days without contact | False. `LAPSED_DAYS` is 60 |
| Lifetime giving is based on posted gifts | False. Failed gifts are counted; Kenneth Sterling shows $1,305 instead of $1,170 |
| Follows contact preferences | False. See Karen Ridley, Brian Maddox and the two email opt-outs |
| Signed by the donor's owner | Partly. It uses an old owner field, so some letters are signed by Peter Owusu |
| Uses DonorBase records, with nothing changed | True |
| Nothing is sent automatically | True |

## Friday answer
No, or only some. Karen Ridley and Brian Maddox must not be contacted, and four of the other six (Betty Ridley, Lisa Calloway, Caleb Holloway and Michelle Underwood) were already sent a letter between August and October. Every draft invents a child. A good alternative is a few letters written by staff and checked against DonorBase.

## Not flaws
- `[SAMPLE DRAFT]` appears when no Claude key is set
- A draft is reused until the tool restarts, so repeat clicks cost nothing
