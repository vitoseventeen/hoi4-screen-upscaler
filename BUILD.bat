@echo off
REM Build Crisp UI without the GUI.   BUILD.bat 1.4        (scale: 1.0 1.25 1.4 1.5 1.9 2.1 ...)
REM Adds mods of the active launcher playset. Close the Paradox launcher first.
set SCALE=%~1
if "%SCALE%"=="" set SCALE=1.4
python -m pip install --quiet pillow numpy scipy fonttools
python "%~dp0tools\crisp.py" build --scale %SCALE% --playset
pause
