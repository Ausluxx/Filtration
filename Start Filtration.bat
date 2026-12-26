@echo off
setlocal
title Filtration
cd /d "%~dp0"
if not exist "app\index.html" (
  echo The app folder was not found next to this file.
  echo Right-click the ZIP file, choose "Extract All", and start Filtration from the extracted folder.
  pause
  exit /b 1
)
where powershell >nul 2>nul
if errorlevel 1 goto trypython
powershell -NoLogo -NoProfile -ExecutionPolicy Bypass -File "server\server.ps1" %*
if not errorlevel 1 exit /b 0
echo.
echo PowerShell could not start the server. Trying Python instead.
:trypython
where py >nul 2>nul && (py -3 serve.py & goto done)
where python >nul 2>nul && (python serve.py & goto done)
echo.
echo Filtration could not start: PowerShell is blocked and Python is not installed.
echo Install Python from https://www.python.org/downloads/ and start Filtration again.
:done
pause
