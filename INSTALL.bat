@echo off
chcp 65001 >nul
title Hula Drone - Auto Installer & Downloader
color 0A

echo =====================================================
echo    Hula Drone Python Environment - Auto Installer
echo =====================================================
echo.

:: ── 1. Check & Download Python 3.12 Installer ──────────────────────────────
echo [1/6] Checking for Python 3.12 installer...
if not exist "python-3.12.0-amd64.exe" (
    echo        Python 3.12 installer not found. Downloading automatically...
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe' -OutFile 'python-3.12.0-amd64.exe'"
    if exist "python-3.12.0-amd64.exe" (
        echo        Download complete!
    ) else (
        echo        [ERROR] Failed to download Python installer automatically.
        echo                Please put 'python-3.12.0-amd64.exe' in this folder manually.
        pause
        exit /b 1
    )
) else (
    echo        Found existing Python 3.12 installer.
)

echo        Installing Python 3.12...
start /wait python-3.12.0-amd64.exe InstallAllUsers=0 PrependPath=1 Include_test=0 /quiet
echo.

:: ── 2. Check py 3.12 accessibility ─────────────────────────────────────────
echo [2/6] Verifying Python 3.12 availability...
py -3.12 --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo  [ERROR] Python 3.12 not found via 'py -3.12'.
    echo          Please check your installation.
    pause
    exit /b 1
)
echo        OK.
echo.

:: ── 3. Create venv ─────────────────────────────────────────────────────────
echo [3/6] Creating virtual environment (.venv)...
if exist ".venv" (
    echo        .venv already exists, skipping creation.
) else (
    py -3.12 -m venv .venv
    echo        .venv created.
)
echo.

:: ── 4. Upgrade pip inside venv ─────────────────────────────────────────────
echo [4/6] Upgrading pip inside venv...
.venv\Scripts\python.exe -m pip install --upgrade pip --quiet
echo        pip upgraded.
echo.

:: ── 5. Install required libraries ──────────────────────────────────────────
echo [5/6] Installing required libraries...
echo        This may take a few minutes...
echo.

.venv\Scripts\python.exe -m pip install --only-binary=:all: ^
    numpy==2.4.3 ^
    psutil==7.2.2 ^
    lxml==6.0.2 ^
    fastcrc==0.3.5 ^
    pymavlink==2.4.43 ^
    opencv-python==4.13.0.92 ^
    mediapipe ^
    keyboard ^
    flask

if errorlevel 1 (
    echo.
    echo  [ERROR] Failed to install one or more libraries.
    pause
    exit /b 1
)

:: ── 6. Check & Install pyhula wheel ────────────────────────────────────────
echo.
echo [6/6] Checking pyhula wheel package...
if not exist "pyhula-1.1.8-cp312-cp312-win_amd64.whl" (
    echo.
    echo  [WARNING] 'pyhula-1.1.8-cp312-cp312-win_amd64.whl' not found.
    echo            If you have a direct download link, you can paste it here,
    echo            or place the .whl file in this folder manually.
    echo.
    set /p "WHL_URL=Enter direct URL for pyhula .whl (or press Enter to skip/fail): "
    if not "%WHL_URL%"=="" (
        echo        Downloading pyhula wheel...
        powershell -Command "Invoke-WebRequest -Uri '%WHL_URL%' -OutFile 'pyhula-1.1.8-cp312-cp312-win_amd64.whl'"
    )
)

if exist "pyhula-1.1.8-cp312-cp312-win_amd64.whl" (
    echo        Installing pyhula from local wheel...
    .venv\Scripts\python.exe -m pip install --no-deps pyhula-1.1.8-cp312-cp312-win_amd64.whl
    if errorlevel 1 (
        echo  [ERROR] pyhula wheel installation failed.
        pause
        exit /b 1
    )
) else (
    echo  [ERROR] pyhula wheel file is missing. Cannot proceed.
    pause
    exit /b 1
)

:: ── Verify pyhula ───────────────────────────────────────────────────────────
echo.
echo =====================================================
echo  Verifying pyhula installation...
echo =====================================================
.venv\Scripts\python.exe -c "import pyhula; print('  ติดตั้งสำเร็จ! pyhula is ready.')"

if errorlevel 1 (
    echo  [ERROR] pyhula import failed. Something went wrong.
    pause
    exit /b 1
)

echo.
echo =====================================================
echo  Setup complete! All libraries installed.
echo  To activate the environment later, run:
echo      .venv\Scripts\activate
echo =====================================================
echo.
pause