@echo off
setlocal
if "%~1"=="" (
  echo Usage: run.bat path-to-config.cfg 1>&2
  exit /b 2
)
py -3 "%~dp0src\main.py" --input "%~1"
exit /b %errorlevel%
