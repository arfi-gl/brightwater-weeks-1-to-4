"""Runs every app in the Weeks 1 to 4 demo, and the guide at http://localhost:8150. Start it with ../start.sh"""
import html
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

APPS = Path(__file__).resolve().parent
DEMO, RUN = APPS.parent, APPS.parent / "run"
PORT = 8150
# name: (port, folder of CRM pages, saved database). Each starts where the week before finished.
CRMS = {"week1": (8153, None, None), "week2_start": (8154, "week2_start", "week2_start"), "week2": (8155, "week2", "week2"),
        "week3": (8156, "week3", "week3"), "week4": (8157, "week4", "week4")}
SHOWN = {".md", ".py", ".csv", ".sql", ".txt", ".sh", ".html", ".json"}
FOLDERS = ("learners_get", "finished_work", "course_team", "docs", "screenshots", "story")
LIVE = "--live-luke" in sys.argv
WINDOWS = os.name == "nt"


def base_env():
    env = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "DATABASE_URL", "PYTHONPATH", "CLAUDE_MODEL")}
    return env | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}


def luke_key():
    """Read where it already is, only for --live-luke. It's never printed."""
    file = DEMO / ".env"
    if file.exists():
        for line in file.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "ANTHROPIC_API_KEY" and value.strip().strip("\"'"):
                return value.strip().strip("\"'")
    sys.exit("--live-luke needs a Claude key. Make a file called .env in this folder, holding one line: ANTHROPIC_API_KEY=your-key. Without the option, the demo uses saved answers.")


def serve(cwd, app, port, env=None):
    RUN.mkdir(exist_ok=True)
    with open(RUN / f"{port}.log", "w") as log:
        return subprocess.Popen([sys.executable, "-m", "uvicorn", app, "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
                                cwd=cwd, env=base_env() | (env or {}), stdout=log, stderr=log, start_new_session=True)


def crm(name, database=None):
    port, pages, _ = CRMS[name]
    env = {"DONORBASE_PASSWORD": "brightwater"}
    if pages:
        env |= {"DONORBASE_EDITING": "on", "DONORBASE_LOCAL": str(database or RUN / f"{name}.sqlite"), "ANTHROPIC_API_KEY": "replayed-letters",
                "DONORBASE_EXTENSIONS": str(APPS / "crm_pages" / pages), "PYTHONPATH": str(APPS / "replay")}
    return serve(APPS / "crm", "app.main:app", port, env)


def wait(port, process):
    for _ in range(160):
        if process.poll() is not None:
            break
        try:
            return urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1)
        except OSError:
            time.sleep(.25)
    raise RuntimeError(f"The app on port {port} didn't start. See {RUN / f'{port}.log'}")


def stop(processes):
    for p in processes:
        if p.poll() is None:
            p.terminate() if WINDOWS else os.killpg(p.pid, signal.SIGTERM)
    for p in processes:
        p.wait(10)


def reset():
    """Puts every CRM back to the start of its week, and the portal's made-up class back to day 3 of Week 2."""
    RUN.mkdir(exist_ok=True)
    for name, (_, _, saved) in CRMS.items():
        if saved:
            for extra in ("-wal", "-shm", "-journal"):
                (RUN / f"{name}.sqlite{extra}").unlink(missing_ok=True)
            shutil.copy(APPS / "databases" / f"{saved}.sqlite", RUN / "new.part")
            (RUN / "new.part").replace(RUN / f"{name}.sqlite")
    subprocess.run([sys.executable, "portal_demo.py"], cwd=APPS / "portal", env=base_env(), check=True)


# ---------- buttons in the guide that run a command, so nobody needs a terminal ----------
def commands():
    work, py = DEMO / "finished_work", sys.executable
    return {
        "check1": (work, [py, "checks/check_week01.py"]), "check2": (work, [py, "checks/check_week02.py"]),
        "check3": (work, [py, "checks/check_week03.py"]), "check4": (work, [py, "checks/check_week04.py"]),
        "tests": (work, [py, "-m", "pytest", "-v", "--no-header", "-p", "no:cacheprovider", "week02/test_my_fixes.py"]),
        "reveal": (work, [py, "compare/compare.py", "reveal"]),
        "sent_after": (work, [py, "compare/compare.py", "sent", "d0131"]),
        "sent_before": (APPS / "week2_repo", [py, "compare/compare.py", "sent", "d0131"])}


def tidy(name, text):
    if name == "tests":
        return "\n".join(re.sub(r"^.*::test_(\S+) (\w+).*", lambda m: f"{m[2]:8}{m[1].replace('_', ' ')}", line) for line in text.splitlines()
                         if "::test_" in line or re.search(r"\d+ (passed|failed)", line))
    if name.startswith("sent"):
        return text.split("--- Message ---")[-1].strip()
    return text.strip()


