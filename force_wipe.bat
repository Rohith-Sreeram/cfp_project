@echo off
taskkill /F /IM python.exe /T 2>NUL
del /f /q attendance.db
rd /s /q static\uploads
mkdir static\uploads
echo "Database and uploads have been wiped."
