# DonorBase, your copy

    uv run --no-project --python 3.13 --with-requirements requirements.txt python start.py

| Folder | What it holds |
|---|---|
| `extensions/` | **Your work goes here.** Each folder adds a page to the CRM |
| `app/` | The CRM. Read it as much as you like. You shouldn't need to change it |
| `data/` | Brightwater's records, and `local.sqlite`, your own editable copy |

Two things you may want from the CRM in your own code:

- `db.query("select * from gifts where donor_id = ?", ("d0001",))` in `app/db.py` runs any question against the records, on your computer and online.
- `edit.add(...)` and `edit.update(...)` in `app/edit.py` change a record, and put the change in the history so it can be undone.
