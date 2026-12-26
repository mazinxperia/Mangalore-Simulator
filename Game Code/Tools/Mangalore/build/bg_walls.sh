#!/bin/bash
cd "$(dirname "$0")"; for i in $(seq 1 80); do grep -q answer /tmp/ms.log && break; sleep 3; done
python mrun.py u2_import.py 3000 $(ls ../../../SourceFiles/Mangalore/glb | grep '^walls_' | grep -v walls_00 | sed 's/.glb//') gates folder=Walls df=0 anylevel > "$1" 2>&1
