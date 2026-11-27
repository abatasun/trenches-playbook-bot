@echo off
rem [K189 27/11] Daftarkan lane K1 + collector GMGN + regime SOL.
rem WAJIB jalan sebagai Administrator (klik kanan - Run as administrator).
cd /d D:\bots\trenches-playbook-bot
set B=D:\bots\trenches-playbook-bot

schtasks /create /tn "TrenchesK1Paper" /tr "%B%\RUN_K1_PAPER.bat" /sc minute /mo 15 /f
schtasks /create /tn "TrenchesCollectGMGN" /tr "%B%\RUN_COLLECT_GMGN.bat" /sc minute /mo 20 /f
schtasks /create /tn "TrenchesLivePaperSOL" /tr "%B%\RUN_SOLANA.bat" /sc minute /mo 10 /f

for %%T in (TrenchesK1Paper TrenchesCollectGMGN TrenchesLivePaperSOL) do (
  schtasks /query /tn "%%T" /fo list | findstr /i "TaskName Status"
)
pause
