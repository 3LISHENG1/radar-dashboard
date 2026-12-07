@echo off
cd /d "%~dp0"
echo Updating radar data, please wait about 1 minute...
python scripts\refresh.py
if exist "%~dp0assets\hub.html" copy /Y "%~dp0assets\hub.html" "%~dp0radar-output\index.html" >nul
start "" "%~dp0radar-output\index.html"
