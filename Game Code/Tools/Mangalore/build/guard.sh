#!/bin/bash
# runs one Unreal script, but stops waiting as soon as the graphics card crashed. args: seconds script args...
cd "$(dirname "$0")"; L=../../../Saved/Logs/NorthernSkyCity.log; T=$1; shift; O=$(mktemp); (python mrun.py "$1" "$T" "${@:2}" > "$O" 2>&1; echo RUNDONE >> "$O") & 
for i in $(seq 1 "$T"); do grep -q RUNDONE "$O" && break; if grep -q "GPU crash detected\|Out of video memory\|Fatal error" "$L"; then echo "CRASH at $(date +%H:%M:%S)"; grep -n "GPU crash detected\|Out of video\|Fatal error" "$L" | head -3 | cut -c1-200; exit 1; fi; sleep 1; done; grep -v RUNDONE "$O"; rm -f "$O"
