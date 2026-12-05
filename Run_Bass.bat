@echo off
cd /d "%~dp0"
echo SHAMAN SERUM ARCHITECT - bass generator for Serum 2
echo.
python -m pip install -q -r requirements.txt
python -m shaman_serum list
echo.
set /p STYLE=Style (for example goa_roll):
set /p COUNT=How many variations (for example 6):
python -m shaman_serum bass --style %STYLE% --count %COUNT%
echo.
echo Done. In Serum 2 press the preset browser refresh, then look under User / Shaman_Architect.
pause
