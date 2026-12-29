# Week 3: "What will it cost, and where does our data go?"

This week the client's treasurer decides whether your work stays. You'll compare three AI models, work out what the page costs and saves, find out where donors' information goes, and plan what happens after the trial. Plan for about **5.75 hours**.

Start with [Howard's message](howard_message.md) and [Luke's](luke_trial.md).

**In the records, today is still Monday 30 November 2026.**

## What to do
| Step | Time | What you do |
|---|---|---|
| 1 | 30 min | Add this week's files. Write your pass mark for a letter, **before you see any** |
| 2 | 40 min | Score 15 letters without knowing which AI wrote them, then reveal |
| 3 | 1 hr 30 | Work out the costs, on a new page in your CRM. Look into Howard's P.S. |
| 4 | 45 min | Trace what leaves Brightwater, and send less |
| 5 | 30 min | Ship version 1.1, so staff can say how useful each letter is |
| 6 | 30 min | On day 4, Howard will write again. Answer him |
| 7 | 1 hr 20 | Plan the rollout, reply to Howard, run the self-check, make your zip and hand it in |

## Step 1: add the files and set your pass mark
Unzip `week03.zip` into the **top folder** of your repo, and let it replace files. It replaces one file you were given last week, `claude.py`. **None of your own files change.** Your CRM's menu now has "AI costs".

Save it to GitHub, so that your online CRM gets the new files too:

```sh
git add .
```

```sh
git commit -m "Add Week 3 files"
```

```sh
git push
```

Render updates your site by itself in a few minutes. Check that "AI costs" is in the menu there too.

Then fill in `week03/pass_mark.md`. If you write it after reading the letters, you'll write it to fit your favourite.

## Step 2: score 15 letters
Three AI models wrote to the same five donors, with the same facts and the same instructions:

| Model | Where it runs |
|---|---|
| Claude Opus 5.6 | On the provider's computers. The one your CRM uses |
| Claude Haiku 5.5 | On the provider's computers. Much smaller and cheaper |
| Qwen 3.5, 4B | On one ordinary computer, with free software called Ollama |

From the top folder of your repo:

```sh
uv run compare/compare.py make
```

Open `week03/letters_to_score.md` and fill in `week03/model_scores.csv`. For each letter, would you send it **exactly as it is**? If not, say what is wrong. Allow a minute or two each. Then:

```sh
uv run compare/compare.py reveal
```

Don't open `recorded.json` or `course_scores.csv` in `compare/` before then. They have the names in them.

The results also show how we scored a larger set: these letters, and the same models' letters to five more donors. **Does the larger set change your mind? How sure can five letters make you?**

**Try the smaller Claude model yourself.** Add this line to `crm/.env`, restart the CRM and draft two or three letters. Then remove the line.

```
CLAUDE_MODEL=claude-haiku-5-5
```

**If you have time**, write the letters again with your own instructions. See the [local model guide](local_model.md). It's optional.

## Step 3: work out the costs
Write `crm/extensions/ai_costs/costs.py`. The page shows what your sums return.

- Calls are counted from now on, so **draft, approve, reject and send a few letters** to see figures.
- `timings.csv`, in the same folder, is the times staff wrote down. **Read every row before you add them up.**
- **Your practice letters count too.** If you write six and send two, the page shows three times the real cost. Decide which figure is fair to give Howard, and say how you got it.
- **Choose a normal month.** Count how many letters were needed in each of the last 12 months, not only the latest. Say in your note how you chose.
- **Go back to `week01/success_measures.md`.** The timing sheet tells you how long letters took before. Fill in what you now know under "How it is today".
- **Look into Howard's P.S.** Each gift in the records has a `thank_you_sent_on` date. Can you compare people who were thanked quickly with people who weren't?

## Step 4: where the data goes
Fill in `week03/data_map.md`. To see exactly what your CRM sends to the AI for one donor:

```sh
uv run compare/compare.py sent d0131
```

Then cut it down. Does the AI need everything you send? **Could it write the letter without knowing who it is to?** If your `letters.py` has a function called `finish(text, facts)`, each letter goes through it when it comes back, so your CRM can fill things in.

Draft and read a letter after any change here.

## Step 5: ship version 1.1
Luke wants to know whether staff find the letters useful. This time you change the page itself: `__init__.py`, `store.py` and the templates in `crm/extensions/follow_up_list/`. They're yours from now on.

| What to add | Details |
|---|---|
| Two columns on `follow_up_letters` | `rating`, a whole number from 1 to 5, and `feedback`, text. Use exactly these names, because Week 4 reads them |
| Two fields on the letter's page | Named `rating` and `feedback`. Staff can give a rating when they approve **or** reject. Both are optional |

- **Your online CRM already has letters in it.** Adding a column mustn't lose them. `add_column()` in `store.py` shows how that's done.
- Your page still has to work for someone who ignores both fields.
- Push it, try it on your online CRM, then tell the team in `week03/version_1_1.md`. A few lines is enough.

## Step 7: what happens after January
Howard's fourth question is the one clients ask when they're ready to say yes. Cover three things in your note:

| He asks | Think about |
|---|---|
| **When does it pay for itself?** | Use the monthly saving from your own sums. If the answer is disappointing, say so. Is saved time the main reason to keep the page? |
| **How do we get from a trial to everyday use?** | Three or four stages. For each one: who uses it, what you'd check before moving on, and what would make you stop. Your measures from Week 1 will help |
| **How should we pay you?** | A further trial, a fixed piece of work, or by results. Who takes the risk in each? For "by results", could you both agree on what the result was? |

## What to hand in
| File in your repo | What it holds |
|---|---|
| `week03/pass_mark.md` | What makes a letter good enough, written first |
| `week03/model_scores.csv` and `model_results.md` | Your scores, and what each model did |
| `crm/extensions/ai_costs/costs.py` | Your sums |
| `crm/extensions/follow_up_list/letters.py` | What the AI is sent now |
| `week03/data_map.md` | Where donors' information goes |
| `week03/version_1_1.md` | Your message to staff about version 1.1 |
| `week01/success_measures.md` | Today's figure for staff time, now that you have one |

**Your note to Howard:** reply to his first email in the portal. Up to a page and a half: what it costs, what it's worth, where the data goes, which model you recommend, and what happens after January.

Save everything to GitHub again, and check that the AI costs page works on your online CRM. Then run the self-check:

```sh
uv run checks/check_week03.py
```

Then go to **Hand in** in the portal. It puts these files and your note into one zip, which you **upload to Olympus**.

## Using AI
Use it as much as you like, and say where you did. **Score the letters yourself.** The point of this week is your judgement, and an AI may favour writing like its own.
