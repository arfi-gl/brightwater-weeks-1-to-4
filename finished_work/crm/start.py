"""Run your own copy of the CRM on this computer.

    uv run --no-project --python 3.13 --with-requirements requirements.txt python start.py

Add --reset to throw away your changes and go back to Brightwater's records.
Settings are read from the file .env in this folder, if there is one. That file never goes to GitHub.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def settings():
    file = HERE / ".env"
    if file.exists():
        for line in file.read_text(encoding="utf-8-sig").splitlines():
            name, found, value = line.partition("=")
            if found and not name.strip().startswith("#"):
                os.environ.setdefault(name.strip(), value.strip().strip("\"'"))
    os.environ.setdefault("DONORBASE_PASSWORD", "brightwater")
    os.environ["DONORBASE_EDITING"] = "on"


if __name__ == "__main__":
    os.chdir(HERE)
    settings()
    if "--reset" in sys.argv:
        from app import setup
        setup.main(reset_first=True)
    else:
        import uvicorn
        port = int(os.getenv("PORT", "8020"))
        print(f"Open http://localhost:{port}   Password: the one in .env, or brightwater")
        uvicorn.run("app.main:app", host="127.0.0.1", port=port, reload=True, reload_dirs=[str(HERE / "app"), str(HERE / "extensions")])
