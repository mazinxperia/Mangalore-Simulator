#!/bin/bash
# 24 Dec: people (new stances, umbrellas, real walks), the man's own walk, moods and menus. Waits for chain24 (QUEUEDONE). args: <log of chain24> <log>
cd "$(dirname "$0")"; L="$2"; rm -f "$L"; until grep -q QUEUEDONE "$1" 2>/dev/null; do sleep 3; done
r(){ echo "== $* $(date +%H:%M:%S)" >> "$L"; python mrun.py "$@" 2>&1 | cut -c1-1500 >> "$L"; }
r u2_import.py 600 people2_P1 people2_P2 people2_P3 people2_P4 people2_P5 people2_P6 people2_P7 people2_P8 folder=People df=0 coll=none anylevel
r u74_people_no_lumen.py 300 anylevel meshes
r u0_level.py 300 anylevel
r u10_instances.py 900 People PeopleDry PeopleRain StreetLife
r u74_people_no_lumen.py 300 level
r u107_people_walk.py 600 clips
r u100_moods.py 250
echo PEOPLEDONE >> "$L"
