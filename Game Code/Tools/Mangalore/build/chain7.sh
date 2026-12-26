#!/bin/bash
# final checks in the editor: every road of the city, then the home level: lamps with shadows, both lifts, doors. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 1500); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-1700; }
{ for i in $(seq 1 60); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 1; done
timeout 300 bash mstart.sh | tail -1; r u35_sweep.py 500; echo CHAIN7A
cat > /tmp/home.py <<'Q'
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/NorthernSky/Maps/NorthernSky')
Q
timeout 120 bash mquit.sh | tail -1; for i in $(seq 1 40); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 1; done
timeout 200 bash mstart.sh nolevel | tail -1; python mrun.py /tmp/home.py 120 anylevel; r u61_lamp_shadows.py 120 anylevel; echo CHAIN7B
r ../../Build/93_ue_lift_test.py 200 anylevel; r ../../Build/93b_ue_club_lift_test.py 200 anylevel; echo CHAIN7DONE; } > "$1" 2>&1
