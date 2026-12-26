#!/bin/bash
# runs a python script inside Unreal without any window or drawing (little memory). args: <script> <log>
cd "$(dirname "$0")"; P="$(cygpath -w "$(cd ../../.. && pwd)")"; S="$(cygpath -m "$(pwd)/$1")"
"/c/Users/YOUR-NAME/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$P\\NorthernSkyCity.uproject" -run=pythonscript -script="$S" ${MG_DRAW:--nullrhi} -unattended -nosplash -nopause -stdout -FullStdOutLogOutput -NoLogTimes > "$2" 2>&1; echo "exit $?" >> "$2"
