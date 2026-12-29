# FollowUp Assistant v0.9: handover note

**From:** Larkfield Software
**To:** Brightwater Children's Trust
**Date:** 8 June 2026

Thank you for choosing FollowUp Assistant. It helps your team stay in touch with the people who matter most.

## What it does
- **Finds who needs attention.** Flags individual donors after 90 days without contact, biggest givers first.
- **Knows their history.** Shows each donor's lifetime giving, based on posted gifts.
- **Respects their wishes.** Follows each donor's contact preferences.
- **Writes the letter.** Drafts a personal letter for you, signed by the donor's owner.
- **Uses your own records.** Works from your DonorBase records, with nothing changed.
- **Leaves you in charge.** Nothing is sent automatically. Your team copies each letter into email or prints it.

## For your technical team
- The tool is one Python file, `app.py`, and one SQLite data file, `data/brightwater.sqlite`.
- Money in the data file is stored in cents, so 4500 means $45.00.
- Set `ANTHROPIC_API_KEY` to have Claude write the letters. Without it, the tool shows a sample letter.
- Set `CLAUDE_MODEL` to use a different Claude model.

## Support
Our support period ended on 31 August 2026. We hope you enjoy using FollowUp Assistant.
