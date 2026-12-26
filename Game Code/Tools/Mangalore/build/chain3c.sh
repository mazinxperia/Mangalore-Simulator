#!/bin/bash
# last round for the people: meshes, then the level with walkers. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 700); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-800; }
{ r u48_man_clothes.py 200 mats anylevel; bash chain3b.sh "$1.b"; tail -2 "$1.b"; timeout 300 bash mrestart.sh | tail -1; r u64_walkers.py 200; timeout 120 bash mquit.sh; echo CHAIN3CDONE; } > "$1" 2>&1
