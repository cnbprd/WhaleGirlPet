@echo off
chcp 65001 >nul
cd /d "F:\WhaleGirlPet"
".venv\Scripts\python.exe" "tools\mic_live_test.py" --device 31 --seconds 8 --auto-close 5
