@echo off
setlocal
cd /d "%~dp0"
title Queue Map - keep this window open
set "ANDROID_HOME=%~dp0runtime\windows\android-sdk"
set "ANDROID_SDK_ROOT=%ANDROID_HOME%"
set "ANDROID_USER_HOME=%~dp0runtime\windows\android-user"
set "ANDROID_AVD_HOME=%~dp0runtime\windows\android-avd"
set "PYTHONIOENCODING=utf-8"
if not exist "%~dp0runtime\windows\python\python.exe" (
  echo Please run setup-windows.cmd first.
  pause
  exit /b 1
)
"%~dp0runtime\windows\python\python.exe" "%~dp0start_windows.py"
if errorlevel 1 pause
