@echo off
cd /d "%~dp0"
py manage.py makemigrations school
if errorlevel 1 pause & exit /b 1
py manage.py migrate
if errorlevel 1 pause & exit /b 1
py manage.py runserver
pause
