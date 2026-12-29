@echo off
rem Starts the whole demo. Open http://localhost:8150 when it says it's ready. Press Ctrl+C to stop everything.
cd /d "%~dp0"
where uv >nul 2>nul
if errorlevel 1 (
  echo This needs uv. README.md says how to install it.
  pause
  exit /b 1
)
set PYTHONPATH=
set PYTHONHOME=
set VIRTUAL_ENV=
set PYTHONUTF8=1
uv run -q --no-project --python 3.13 --with-requirements apps/requirements.txt python -B apps/demo.py %*
pause
