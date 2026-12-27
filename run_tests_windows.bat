@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pytest -q
pause
