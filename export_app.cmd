@echo off
call .venv\Scripts\activate
pyinstaller --onefile main.py

echo Exported.
pause