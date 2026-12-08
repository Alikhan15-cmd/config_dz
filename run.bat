@echo off
setlocal
chcp 65001 >nul
set "INPUT=%~1"
if not defined INPUT set "INPUT=%~dp0examples\web_service.cfg"

set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo Python environment not found. Run the setup commands from README.md.
  set "STATUS=2"
  goto finish
)
"%PYTHON%" "%~dp0src\main.py" --input "%INPUT%"
set "STATUS=%ERRORLEVEL%"
:finish
echo.
if not "%STATUS%"=="0" echo Conversion failed with exit code %STATUS%.
echo Press any key to close this window.
pause >nul
exit /b %STATUS%
