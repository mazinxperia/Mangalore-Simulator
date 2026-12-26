#!/bin/bash
# surfaces with calmer night walls, then the town people, then the level. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 800); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-900; }
{ timeout 200 bash mstart.sh nolevel | tail -1; cat > /tmp/empty.py <<'Q'
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mangalore/Maps/Empty')
Q
python mrun.py /tmp/empty.py 60 anylevel
r u4_textures.py 100 Night Map new anylevel; r u48_man_clothes.py 200 mats anylevel; r u69_auto_glass.py 100 anylevel; r u7_mat_houses.py 400 anylevel; r u11_mat_props.py 400 anylevel; r u14_mat_trees.py 300 anylevel; r u13_mat_far.py 200 anylevel; echo MATSDONE
r u65_grey_hair.py 100 P1=.15 P2=0 P3=.92 P4=0 P5=0 P6=0 P7=.75 P8=0 anylevel; r u58_people.py 300 mats P1 P2 P3 P4 P5 P6 P7 P8 anylevel; r u67_people_parts.py 300 P1 P2 P3 P4 P5 P6 P7 P8 anylevel; r u50_man_anims.py 200 import anylevel; r u56_walk_blend.py 100 anylevel
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P a56_pose_people.py -- x $(python -c "import json;print(' '.join(q['file'][3:] for q in json.load(open('../../../SourceFiles/Mangalore/inst/index.json'))['People']))") 2>&1 | grep "POSE\|ALL\|Error" | tail -22
r u2_import.py 400 people_P1 people_P2 people_P3 people_P4 people_P5 people_P6 people_P7 people_P8 folder=People df=0 coll=none anylevel; echo STATICDONE
timeout 300 bash mrestart.sh | tail -1; r u10_instances.py 300 Poles; r u62_people_place.py 300; r u64_walkers.py 200; r u44_daytime.py 100; r u45_night_lamps.py 100; r u18_map_hud.py 60; timeout 120 bash mquit.sh; echo CHAIN3DONE; } > "$1" 2>&1
