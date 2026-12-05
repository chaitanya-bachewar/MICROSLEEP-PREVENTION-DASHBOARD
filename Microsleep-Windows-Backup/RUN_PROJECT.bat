
@echo off
title Microsleep Prevention Dashboard

cd /d "%~dp0"

echo Starting Microsleep Prevention Dashboard...
echo.

".venv\Scripts\python.exe" "drowsiness_detection.py"

echo.
echo Project has stopped.
pause
