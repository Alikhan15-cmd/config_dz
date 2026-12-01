@echo off
setlocal
chcp 65001 >nul
set "INPUT=%~1"
if not defined INPUT set "INPUT=%~dp0examples\web_service.cfg"

if exist "%USERPROFILE%\AppData\Local\Programs\Python\Python312\python.exe" (
  "%USERPROFILE%\AppData\Local\Programs\Python\Python312\python.exe" "%~dp0src\main.py" --input "%INPUT%"
) else (
  py -3 "%~dp0src\main.py" --input "%INPUT%"
)
set "STATUS=%ERRORLEVEL%"
echo.
if not "%STATUS%"=="0" echo Conversion failed with exit code %STATUS%.
echo Press any key to close this window.
pause >nul
exit /b %STATUS%
