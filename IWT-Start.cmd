@echo off
setlocal
set PYTHONUTF8=1
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto python
py -3 "%~dp0tools\production_center.py" %*
exit /b %errorlevel%
:python
where python >nul 2>nul
if errorlevel 1 goto browser
python -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto browser
python "%~dp0tools\production_center.py" %*
exit /b %errorlevel%
:browser
if not "%~1"=="" (
  echo Install Python 3.11+ for command line and desktop tools.
  exit /b 1
)
start "" "%~dp0editor\production.html"
exit /b %errorlevel%
