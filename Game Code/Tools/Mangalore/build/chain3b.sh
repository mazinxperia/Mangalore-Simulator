#!/bin/bash
# town people again with skins and hair (the level keeps its copies, only the meshes change). args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 1200); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-1300; }
{ cat > /tmp/empty.py <<'Q'
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mangalore/Maps/Empty')
Q
python mrun.py /tmp/empty.py 60 anylevel; r u58_people.py 200 mats anylevel; r u67_people_parts.py 300 P1 P2 P3 P4 P5 P6 P7 P8 anylevel
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P a56_pose_people.py -- x $(python -c "import json;print(' '.join(q['file'][3:] for q in json.load(open('../../../SourceFiles/Mangalore/inst/index.json'))['People']))") 2>&1 | grep "POSE\|ALL\|Error" | tail -22
r u2_import.py 400 people_P1 people_P2 people_P3 people_P4 people_P5 people_P6 people_P7 people_P8 folder=People df=0 coll=none anylevel; echo CHAIN3BDONE; } > "$1" 2>&1
