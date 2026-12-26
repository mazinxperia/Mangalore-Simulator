#!/bin/bash
# last things: solid walls, posters, creepers, speed breakers, people, map screen, tests. log: $1
cd "$(dirname "$0")"; G=../../../SourceFiles/Mangalore/glb; r(){ echo "== $(date +%H:%M:%S) $*" | cut -c1-120; timeout 1500 python mrun.py "$@" 2>&1 | tail -c 700; echo; }
mem(){ powershell.exe -NoProfile -Command "\$p=Get-Process UnrealEditor; \$o=Get-CimInstance Win32_OperatingSystem; '   Unreal {0:N1} GB, free {1:N1} GB' -f (\$p.PrivateMemorySize64/1GB),(\$o.FreePhysicalMemory/1MB)"; }
{ for i in $(seq 1 600); do grep -q ALLDONE "$2" && break; sleep 5; done
r u4_textures.py 300 Poster Map Arrow new; r u11_mat_props.py 300 Poster; r u2_import.py 300 extras folder=Life df=0 stay=1; r u2_import.py 300 posters folder=Posters df=0 coll=none stay=1; r u2_import.py 900 $(ls $G | grep '^wallcol_' | sed 's/.glb//') folder=WallCol df=0 nanite=0 stay=1
r u3_tiles.py 300 folder=WallCol label=MG_Solid shadow=0 hide=1; r u3_tiles.py 300 folder=Walls label=MG_Wall pre=SM_Wall shadow=1 coll=0; r u3_tiles.py 100 folder=Posters label=MG_Poster shadow=0 coll=0 far=220; r u10_instances.py 300 Extras; r u17_start.py 100; r u16_people.py 300; r u18_map_hud.py 200; mem; r u21_roadcheck.py 580; r u23_solid.py 200; echo ALLDONE; } > "$1" 2>&1
