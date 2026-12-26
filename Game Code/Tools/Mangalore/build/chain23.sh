#!/bin/bash
# 24 Dec: the dressed houses and the walking people into the game. Waits for chain22 (FLEETDONE). args: <log of chain22> <log>
cd "$(dirname "$0")"; L="$2"
for i in $(seq 1 400); do grep -q FLEETDONE "$1" 2>/dev/null && break; sleep 4; done
r(){ echo "== $*" >> "$L"; python mrun.py "$@" 2>&1 | cut -c1-1500 >> "$L"; }
r u108_dress_mats.py 100 anylevel
r u2_import.py 400 anylevel dress folder=Dress df=0 coll=none cards=0
r u0_level.py 300 anylevel
r u107_people_walk.py 500 clips
r u10_instances.py 900 Houses
r u10_instances.py 1500 Dress
echo DRESSDONE >> "$L"
