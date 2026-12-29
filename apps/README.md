# The apps

`../start.sh` (or `../start.bat`) starts all of these together. The password is `brightwater`.

| App | Address | What it is |
|---|---|---|
| Guided tour | http://localhost:8150 | Start here |
| Luke's chat, `luke_chat/` | http://localhost:8151 | The client, played by AI. He knows what staff complain about but not the causes, and he won't coach learners |
| Vendor's tool, `vendor_tool/` | http://localhost:8152 | The tool learners investigate in Week 1. **Its faults are deliberate** |
| CRM, `crm/` | http://localhost:8153 | The shared, view-only copy for Week 1 |
| | http://localhost:8154 | Start of Week 2, with an empty follow-up page |
| | http://localhost:8155 | Finished Week 2 |
| | http://localhost:8156 | Finished Week 3 |
| | http://localhost:8157 | Finished Week 4 |
| Learner portal, `portal/` | http://localhost:8158 | Learners sign in as `jordan@example.org`, mentors as `priya@example.org` and the course team as `admin@example.org` |

- **The CRM is one codebase.** Learners add pages to it as extensions, and `crm_pages/` holds those pages at each stage.
- **`replay/`** stands in for the AI and returns letters Claude wrote earlier.
- **`databases/`** holds the starting records for each stage. Your changes go to `../run/`, and every start puts them back to the beginning.
- **`week2_repo/`** is a learner's repo before Week 3's privacy change. The tour uses it to show the difference.
- **`demo.py`** starts and stops everything.

It's built with Python, FastAPI and SQLite. Learners' online copies are designed to use Postgres.
