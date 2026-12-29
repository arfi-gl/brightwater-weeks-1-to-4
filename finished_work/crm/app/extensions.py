"""Finds the folders in extensions/ and adds each one to the CRM and its menu.

An extension is a folder with an __init__.py that sets TITLE and router. It may also have setup(), run at start-up,
and a templates/ folder. If one can't load, the rest of the CRM still works and its page shows the reason.
"""
import importlib
import os
import sys
import traceback
from pathlib import Path

from fastapi import APIRouter, Request

FOLDER = Path(os.getenv("DONORBASE_EXTENSIONS") or Path(__file__).resolve().parent.parent / "extensions")


def _broken(name, why, pages):
    router = APIRouter()

    @router.get("/")
    def page(request: Request):
        return pages.TemplateResponse(request, "broken.html", {"name": name, "why": why}, status_code=500)
    return router


def load(app, pages):
    """Returns the menu: [(address, title)]."""
    menu = []
    if not FOLDER.is_dir():
        return menu
    sys.path.insert(0, str(FOLDER))
    for folder in sorted(p for p in FOLDER.iterdir() if (p / "__init__.py").exists()):
        try:
            found = importlib.import_module(folder.name)
            if hasattr(found, "setup"):
                found.setup()
            title, router = found.TITLE, found.router
        except Exception:
            traceback.print_exc()
            title, router = folder.name.replace("_", " ").capitalize(), _broken(folder.name, traceback.format_exc(limit=-2), pages)
        app.include_router(router, prefix=f"/x/{folder.name}")
        menu.append((f"/x/{folder.name}/", title))
    return menu
