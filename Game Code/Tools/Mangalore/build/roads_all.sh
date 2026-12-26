#!/bin/bash
# all road strips of the map again, four at a time. args: <pylib> <log>
cd "$(dirname "$0")"; P="$1"; L="$2"; : > "$L"
run(){ python a4_road_mesh.py "$P" layer=ground "$@" 2>&1 | grep "row \|rror\|ALLDONE" | cut -c1-160 >> "$L"; }
run 0 4 8 12 16 20 24 & run 1 5 9 13 17 21 25 & run 2 6 10 18 22 & run 3 7 11 15 19 23 & wait
python a4_road_mesh.py "$P" layer=fly 0 18 22 23 25 2>&1 | grep "row \|rror\|ALLDONE" | cut -c1-160 >> "$L"; echo "ROADS BUILT $(date +%H:%M:%S)" >> "$L"
