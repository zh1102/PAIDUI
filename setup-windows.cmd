@echo off
setlocal
cd /d "%~dp0"
title Queue Map - Windows Setup
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup-windows.ps1"
if errorlevel 1 (
  echo.
  echo Setup failed. Read the error above, then run this file again.
  pause
  exit /b 1
)
call "%~dp0launch-windows.cmd"
