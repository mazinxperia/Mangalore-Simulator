#!/bin/bash
# second loading round of the "realism 720" work: people, steam, rails, home lamp shadows, skies. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 900); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-1000; }
{ r u65_grey_hair.py 100 P1=.15 P2=0 P3=.92 P4=0 P5=0 P6=0 P7=.75 P8=0 anylevel; r u58_people.py 300 mats P1 P2 P3 P4 P5 P6 P7 P8 anylevel
r u67_people_parts.py 300 P1 P2 P3 P4 P5 P6 P7 P8 anylevel; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P a56_pose_people.py -- x $(python -c "import json;print(' '.join(q['file'][3:] for q in json.load(open('../../../SourceFiles/Mangalore/inst/index.json'))['People']))") 2>&1 | grep "POSE\|ALL\|Error" | tail -22
r u2_import.py 400 people_P1 people_P2 people_P3 people_P4 people_P5 people_P6 people_P7 people_P8 folder=People df=0 coll=none anylevel; echo STATICDONE
timeout 300 bash mrestart.sh | tail -1; for g in Rails Piers Smoke Details; do r u10_instances.py 300 $g; done
r u62_people_place.py 300; r u64_walkers.py 200; r u61_lamp_shadows.py 100; r u37_dusty.py 280; r u8_sky.py 200 sky; r u55_sounds.py 200; r u44_daytime.py 100; r u45_night_lamps.py 100; r u57_ground_tags.py 60; r u68_small_fixes.py 60; r u18_map_hud.py 60; echo CHAIN2DONE; } > "$1" 2>&1
