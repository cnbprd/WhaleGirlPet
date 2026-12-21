@echo off
chcp 65001 >nul
cd /d "F:\WhaleGirlPet"
echo ============================================
echo  大肥鱼 - 麦克风诊断（在你自己桌面运行）
echo ============================================
echo.
echo 先逐个输入设备打分，请保持安静 2 秒。
echo.
".venv\Scripts\python.exe" "tools\mic_probe.py" pick --seconds 2
echo.
echo --------------------------------------------
echo 如果 speech%% 明显抬起，记下最高分的 #编号；
echo 再用下面命令单独测那个设备：
echo   .venv\Scripts\python.exe tools\mic_probe.py test --device 编号 --seconds 8
echo --------------------------------------------
echo.
pause
