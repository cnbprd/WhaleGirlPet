@echo off
chcp 65001 >nul
cd /d "F:\WhaleGirlPet"
set DEV=
set /p DEV=输入设备编号（直接回车=系统默认）:
echo.
if "%DEV%"=="" (
  ".venv\Scripts\python.exe" "tools\mic_live_test.py" --seconds 8
) else (
  ".venv\Scripts\python.exe" "tools\mic_live_test.py" --device %DEV% --seconds 8
)
pause
