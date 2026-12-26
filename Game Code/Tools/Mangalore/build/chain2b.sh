#!/bin/bash
# level part without the town people: rails, steam, details, lamp shadows, clean cars, skies, sounds, key T, lamps, screen. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 700); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-800; }
{ timeout 300 bash mrestart.sh | tail -1; for g in Rails Piers Smoke Details; do r u10_instances.py 300 $g; done
r u61_lamp_shadows.py 100; r u37_dusty.py 280; r u8_sky.py 200 sky; r u55_sounds.py 200; r u44_daytime.py 100; r u45_night_lamps.py 100; r u57_ground_tags.py 60; r u68_small_fixes.py 60; r u18_map_hud.py 60; timeout 120 bash mquit.sh; echo CHAIN2BDONE; } > "$1" 2>&1
