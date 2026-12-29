# Brightwater project

This is your repo for the whole project. You'll add to it each week, and it stays yours.

## Week 1
You've already interviewed Luke in the portal. Emails, notes to the client and your hand-in zip are there too. This repo is for everything else.

1. Keep the [client brief](docs/week01/client_brief.md) and the [week guide](docs/week01/week_guide.md) to hand.
2. Write [the problem in your own words](week01/problem_statement.md), and what you agreed with Luke in [success measures](week01/success_measures.md).
3. Put the vendor's tool online with the [deployment guide](docs/week01/deployment_guide.md).
4. Add your tool's link on the portal's **Hand in** page. Luke will then forward one donor complaint. Trace it to its cause.
5. Read the [vendor's note](docs/week01/vendor_note.md).
6. Map the client's systems and records in [discovery](week01/discovery.md).
7. Fill in your [defect log](week01/defect_log.md).
8. Midweek, Luke will send an urgent question. Reply to his email in the portal.

## What's here
| Folder | What it holds |
|---|---|
| `docs/` | Papers from the client and the course |
| `vendor_tool/` | The vendor's tool and its records. Don't change it this week |
| `week01/` | Your work for Week 1 |
| `checks/` | Checks you can run before you hand in |

You also have a login for **DonorBase**, the system Brightwater's staff use for donor records. The link and password are in your portal inbox. Everyone shares it, so it is for looking only.

Most findings need both: DonorBase shows what happened, and the vendor's code shows why.

## Before you hand in
```sh
uv run --no-project --python 3.13 python checks/check_week01.py
```

It checks that everything is there. It can't tell you whether your findings are right.

Then save everything to GitHub, go to **Hand in** in the portal, make your zip and upload it to Olympus.

## Keep keys out of this repo
Never save a password or a Claude key in any file here. If you do it by accident, tell your mentor straight away so the key can be replaced.
