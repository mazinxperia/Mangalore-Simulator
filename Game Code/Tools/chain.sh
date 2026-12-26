#!/bin/bash
# chain.sh groups : export from Blender -> import -> place -> edges -> walk map -> tour plan (everything after a change of shapes)
cd "$(dirname "$0")"; P="$(cygpath -m "$(cd .. && pwd)")"; g=$1
(cd "/c/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models"; bash /tmp/bl.sh 100 /tmp/op.log NorthernSky_City_Real_2.blend -P "$P/Tools/Build/01_export_shapes.py" -- "$P" "$g"; grep "^GROUP\|rror\|line " /tmp/op.log | cut -c1-200)
grep -q "^GROUP" /tmp/op.log && ! grep -q "^Traceback\|Error:" /tmp/op.log || { echo "EXPORT FAILED, chain stopped"; exit 1; }
python uerun.py Build/20_ue_import.py 170 ${g//,/ }; python uerun.py Build/21_ue_place.py 60 ${g//,/ }
python uerun.py Build/94_ue_walk_map.py 100 85; python walk_rooms.py; python uerun.py Build/31_ue_edges.py 40; python uerun.py Build/94_ue_walk_map.py 100 85 walls; python plan_tour.py; echo CHAIN DONE
