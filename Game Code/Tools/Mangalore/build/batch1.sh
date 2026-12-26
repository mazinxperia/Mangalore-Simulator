#!/bin/bash
cd "$(dirname "$0")"; L="$1"; r(){ echo "== $*"; python mrun.py "$@" 2>&1 | tail -c 400; echo; }
{ for i in $(seq 1 120); do [ $(grep -c secs "$2") -ge 3 ] && break; grep -q "NO CONN" "$2" && break; sleep 3; done; tail -c 160 "$2"
r u4_textures.py 300 Goods; r u7_mat_houses.py 500 H_Goods H_Lamp H_Glass H_BlueGlass; r u5_mat_roads.py 500 Road_Tar Road_Concrete Road_Pavers
r u3_tiles.py 200 folder=Signs label=MG_Sign shadow=1 coll=0; r u3_tiles.py 300 folder=Wires label=MG_Wire shadow=1 coll=0 far=450; r u10_instances.py 900 Poles; r u10_instances.py 900 Trees; r u10_instances.py 1500 Green; echo ALLDONE; } > "$L" 2>&1
