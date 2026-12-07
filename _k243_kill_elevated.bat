@echo off
rem K243 08/12: kill python engine RH elevated (PID 14036, 21852 + turunannya)
taskkill /F /PID 14036 /T 2>nul
taskkill /F /PID 21852 /T 2>nul
rem fallback: window-title based
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Regime*" 2>nul
exit /b 0
