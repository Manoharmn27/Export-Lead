@echo off
cd /d "%~dp0"
python -m app --open %*
if errorlevel 1 pause
