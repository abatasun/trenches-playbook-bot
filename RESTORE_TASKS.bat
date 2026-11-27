@echo off
rem [K189d] Rollback: kembalikan definisi task dari logs\task_backup\*.xml
setlocal
cd /d D:\bots\trenches-playbook-bot
net session >nul 2>&1
if not "%ERRORLEVEL%"=="0" (
    echo Meminta hak Administrator ^(klik Yes^)...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)
for %%T in (TrenchesK1Paper TrenchesCollectGMGN TrenchesLivePaperSOL RegimeEngine) do (
    if exist "logs\task_backup\%%T.xml" (
        echo restore %%T ...
    ) else (
        echo backup tidak ada: %%T
    )
)
powershell -NoProfile -ExecutionPolicy Bypass -File "D:\bots\trenches-playbook-bot\tools\_restore_tasks.ps1"
pause
