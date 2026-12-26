@echo off
title Mangalore
rem Starts the game without the Unreal editor: it needs much less memory and runs faster. Nothing is built or uploaded.
set "UE=C:\Users\YOUR-NAME\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%UE%" (
  echo Unreal 5.9 was not found here: "%UE%"
  pause
  exit /b
)
tasklist /FI "IMAGENAME eq UnrealEditor.exe" | find /I "UnrealEditor.exe" >nul
if not errorlevel 1 (
  echo Unreal is already open. Please close it first, both together need too much memory.
  pause
  exit /b
)
echo.
echo   Mangalore is starting. The menu comes in about half a minute.
echo.
echo   Everything else is in the game: keys under Controls, light, weather and
echo   picture quality under Settings. Esc opens the menu while you walk.
echo.
start "" "%UE%" "%~dp0NorthernSkyCity.uproject" /Game/Mangalore/Maps/Menu -game -nosplash -windowed -ResX=1280 -ResY=720 -ExecCmds="DisableAllScreenMessages, r.SetRes 1280x720wf"
timeout /t 40 >nul
