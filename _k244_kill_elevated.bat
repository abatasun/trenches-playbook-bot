@echo off
rem K244 09/12: kill engine RH elevated - TANPA PID hardcoded (anti PID-reuse).
rem Lapis 1: schtasks /End RegimeEngine (di ps1). Lapis 2: window-title filter.
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Regime*" 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *regime_live*" 2>nul
exit /b 0
