@echo off
chcp 65001 >nul
cd /d "F:\WhaleGirlPet"
set DEV=31
set /p DEV=输入设备编号（直接回车=31，系统默认输入填 default）:
if /i "%DEV%"=="default" (
  ".venv\Scripts\python.exe" "tools\mic_probe.py" test --seconds 6
) else (
  ".venv\Scripts\python.exe" "tools\mic_probe.py" test --device %DEV% --seconds 6
)
echo.
echo 现在回放刚才的录音；如果你听不到自己的声音，说明输入端点没有信号。
start "" "build\mic_probe.wav"
pause
