#!/bin/bash
# waits for load_all.sh, then the small last things. args: <load log> <own log>
cd "$(dirname "$0")"; for i in $(seq 1 900); do grep -q "^ALLDONE" "$1" && break; sleep 3; done
r(){ echo "== $(date +%H:%M:%S) $*" | cut -c1-120; timeout 900 python mrun.py "$@" 2>&1 | tail -c 420; echo; }
{ r u25_edges.py 200; r u10_instances.py 600 Median; r u6_mat_ground.py 600; r u8_sky.py 300; echo AFTERDONE; } > "$2" 2>&1
