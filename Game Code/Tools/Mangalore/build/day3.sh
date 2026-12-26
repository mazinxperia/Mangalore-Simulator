#!/bin/bash
# day3.sh <out folder> "modes" cols "name|x,y,z|tx,ty,tz|fov" ...: the same places in other times of day (editor pictures). For night give at=place in NIGHTAT (Unreal cm of the first camera is taken when empty)
cd "$(dirname "$0")"; o=$1; modes=$2; c=$3; shift 3
for m in $modes; do for a in "$@"; do n=${a%%|*}; p=$(python - "$PYL" "$a" <<'P'
import sys; sys.path[:0]=[sys.argv[1],'.']
import subprocess
r=subprocess.run([sys.executable,'mcam.py',sys.argv[1],sys.argv[2]],capture_output=True,text=True).stdout.strip().split('|')[1].split(','); print(f'{float(r[0])*100:.0f},{-float(r[1])*100:.0f},{float(r[2])*100:.0f}')
P
); python mrun.py u49_look.py 60 mode=$m at=$p | tail -c 200; WID=1280 OUTJ="$o/${m}_$n.jpg" bash mshot.sh 1 "$a" | tail -1; done; done
