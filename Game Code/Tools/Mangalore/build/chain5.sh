#!/bin/bash
# real shelves into the shops, then a look for things that disturb the shadows. args: <log>
cd "$(dirname "$0")"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 600); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-700; }
{ for i in $(seq 1 60); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 1; done; timeout 200 bash mstart.sh nolevel | tail -1; python mrun.py /tmp/empty.py 60 anylevel; r u4_textures.py 200 Goods2 new anylevel; r u7_mat_houses.py 200 H_Goods anylevel; echo CHAIN5A
timeout 300 bash mrestart.sh | tail -1; r q_shadow.py 120; echo CHAIN5DONE; } > "$1" 2>&1
