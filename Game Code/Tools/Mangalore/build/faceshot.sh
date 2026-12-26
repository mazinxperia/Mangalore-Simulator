#!/bin/bash
# pictures in the empty level: faceshot.sh out.jpg cols "name|x,y,z|tx,ty,tz|fov" ...
cd "$(dirname "$0")"; o=$1; c=$2; shift 2; powershell.exe -NoProfile -ExecutionPolicy Bypass -File ../../window.ps1 >/dev/null; sed "s/for a in ARGS/for a in [q for q in ARGS if '|' in q]/" ../../Build/shot_ue.py > /tmp/shot_any.py; python mrun.py /tmp/shot_any.py 70 "$@" anylevel >/dev/null; N=(); for a in "$@"; do N+=("${a%%|*}"); done
python - "$PYL" "$o" "$c" "${N[@]}" <<'P'
import sys; sys.path.insert(0,sys.argv[1]); from PIL import Image
c=int(sys.argv[3]); I=[Image.open(f'../../../Saved/Shots/{n}.png').convert('RGB') for n in sys.argv[4:]]; w=1800//c; h=round(w*I[0].height/I[0].width); o=Image.new('RGB',(w*c,h*(-(-len(I)//c)))); [o.paste(m.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h)) for i,m in enumerate(I)]; o.save(sys.argv[2],quality=90)
P
