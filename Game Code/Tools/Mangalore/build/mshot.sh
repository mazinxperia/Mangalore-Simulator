#!/bin/bash
# mshot.sh cols name|x,y,z|tx,ty,tz|fov ... : pictures of the open Mangalore level -> $OUTJ (default Saved/Shots/msheet.jpg). z may be g+2 = two metres over the new ground
cd "$(dirname "$0")"; powershell.exe -NoProfile -ExecutionPolicy Bypass -File ../../window.ps1 >/dev/null; c=$1; shift; mapfile -t A < <(python mcam.py "$PYL" "$@"); python mrun.py ../../Build/shot_ue.py 140 "${A[@]}" >/dev/null; N=(); for a in "${A[@]}"; do N+=("${a%%|*}"); done
python - "$PYL" "$c" "${N[@]}" <<'P'
import sys,os; sys.path.insert(0,sys.argv[1]); from PIL import Image
c=int(sys.argv[2]); I=[Image.open(f'../../../Saved/Shots/{n}.png').convert('RGB') for n in sys.argv[3:]]; w=int(os.environ.get('WID','1500'))//c; h=round(w*I[0].height/I[0].width); r=-(-len(I)//c); o=Image.new('RGB',(w*c,h*r))
for i,m in enumerate(I): o.paste(m.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
o.save(os.environ.get('OUTJ','../../../Saved/Shots/msheet.jpg'),quality=88); print(o.size)
P
