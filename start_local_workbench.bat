@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Starting YAO LAB Literature Workbench at http://127.0.0.1:8765 ...
start "" "http://127.0.0.1:8765"
python server.py --port 8765
pause
