#!/bin/bash
# 24 Dec: the second fleet and the animals into the game. Waits for chain21 (ALLDONE) and for the Blender jobs. args: <log of chain21> <log>
cd "$(dirname "$0")"; L="$2"; V="$HOME/AppData/Local/Temp/claude/s/553888629185/scratchpad/veh"
for i in $(seq 1 240); do grep -q ALLDONE "$1" && break; sleep 4; done
for i in $(seq 1 200); do [ "$(grep -c WRITTEN "$V/cars_v2.log")" -ge 12 ] && [ "$(grep -c WRITTEN "$V/bikes_v2.log")" -ge 30 ] && break; sleep 4; done
r(){ echo "== $*" >> "$L"; python mrun.py "$@" 2>&1 | cut -c1-1500 >> "$L"; }
r u103_vehicles.py 300 anylevel auto plain parts
N=""; for f in ../../../SourceFiles/Mangalore/v2_*.json; do b=$(basename "$f" .json); N="$N $b"; done
r u2_import.py 900 anylevel v2_auto $N folder=Cars2 df=0 coll=none cards=0
r u106_fleet_setup.py 600 anylevel
r u0_level.py 300 anylevel
r u10_instances.py 600 Vehicles Animals
echo FLEETDONE >> "$L"
