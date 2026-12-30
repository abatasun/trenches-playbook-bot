@echo off
taskkill /F /PID 14940 /T 2>nul
taskkill /F /PID 6528 /T 2>nul
taskkill /F /PID 6860 /T 2>nul
taskkill /F /PID 7176 /T 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Regime*" 2>nul
exit /b 0
