"""Check that your Week 1 work is complete. It cannot tell you whether your findings are right.

    uv run --no-project --python 3.13 python checks/check_week01.py
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = "52c90000ba25e4b28f263a098ad7d9cc1efe03c1c2ab6b58c92b9e7ecc868dde"  # the vendor's app.py, as you received it
ROWS = ["What happens", "Evidence", "Cause", "Who it affects", "Severity", "What the AI said", "How I checked"]
PROMPTS = {"", "Found it, missed it or got it wrong?"}


def read(name):
    path = ROOT / "week01" / name
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def defects(log):
    """Each '## Defect ...' section, as {row: what you wrote}."""
    out = []
    for part in re.split(r"^## ", log, flags=re.M):
        if part.startswith("Defect"):
            rows = dict(re.findall(r"^\| \*\*(.+?)\*\* \|(.*)\|[ \t]*$", part, flags=re.M))
            out.append((part.splitlines()[0], {k: v.strip() for k, v in rows.items()}))
    return out


def main():
    results = []
    check = lambda ok, good, fix: results.append((bool(ok), good if ok else fix))
    problem, review, log = map(read, ("problem_statement.md", "ai_review.md", "defect_log.md"))

    check(len(problem.split("(Write three or four sentences here.)")[-1].split("## The problem in my own words")[-1].split()) >= 25,
          "Problem statement is written", "Write the problem in your own words in week01/problem_statement.md")
    measures = [[c.strip() for c in row.strip("|").split("|")] for row in re.findall(r"^\|.*\|[ \t]*$", read("success_measures.md"), flags=re.M)[2:]]
    full = sum(len(m) >= 4 and all(m[:4]) for m in measures)  # Week 4 adds a column
    check(full >= 2, f"{full} success measures agreed", f"{full} of 2 success measures have every column filled in, in week01/success_measures.md")
    parts = re.split(r"^## ", read("discovery.md"), flags=re.M)
    rows = lambda title, width: sum(len(r) == width and all(r) for p in parts if p.startswith(title)
                                    for r in ([c.strip() for c in line.strip().strip("|").split("|")] for line in re.findall(r"^\|.*\|[ \t]*$", p, flags=re.M)[2:]))
    systems, checked = rows("Systems", 4), rows("What the records", 3)
    check(systems >= 3, f"{systems} systems mapped", f"{systems} of 3 systems have every column filled in, in week01/discovery.md")
    check(checked >= 2, f"{checked} things the AI said about the records checked", f"{checked} of 2 things the AI said about the records are checked, in week01/discovery.md")
    risks = [p for p in parts if p.startswith("The two biggest risks")]
    check(risks and len(re.findall(r"^\d\.[ \t]*\S+", risks[0], flags=re.M)) >= 2, "Two risks written down", "Write the two biggest risks in week01/discovery.md")
    check(len(review.split()) >= 50, "AI review is saved", "Save the AI's full review as week01/ai_review.md")

    check(re.search(r"\*\*Link to my deployed tool:\*\*\s*<?https://\S+", log), "Link to your tool is in the defect log",
          "Add the link to your deployed tool at the top of week01/defect_log.md")
    done = [title for title, rows in defects(log) if all(rows.get(r, "") not in PROMPTS for r in ROWS)]
    check(len(done) >= 5, f"{len(done)} defects are filled in",
          f"{len(done)} of 5 defects have every row filled in. Start each one with '## Defect'")
    for title, rows in defects(log):
        missing = [r for r in ROWS if rows.get(r, "") in PROMPTS]
        if 0 < len(missing) < len(ROWS):
            check(False, "", f"'{title}' is missing: {', '.join(missing)}")

    code = (ROOT / "vendor_tool" / "app.py").read_bytes().replace(b"\r\n", b"\n")
    check(hashlib.sha256(code).hexdigest() == TOOL, "The vendor's tool is unchanged",
          "vendor_tool/app.py has changed. Undo it with: git checkout vendor_tool/app.py")
    keys = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts
            and p.suffix in {".md", ".py", ".txt", ".env", ".sh", ".html", ""} and re.search(rb"sk-ant-\w", p.read_bytes())]
    check(not keys, "No Claude key found in your files", f"A Claude key is in {', '.join(keys)}. Remove it and tell your mentor")

    for ok, text in results:
        print("OK     " if ok else "TO DO  ", text)
    left = sum(not ok for ok, _ in results)
    print("\nEverything is in place. Save it to GitHub, then make your zip on the Hand in page of the portal." if not left else f"\n{left} thing{'s' if left > 1 else ''} to do.")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
