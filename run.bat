@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto check
echo Creating virtual environment...
py -m venv .venv 2>nul || python -m venv .venv
if not exist ".venv\Scripts\python.exe" goto nopython

:check
".venv\Scripts\python.exe" -c "import psutil, sklearn" 2>nul && goto run
echo Installing packages. This needs internet and may take a few minutes...
".venv\Scripts\python.exe" -m pip install --default-timeout=120 --retries 10 -r requirements.txt || goto failed

:run
echo Starting TECHPAL AI...
".venv\Scripts\python.exe" main.py || goto failed
exit /b 0

:nopython
echo Python was not found. Install Python 3.10 or newer and tick "Add Python to PATH".
pause
exit /b 1

:failed
echo Something went wrong. Copy the messages above and share them.
pause
exit /b 1
