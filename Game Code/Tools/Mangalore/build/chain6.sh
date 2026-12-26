#!/bin/bash
# brown eyes, then the level: new vehicles with colours, still shadows, lamps. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 900 python mrun.py "$@" 2>&1 | tail -c 600); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-700; }
{ MSYS_NO_PATHCONV=1 r u73_brown_eyes.py 100 in P1 P2 P3 P4 P5 P6 P7 P8 anylevel; r q_hair.py 30 off anylevel
timeout 300 bash mrestart.sh | tail -1; r u10_instances.py 700 Vehicles; r u71_still_shadows.py 120; r u45_night_lamps.py 200; timeout 120 bash mquit.sh; echo CHAIN6DONE; } > "$1" 2>&1
