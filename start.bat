@echo off
cd /d "%~dp0"
if not exist venv (
  echo Creating venv...
  python -m venv venv
  call venv\Scripts\pip install -q -r requirements.txt
)
echo Video Studio - CLI tool (no web server)
echo Activating venv. Run: python burn_finish.py --help
cmd /k venv\Scripts\activate.bat
