#!/bin/bash
# 24 Dec: ONE queue for everything that goes into Unreal after the surfaces (chain21): vehicles, animals, dressed houses, street life, new poses, walking people. Waits as long as chain21 needs. args: <log of chain21> <log>
cd "$(dirname "$0")"; L="$2"; rm -f "$L"
until grep -q ALLDONE "$1" 2>/dev/null; do sleep 3; done
r(){ echo "== $* $(date +%H:%M:%S)" >> "$L"; python mrun.py "$@" 2>&1 | cut -c1-1500 >> "$L"; }
N=""; for f in ../../../SourceFiles/Mangalore/glb/v2_*.glb; do b=$(basename "$f" .glb); [ "../../../Content/Mangalore/Meshes/Cars2/SM_V2_${b#v2_}.uasset" -nt "$f" ] || N="$N $b"; done
r u2_import.py 1500 anylevel $N folder=Cars2 df=0 coll=none cards=0
r u106_fleet_setup.py 600 anylevel
r u108_dress_mats.py 100 anylevel
r u2_import.py 600 anylevel dress folder=Dress df=0 coll=none cards=0
echo IMPORTED >> "$L"
r u0_level.py 300 anylevel
r u10_instances.py 1500 Vehicles Animals
r u10_instances.py 1500 Houses
r u10_instances.py 1800 Dress
r u10_instances.py 900 Details Shore StreetLife
echo QUEUEDONE >> "$L"
