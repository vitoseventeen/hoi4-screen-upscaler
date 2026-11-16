@echo off
REM Re-render only the fonts of an installed build (~3 min).
REM   CHANGE_FONT.bat 1.4 "C:\Fonts\MyFont-Regular.ttf;C:\Fonts\MyFont-Bold.ttf"
REM   CHANGE_FONT.bat 1.4 default
if "%~2"=="" (echo Usage: CHANGE_FONT.bat ^<scale^> ^<font.ttf^|default^> & pause & exit /b 1)
if /i "%~2"=="default" (
  python "%~dp0tools\crisp.py" build --scale %~1 --playset --fonts-only
) else (
  python "%~dp0tools\crisp.py" build --scale %~1 --playset --fonts-only --font custom --font-file "%~2"
)
pause
