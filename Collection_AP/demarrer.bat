@echo off
cd /d "%~dp0"
echo Ouvrez http://127.0.0.1:8765 dans votre navigateur.
py -3 server.py
if errorlevel 1 pause
