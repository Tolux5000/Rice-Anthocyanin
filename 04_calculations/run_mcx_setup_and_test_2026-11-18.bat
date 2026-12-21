@echo off
rem Sets up Python + pmcx and runs the first MCX test. Written by Claude, 2026-11-18.
rem Everything is logged to mcx_run_log_2026-11-18.txt in this folder.
setlocal EnableDelayedExpansion
cd /d "%~dp0"
set LOG=%~dp0mcx_run_log_2026-11-18.txt
echo ==== MCX setup and test, %DATE% %TIME% ==== > "%LOG%"

rem ---- 1. find Python (py launcher, python on PATH, or a user install) ----
set PY=
where py >nul 2>&1 && (py -3 --version >nul 2>&1 && set PY=py -3)
if not defined PY (python --version >nul 2>&1 && set PY=python)
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY (
  echo [setup] Python not found, installing Python 3.12 with winget... >> "%LOG%"
  echo Installing Python 3.12 - accept any prompts that appear...
  winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements >> "%LOG%" 2>&1
  if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)
if not defined PY (
  echo [setup] FAILED: Python could not be found or installed. >> "%LOG%"
  echo Python install failed. See the log.
  pause & exit /b 1
)
echo [setup] Python command: !PY! >> "%LOG%"
!PY! --version >> "%LOG%" 2>&1

rem ---- 2. packages ----
echo Installing pmcx, numpy, matplotlib...
echo. >> "%LOG%" & echo ==== pip install ==== >> "%LOG%"
!PY! -m pip install --upgrade pip >> "%LOG%" 2>&1
!PY! -m pip install pmcx numpy matplotlib >> "%LOG%" 2>&1
!PY! -m pip show pmcx numpy matplotlib >> "%LOG%" 2>&1

rem ---- 3. GPU ----
echo. >> "%LOG%" & echo ==== GPU (nvidia-smi) ==== >> "%LOG%"
nvidia-smi >> "%LOG%" 2>&1
echo. >> "%LOG%" & echo ==== video controllers ==== >> "%LOG%"
powershell -NoProfile -Command "Get-CimInstance Win32_VideoController | Format-Table Name,DriverVersion,AdapterRAM -AutoSize" >> "%LOG%" 2>&1

rem ---- 4. runs ----
echo Running the dry run, device list and 1e6-photon test (may take a few minutes)...
echo. >> "%LOG%" & echo ==== dry run ==== >> "%LOG%"
!PY! kernel_mcx_first_run_2026-11-18_rev1.py --dry >> "%LOG%" 2>&1
echo. >> "%LOG%" & echo ==== list GPUs ==== >> "%LOG%"
!PY! kernel_mcx_first_run_2026-11-18_rev1.py --list-gpus >> "%LOG%" 2>&1
echo. >> "%LOG%" & echo ==== real run, nphoton 1e6 ==== >> "%LOG%"
!PY! kernel_mcx_first_run_2026-11-18_rev1.py --nphoton 1e6 >> "%LOG%" 2>&1
echo exit code !ERRORLEVEL! >> "%LOG%"
echo. >> "%LOG%" & echo ==== done %DATE% %TIME% ==== >> "%LOG%"
echo Done. Log: %LOG%
pause
