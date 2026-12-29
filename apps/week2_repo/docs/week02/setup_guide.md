# Set up your own CRM

You'll run DonorBase on your computer, then put your own copy online with its own database. Allow an hour. Everyone's copy is separate, so you can change anything.

## 1. Add this week's files
Unzip `week02.zip` into the **top folder** of your repo, so that `crm` sits beside `vendor_tool`. Then save it to GitHub:

```sh
git add .
```

```sh
git commit -m "Add Week 2 files"
```

```sh
git push
```

## 2. Run it on your computer
From the top folder of your repo:

```sh
cd crm
```

```sh
uv run --no-project --python 3.13 --with-requirements requirements.txt python start.py
```

Open http://localhost:8020 and sign in with `brightwater`. When you save one of your Python files, the CRM restarts by itself. Press Ctrl+C to stop it.

- [ ] Home shows $1,659,505 for this year
- [ ] The menu has "Follow-up list", and that page says nobody is on it yet
- [ ] On any donor's page, "Log a contact" works, and "Change history" lets you undo it

**To write real letters, you need your own Claude key.** You pay for what you use. A letter costs about half a cent, so the smallest amount of credit you can buy, $5, is far more than this week needs.

1. Sign in at [platform.claude.com](https://platform.claude.com). This account is separate from a claude.ai subscription.
2. Under **Billing**, buy $5 of credit. Leave automatic top-up off, so you can't spend more by accident.
3. Under **Spend limits**, set a low monthly limit.
4. Under **API keys**, create a key and copy it straight away. You'll only see it once.

Then make a file called `.env` inside `crm`:

```
ANTHROPIC_API_KEY=your key
```

Without a key, letters are labelled samples. `.env` is never sent to GitHub.

## 3. Create a database
Your changes need somewhere to live, because a free website forgets its files each time it restarts. Neon provides a free Postgres database.

1. Sign up at [neon.com](https://neon.com). You don't need a payment card.
2. Create a project. Any name will do. For the region, choose **AWS US West (Oregon)**.
3. Click **Connect** and copy the connection string. It starts with `postgresql://`.

**The connection string contains a password.** Never put it in a file that goes to GitHub.

## 4. Put it online
In Render, create a new **Web Service** from the same repo:

| Setting | Value |
|---|---|
| Language | Python 3 |
| Region | Oregon |
| Root Directory | `crm` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Instance type | Free |

Add these environment variables:

| Name | Value |
|---|---|
| `PYTHON_VERSION` | `3.13.5` |
| `DATABASE_URL` | Your connection string from Neon |
| `DONORBASE_EDITING` | `on` |
| `DONORBASE_PASSWORD` | A password you choose. Don't reuse one. Anyone who has it can spend your Claude credit |
| `ANTHROPIC_API_KEY` | Your Claude key |

The first start copies all the records into your database.

- [ ] You can sign in with your own password
- [ ] There is no yellow warning about changes being lost
- [ ] Log a contact, choose **Manual Deploy** in Render, and check that the contact is still there afterwards

Paste your link at the top of `week02/rules.md`. Give your mentor the password separately, **not in the repo**.

The vendor's tool is finished with. You can suspend it in Render.

## Start again with clean records
On your computer:

```sh
uv run --no-project --python 3.13 --with-requirements requirements.txt python start.py --reset
```

This resets the copy on your computer. To reset your online records, first add `DATABASE_URL=` and your connection string to `crm/.env`. Remove it afterwards, and restart the service in Render.

## If something goes wrong
| What you see | What to do |
|---|---|
| The first visit takes a minute or more | Normal. The website and the database both sleep when nobody is using them |
| "Changes here will be lost" | `DATABASE_URL` is missing in Render |
| No "Follow-up list" in the menu | `DONORBASE_EDITING` must be `on` |
| "This extension could not load" | The page shows the error and the line. The rest of the CRM still works |
| "password authentication failed" | Copy the connection string from Neon again, all of it |
| The build can't find `requirements.txt` | Check that Root Directory is `crm` |
| "Claude didn't accept the key" | Copy the key again, without spaces |
| "Claude couldn't answer" | Check in the Claude Console that you have credit left and haven't reached your limit |
| Port 8020 is already in use | Add `PORT=8021` to `crm/.env` |

Still stuck after 20 minutes? Post the last 20 lines of the Render log in the help channel. Remove any key or connection string first.
