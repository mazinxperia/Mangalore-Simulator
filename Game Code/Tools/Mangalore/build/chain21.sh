#!/bin/bash
# starts Unreal, makes all surfaces, lamps and moods, stays open. args: <log>
cd "$(dirname "$0")"; L="$1"; rm -f "$L"; for i in $(seq 1 20); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 2; done
bash mstart.sh nolevel >> "$L" 2>&1; bash chain20.sh "$L"; python mrun.py u0_level.py 300 anylevel >> "$L"; python mrun.py u105_shadows.py 200 >> "$L"; python mrun.py u102_lamp_groups.py 250 >> "$L"; python mrun.py u100_moods.py 250 >> "$L"; echo ALLDONE >> "$L"
