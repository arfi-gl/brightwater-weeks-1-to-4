# Brightwater: Weeks 1 to 4 of the FDE Full Stack project

A working version of the project that runs through the Forward Deployed Engineering (FDE) course. Learners play an engineer sent into a client's business to find out what's wrong, build something better and leave it in good hands.

The client is **Brightwater Children's Trust**, a charity that runs a children's home in Zambia. It bought an AI tool that picks which donors to write to and drafts the letters. Its staff have stopped trusting it. **The charity, its people and its records are all made up.**

> **Please keep this repo private.** It holds the answer keys and a finished solution, so learners shouldn't see it.

![The finished follow-up list in the client's CRM](screenshots/07-week-2-finished-list.jpg)

## Three ways to look at it
| You have | Do this |
|---|---|
| 10 minutes | Read [the walkthrough](docs/walkthrough.md). It has pictures, and there's nothing to install |
| 20 to 40 minutes | [Run it](#run-it) and follow the guided tour, clicking through every app yourself |
| An interest in the teaching | Read [how each week is designed](docs/course_design.md), then open `learners_get/` and `course_team/` |

## Run it
Everything runs on your own computer. You don't need any accounts or an AI key.

**1. Install `uv`,** a free tool that fetches Python and everything else. Skip this if you have it.

Mac or Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows, in PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then close the terminal and open a new one.

**2. Get the repo.**

```bash
git clone https://github.com/ahrazarfi/brightwater-weeks-1-to-4.git
```

```bash
cd brightwater-weeks-1-to-4
```

You can also choose **Code**, then **Download ZIP**, on GitHub. Extract the whole zip before you start.

**3. Start it.** On Mac or Linux:

```bash
bash start.sh
```

On Windows, double-click `start.bat`.

The first start needs internet and can take a few minutes. When it says "Ready", open **http://localhost:8150**. That page is the guided tour, and it links to everything else.

**The password everywhere is `brightwater`.** Press Ctrl+C in the terminal to stop.

## The four weeks
| Week | The client asks | Learners | Midweek surprise |
|---|---|---|---|
| **1** | "Can you make it work?" | Interview the client, trace a donor's complaint to its cause and log what's wrong. They don't fix anything yet | Can Friday's letters go out? |
| **2** | "Who should I follow up with this week, and why?" | Build the replacement inside the client's CRM: the rules, the AI letters and the checks that stop a bad one | A donor asks to be left alone |
| **3** | "What will it cost, and where does our data go?" | Compare three AI models without knowing which is which, work out the costs, and send less data to the AI | The treasurer pushes back |
| **4** | "Is anyone really using it?" | Study the results of a two-week trial, ship one improvement and hand the work over | Staff explain why they did or didn't use it |

It's one repo that grows each week, at about 5.75 hours a week. Week 5 is a break.

**There are no agents yet, on purpose.** In these weeks, ordinary code decides who to contact, the AI only drafts, and a person approves every letter. Learners start building agents in Week 6, with those rules and checks around them.

## How the parts fit together
```mermaid
flowchart LR
    P["Learner portal<br/>emails, files, calls"] --> L["Luke, the client<br/>played by AI"]
    P --> R["The learner's own repo"]
    V["The vendor's tool<br/>Week 1, has faults"] -. "replaced by" .-> C
    R --> C["DonorBase, the client's CRM<br/>learners add pages from Week 2"]
    C --> A["AI drafts a letter"]
    A --> K["Checks, then a person approves"]
    P --> O["One zip a week<br/>handed in on Olympus"]
```

Olympus is Great Learning's learning platform.

## What's in this repo
| Folder | What it holds |
|---|---|
| [`docs/`](docs/) | The walkthrough, and how each week is designed |
| [`learners_get/`](learners_get/) | Everything learners receive, in the order they receive it |
| [`finished_work/`](finished_work/) | One learner's complete repo at the end of Week 4 |
| [`course_team/`](course_team/) | Mentor guides, draft marking guides, answer keys, and strong and weak samples |
| [`apps/`](apps/) | The working apps. [What each one does](apps/README.md) |
| [`story/`](story/) | The story as one illustrated page. Download it and open it in a browser |
| [`screenshots/`](screenshots/) | Pictures of the main screens |

## What's live and what's saved
- **Live:** every app, list, check, block and test.
- **Saved:** the AI's words. Claude wrote the letters and Luke's answers earlier, and they're replayed here. That's why you don't need a key.

To ask Luke anything you like, create a file called `.env` in the top folder with one line, `ANTHROPIC_API_KEY=your-key`. Then start with `bash start.sh --live-luke`, or `start.bat --live-luke` on Windows. A call costs a few cents. Git ignores that file, so your key won't be uploaded.

## Where it stands
**Built and tested:** Weeks 1 to 4, the CRM, Luke's chat and the learner portal. The automatic tests pass.

**Not done yet:** a pilot with real learners, so the hours are estimates. Nothing is hosted online, and Weeks 6 to 10 aren't built. [What's still open](docs/course_design.md#whats-still-open) has the full list.

## If something goes wrong
| Problem | What to do |
|---|---|
| "This needs uv" | Install it with the line above, then open a new terminal |
| "Port … is already in use" | It's probably already running. Open http://localhost:8150, or stop the other one with Ctrl+C |
| A page looks different from the tour | Press **Start again** at the top of the tour, then reload the page |
| An app won't start | Look in `run/` for its log. The [walkthrough](docs/walkthrough.md) works without it |
