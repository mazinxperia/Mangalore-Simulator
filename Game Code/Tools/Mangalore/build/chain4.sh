#!/bin/bash
# new recorded poses into the man and the town people, then the lamp rule in the level. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 700); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-800; }
{ ( "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P a56_pose_people.py -- x $(python -c "import json;print(' '.join(q['file'][3:] for q in json.load(open('../../../SourceFiles/Mangalore/inst/index.json'))['People']))") 2>&1 | grep "POSE\|ALL\|Error" | tail -3 ) &
timeout 200 bash mstart.sh nolevel | tail -1; cat > /tmp/empty.py <<'Q'
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mangalore/Maps/Empty')
Q
python mrun.py /tmp/empty.py 60 anylevel; r u50_man_anims.py 300 import anylevel; wait
r u2_import.py 400 people_P1 people_P2 people_P3 people_P4 people_P5 people_P6 people_P7 people_P8 folder=People df=0 coll=none anylevel; echo CHAIN4A
timeout 300 bash mrestart.sh | tail -1; r u45_night_lamps.py 200; timeout 120 bash mquit.sh; echo CHAIN4DONE; } > "$1" 2>&1