def run(name):
    cwd, command = commands()[name]
    r = subprocess.run(command, cwd=cwd, env=base_env() | {"COLUMNS": "120"}, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    return tidy(name, r.stdout + r.stderr), r.returncode


# ---------- the guide ----------
def guide_app():
    import markdown
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    css = (APPS / "guide/style.css").read_text(encoding="utf-8")

    def page(title, body):
        return HTMLResponse(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                            f'<link rel="icon" href="data:,"><title>{html.escape(title)}</title><style>{css}</style></head><body><nav aria-label="Demo"><div><a href="/">Guided tour</a>'
                            f'<a href="/files">All files</a><a href="/file/story/weeks_1_to_4.html">The story</a></div></nav><main>{body}</main></body></html>')

    def inside(path):
        target = (DEMO / path).resolve()
        if path.split("/")[0] not in FOLDERS or not target.is_relative_to(DEMO) or not target.is_file():
            raise HTTPException(404)
        return target

    @app.get("/health")
    def health():
        return {"ok": True}

    @app.get("/")
    def home():
        return page("Brightwater: a guided tour of Weeks 1 to 4", (APPS / "guide/guide.html").read_text(encoding="utf-8"))

    @app.get("/files")
    def files():
        def tree(folder):
            out = ""
            for p in sorted(folder.iterdir(), key=lambda p: (p.is_dir(), p.name)):
                if p.name in ("__pycache__",) or p.suffix == ".sqlite":
                    continue
                if p.is_dir():
                    inner = tree(p)
                    out += f"<li><details><summary>{html.escape(p.name)}</summary><ul>{inner}</ul></details></li>" if inner else ""
                else:
                    out += f'<li><a href="/file/{p.relative_to(DEMO).as_posix()}">{html.escape(p.name)}</a></li>'
            return out
        about = json.loads((APPS / "guide/folders.json").read_text(encoding="utf-8"))
        return page("All files", "<h1>All files</h1>" + "".join(
            f"<section><h2>{html.escape(about[f][0])}</h2><p>{html.escape(about[f][1])}</p><ul class='tree'>{tree(DEMO / f)}</ul></section>" for f in FOLDERS))

    @app.get("/file/{path:path}")
    def file(path: str):
        target = inside(path)
        if target.suffix not in SHOWN and not target.name.startswith(".git"):
            return FileResponse(target)
        if target.suffix == ".html" and path.startswith("story/"):
            return FileResponse(target)
        text = target.read_text(encoding="utf-8")
        if target.suffix == ".md":
            text = re.sub(r"(?m)^(?!\s*([-*>|]|\d+\.)).*[^\n]\n(?=\s*([-*]|\d+\.) )", lambda m: m[0] + "\n", text)  # lists need a blank line first
            body = markdown.markdown(text, extensions=["tables", "fenced_code", "nl2br"])
            body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
        else:
            body = f"<h1>{html.escape(target.name)}</h1><pre>{html.escape(text)}</pre>"
        return page(target.name, f'<p class="soft path">{html.escape(path)}</p><article>{body}</article>')

    @app.post("/run/{name}")
    def press(request: Request, name: str):
        if request.headers.get("x-demo") != "1":  # only the guide's own buttons
            raise HTTPException(403)
        if name == "reset":
            reset()
            return JSONResponse({"text": "Everything is back at the start. Reload any page you have open.", "ok": True})
        if name not in commands():
            raise HTTPException(404)
        try:
            text, code = run(name)
        except subprocess.TimeoutExpired:
            text, code = "This took too long. Try again.", 1
        return JSONResponse({"text": text, "ok": code == 0})
    return app


def announce(text):
    """Says it's ready only once the guide itself opens."""
    for _ in range(80):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=1)
            return print(text, flush=True)
        except OSError:
            time.sleep(.1)
    print(f"The guide didn't start on port {PORT}.", flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ports = [PORT, 8151, 8152, 8158, *(c[0] for c in CRMS.values())]
    for port in ports:
        with socket.socket() as s:
            if not WINDOWS:  # there, this option would hide a port that is in use
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", port))
            except OSError:
                sys.exit(f"Port {port} is already in use. Is the demo already running? Try http://localhost:{PORT}")
    luke = {"ANTHROPIC_API_KEY": luke_key()} if LIVE else {}
    reset()
    print("Starting the demo…", flush=True)
    running = {}
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        running[8151] = serve(APPS / "luke_chat", "app:app", 8151, luke) if LIVE else serve(APPS, "luke_demo:app", 8151)
        running[8152] = serve(APPS / "vendor_tool", "app:app", 8152)
        running[8158] = serve(APPS / "portal", "portal_demo:app", 8158)
        for name in CRMS:
            running[CRMS[name][0]] = crm(name)
        for port, process in running.items():
            wait(port, process)
        import threading
        import uvicorn
        ready = f"\nReady. Open http://localhost:{PORT}\nThe password everywhere is: brightwater\nLuke's chat: {'live, using your Claude key' if LIVE else 'saved answers'}\n\nPress Ctrl+C to stop everything."
        threading.Thread(target=announce, args=(ready,), daemon=True).start()
        uvicorn.run(guide_app(), host="127.0.0.1", port=PORT, log_level="warning")
    except (KeyboardInterrupt, RuntimeError) as e:
        print(e)
    finally:
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        stop(list(running.values()))
        print("Stopped.")


if __name__ == "__main__":
    main()
