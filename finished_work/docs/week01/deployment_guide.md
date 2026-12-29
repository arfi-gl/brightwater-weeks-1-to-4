# Put the vendor's tool online

You'll run the tool on your own computer, then put the same code online with Render, a hosting service with a free plan. Allow 45 minutes. **Don't change the code.**

## You need
- Your course repo on GitHub, and a copy on your computer
- A free account at [render.com](https://render.com). Signing up with GitHub is easiest
- **uv**, which installs the right Python for you

To install uv on macOS or Linux:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

On Windows, in PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then close your terminal and open a new one.

## 1. Run it on your computer
From the top folder of your repo:

```sh
cd vendor_tool
```

```sh
uv run --no-project --python 3.13 --with-requirements requirements.txt uvicorn app:app --port 8000
```

Open http://localhost:8000. You should see "This week" and eight donors. Press Ctrl+C in the terminal to stop it.

## 2. Put it online
In Render, create a new **Web Service** and give Render access to your repo. Use these settings:

| Setting | Value |
|---|---|
| Language | Python 3 |
| Root Directory | `vendor_tool` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app:app --host 0.0.0.0 --port $PORT` |
| Instance type | Free |

Add one environment variable:

| Name | Value |
|---|---|
| `PYTHON_VERSION` | `3.13.5` |

**Don't add a Claude key.** This tool has no sign-in, so anyone who finds your link could spend your money. Without a key it shows a sample letter with the facts it would have used, which is all you need this week.

Create the service and wait for it to go live. Your link ends in `onrender.com`.

## 3. Check it
- [ ] "This week" shows eight donors
- [ ] "Find a donor" finds someone by name
- [ ] "Sent letters" shows 30 letters
- [ ] "Draft letter" shows a sample letter

Paste your link at the top of your defect log.

## Look inside the records
The tool's records are in `vendor_tool/data/brightwater.sqlite`. You can open that file in [DB Browser for SQLite](https://sqlitebrowser.org), or run a query from the top folder of your repo:

```sh
uv run --no-project --python 3.13 python -m sqlite3 vendor_tool/data/brightwater.sqlite "select name, role from staff"
```

Money is stored in cents. DonorBase shows the same records on screen.

## If something goes wrong
| What you see | What to do |
|---|---|
| The first visit takes about a minute | This is normal. Free sites sleep after 15 minutes without visitors |
| `requirements.txt` not found | Check that Root Directory is `vendor_tool` |
| The site never goes live | Check the Start Command, including `0.0.0.0` and `$PORT` |
| Errors about the Python version | Check `PYTHON_VERSION`. It needs all three numbers |
| Port 8000 is already in use | Use `--port 8001` and open http://localhost:8001 |

Still stuck after 20 minutes? Post the last 20 lines of the Render log in the help channel. Remove any key first.
