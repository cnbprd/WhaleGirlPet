@echo off
chcp 65001 >nul
cd /d "F:\WhaleGirlPet"
echo ==== OUTSIDE AGENT %DATE% %TIME% ==== > "build\mic_outside.log"
".venv\Scripts\python.exe" "tools\mic_probe.py" list >> "build\mic_outside.log" 2>&1
".venv\Scripts\python.exe" "tools\mic_probe.py" pick --seconds 1.5 >> "build\mic_outside.log" 2>&1
".venv\Scripts\python.exe" "tools\mic_probe.py" test --device 31 --seconds 4 >> "build\mic_outside.log" 2>&1
echo ==== DONE ==== >> "build\mic_outside.log"
