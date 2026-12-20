@echo off
setlocal
cd /d "%~dp0"
title Pad Link setup

rem Run from source: creates .venv on first use, then opens the Pad Link window.
if not exist ".venv\Scripts\python.exe" (
  echo [setup] Membuat virtualenv...
  python -m venv .venv || (echo Python tidak ditemukan. Install Python 3.10+ dari python.org dulu. & pause & exit /b 1)
)

rem Install dependencies when requirements.txt changed (delete .venv\deps.ok to force)
fc /b requirements.txt ".venv\deps.ok" >nul 2>&1
if errorlevel 1 (
  echo [setup] Install dependensi...
  ".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt
  if errorlevel 1 (
    echo Gagal install dependensi.
    pause
    exit /b 1
  )
  copy /y requirements.txt ".venv\deps.ok" >nul
)

rem Use the base pythonw.exe: the venv's pythonw redirector can start console python.exe
rem (a terminal window pops up). PadLink.pyw adds .venv\Lib\site-packages itself.
set "PYW=.venv\Scripts\pythonw.exe"
for /f "tokens=1,* delims== " %%a in ('findstr /b /c:"home" ".venv\pyvenv.cfg"') do (
  if exist "%%b\pythonw.exe" set "PYW=%%b\pythonw.exe"
)
start "" "%PYW%" PadLink.pyw %*
