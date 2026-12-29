@echo off
setlocal
set PYTHONUTF8=1
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto python
py -3 "%~dp0tools\local_launcher.py" %*
exit /b %errorlevel%
:python
where python >nul 2>nul
if errorlevel 1 goto browser
python -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto browser
python "%~dp0tools\local_launcher.py" %*
exit /b %errorlevel%
:browser
if not "%~1"=="" (
  echo Python 3.11+ is required for CLI options. Open editor\workspace.html for offline editing.
  exit /b 1
)
start "" "%~dp0editor\workspace.html"
exit /b %errorlevel%
