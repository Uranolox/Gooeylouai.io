@echo off
setlocal
cd /d "%~dp0"
where.exe node >nul 2>nul
if errorlevel 1 (
  echo Install Node.js 20 or later, then reopen this file.
  pause
  exit /b 1
)
node server.cjs
if errorlevel 1 pause
endlocal
