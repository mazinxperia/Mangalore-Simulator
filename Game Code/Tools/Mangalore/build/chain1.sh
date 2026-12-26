#!/bin/bash
# one big loading round for the "realism 720" work, args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 900 python mrun.py "$@" 2>&1 | tail -c 700); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-900; }
{ r u43_build_person.py 390 name=Man q=HIGH anylevel; r u46_export_man.py 90 name=Man anylevel; echo MANDONE
r u2_import.py 200 stations2 folder=Stations2 df=1 anylevel
timeout 400 bash mrestart.sh; r u1_ground.py 200; echo GROUNDDONE
r u3_tiles.py 200 folder=Stations label=MG_Plat pre=SM_Station_Platform_ df=1; r u3_tiles.py 200 folder=Stations label=MG_RailBr pre=SM_Rail_Bridge_ df=1; r u3_tiles.py 200 folder=Stations2 label=MG_Stat2 df=1
for g in Stations Rails Piers Poles Gates Extras Vehicles Litter Details YardTrees Trees Houses Green; do r u10_instances.py 400 $g; done; r u42_home_objects.py 200; echo PLACEDONE; } > "$1" 2>&1
