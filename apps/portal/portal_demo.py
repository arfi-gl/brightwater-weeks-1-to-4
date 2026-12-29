"""The learner portal with a made-up class, for the demo. build_demo.py puts this beside the portal's own files.

Run by itself, it puts the class back to the start.
"""
import os
import sys
from pathlib import Path

os.environ.update(PORTAL_DEMO="on", PORTAL_DATA=str(Path(__file__).resolve().parents[2] / "run/portal"))
from app import db  # noqa: E402

import demo_class  # noqa: E402

db.setup()
if __name__ == "__main__":
    demo_class.fill(reset=True)
    sys.exit()
demo_class.fill()
from app.main import app  # noqa: E402, F401
