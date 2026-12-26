#!/bin/bash
# all ground road strips again (earth banks instead of black steps) and into Unreal in small groups, Unreal fresh in between (memory). args: <pylib> <log>
cd "$(dirname "$0")"; P="$1"; L="$2"; : > "$L"
run(){ python a4_road_mesh.py "$P" layer=ground "$@" 2>&1 | grep "row \|rror\|ALLDONE" | cut -c1-160 >> "$L"; }
run 0 4 8 12 19 23 & run 1 5 9 16 20 24 & run 2 6 10 17 21 25 & run 3 7 11 18 22 & wait; echo "ROADS BUILT $(date +%H:%M:%S)" >> "$L"
for k in "00 01 02" "03 04 05" "06 07 08" "09 10 11 12" "16 17 18" "19 20 21" "22 23 24 25"; do
  echo "u2_import.py 900 $(for q in $k; do echo -n "roads_$q "; done)folder=Roads fall=0.3 df=0 fulluv=1 anylevel" > /tmp/c27.txt; echo STOP >> /tmp/c27.txt; bash chain26.sh /tmp/c27.txt /tmp/c27.log; tail -n 2 /tmp/c27.log | cut -c1-170 >> "$L"; bash mquit.sh | tail -1 >> "$L"; echo "GROUP $k $(date +%H:%M:%S)" >> "$L"
done
echo "CHAIN27 DONE $(date +%H:%M:%S)" >> "$L"
