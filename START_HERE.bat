@echo off
REM ============================================================
REM  want_to_cry Photo Recovery - Easy Launcher
REM  Double-click this file to start.
REM ============================================================
title want_to_cry Photo Recovery

echo.
echo  ============================================================
echo   want_to_cry PHOTO RECOVERY
echo  ============================================================
echo.

REM --- Check Python is installed ---
python --version >nul 2>&1
if errorlevel 1 (
    echo  Python is not installed or not on PATH.
    echo.
    echo  Please install Python 3 from https://www.python.org/downloads/
    echo  IMPORTANT: tick "Add Python to PATH" during installation.
    echo.
    pause
    exit /b
)

REM --- Check/install Pillow ---
python -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo  Installing the image library ^(Pillow^)...
    python -m pip install pillow --quiet
)

:menu
echo.
echo  What would you like to do?
echo.
echo    1. Identify cameras  (find out which camera donors you need)
echo    2. Recover photos    (donor-free landing method - try this first)
echo    3. Recover photos    (with donors - for harder files)
echo    4. Recover VIDEOS    (Pixel/phone .mp4 with index at the end)
echo    5. Make donor library (from your own clean photos, privacy-safe)
echo    6. Check recovered photos (find any grey/blank ones)
echo    7. Help / read the guide
echo    8. Exit
echo.
set /p choice="  Enter a number (1-8): "

if "%choice%"=="1" goto identify
if "%choice%"=="2" goto landing
if "%choice%"=="3" goto graft
if "%choice%"=="4" goto videos
if "%choice%"=="5" goto makedonors
if "%choice%"=="6" goto validate
if "%choice%"=="7" goto help
if "%choice%"=="8" exit /b
goto menu

:identify
echo.
set /p enc="  Folder with your .want_to_cry files: "
python tools\identify_camera.py "%enc%"
pause
goto menu

:landing
echo.
set /p enc="  Folder with your .want_to_cry files: "
set /p out="  Folder to save recovered photos: "
python tools\recover.py "%enc%" "%out%" --landing-only
pause
goto menu

:graft
echo.
set /p enc="  Folder with your .want_to_cry files: "
set /p out="  Folder to save recovered photos: "
set /p don="  Folder with donor photos/headers: "
python tools\recover.py "%enc%" "%out%" --donors "%don%"
pause
goto menu

:videos
echo.
echo  Video recovery works for phone videos (e.g. Pixel) whose index
echo  survived at the end of the file. You need one clean .mp4 donor
echo  from the same camera.
echo.
set /p enc="  Folder with your .want_to_cry video files: "
set /p out="  Folder to save recovered videos: "
set /p don="  Folder with a clean .mp4 donor (same camera): "
python tools\recover_videos.py "%enc%" "%don%" "%out%"
pause
goto menu

:makedonors
echo.
set /p src="  Folder with your CLEAN (unencrypted) photos: "
set /p out="  Folder to save the donor library: "
python tools\make_donors.py "%src%" "%out%"
pause
goto menu

:validate
echo.
set /p out="  Folder of recovered photos to check: "
python tools\validate.py "%out%"
pause
goto menu

:help
echo.
echo  Opening the guide...
start "" "docs\GUIDE.md"
goto menu
