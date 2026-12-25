@echo off
cd /d "%~dp0"
echo =============================================
echo Fixing School Management System database...
echo =============================================
py manage.py makemigrations school
if errorlevel 1 goto error
py manage.py migrate
if errorlevel 1 goto error
echo.
echo Database tables created successfully.
echo Now run: py manage.py createsuperuser
pause
exit /b 0
:error
echo.
echo Something went wrong. Check the error above.
pause
exit /b 1
