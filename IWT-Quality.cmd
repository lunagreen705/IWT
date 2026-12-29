@echo off
setlocal
set PYTHONUTF8=1
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto python
py -3 "%~dp0tools\part1_quality.py" --run --open
set "RC=%errorlevel%"
if not "%RC%"=="0" pause
exit /b %RC%
:python
where python >nul 2>nul
if errorlevel 1 goto missing
python -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto missing
python "%~dp0tools\part1_quality.py" --run --open
set "RC=%errorlevel%"
if not "%RC%"=="0" pause
exit /b %RC%
:missing
echo Python 3.11+ is required. No installation or download was performed.
pause
exit /b 1
