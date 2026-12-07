@echo off
rem Open the radar dashboard hub (hot + intel tabs) in default browser
if not exist "%~dp0radar-output\index.html" if exist "%~dp0assets\hub.html" copy /Y "%~dp0assets\hub.html" "%~dp0radar-output\index.html" >nul
start "" "%~dp0radar-output\index.html"
