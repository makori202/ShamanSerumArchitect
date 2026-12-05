@echo off
cd /d "%~dp0"
python -m pip install -q -r requirements.txt
python -m shaman_serum calibrate
echo.
echo Done. Open the presets in User / Shaman_Architect / _calibration and follow CALIBRATION.md
pause
