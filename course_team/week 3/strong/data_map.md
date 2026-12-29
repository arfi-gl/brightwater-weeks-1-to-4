# Where Brightwater's donor information goes

## What is where
| Place | Who runs it | What it holds about donors | How long it stays |
|---|---|---|---|
| Database | Neon, in the US | Everything: names, emails, towns, every gift, staff notes | Until we delete it |
| Website | Render, in the US | Shows everything to anyone with the password. Keeps no copy, apart from its logs | Only while it runs |
| AI | Anthropic | Whatever is in the message for each letter | Deleted within 30 days |
| Staff computers | Brightwater | Letters they copy out and send | Until they delete them |

The AI sees the least of all of these. The database is the one to worry about.

## What the AI was sent before, and what it's sent now
| | Before | Now |
|---|---|---|
| About the donor | First name, and which member of staff signs | Nothing |
| About their gifts | Amount and date of the gift, or of the failed payment | The same |

**What I left in, and why the letter needs it:** the amount and date, because the letter thanks them for that gift. Without a name, they don't point to anyone. The CRM puts the names in when the letter comes back.

## What the provider says
Checked on 14 December 2026. Anthropic deletes what we send and what it writes within 30 days, except where the law or a misuse case needs longer: https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data

It doesn't train on it unless we give permission: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention

## What I'd tell a donor who asked
We use an AI to draft some letters, and a person reads every one. It is told the amount and date of your gift, but not who you are.
