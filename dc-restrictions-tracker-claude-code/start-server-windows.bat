@echo off
rem Serves this folder at http://localhost:8000 and opens the tracker.
cd /d "%~dp0"
start "" http://localhost:8000/index.html
python -m http.server 8000 || py -m http.server 8000
pause
