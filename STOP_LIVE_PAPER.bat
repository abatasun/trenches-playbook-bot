@echo off
REM ============================================================
REM  STOP_LIVE_PAPER.bat - Hentikan Trenches Live Paper Runner
REM ============================================================
echo [Trenches] Menghentikan task TrenchesLivePaper...
schtasks /end /tn "TrenchesLivePaper" 2>nul
schtasks /delete /tn "TrenchesLivePaper" /f 2>nul

echo [Trenches] Menutup proses python live_paper yang tersisa...
wmic process where "CommandLine like '%%live_paper.py%%'" call terminate 2>nul

echo [Trenches] Selesai.
