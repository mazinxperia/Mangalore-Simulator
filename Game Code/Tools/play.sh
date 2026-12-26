#!/bin/bash
# play.sh cols name|x,y,z|dir|walk|secs ... : pictures from inside the game -> Saved/Shots/sheet.jpg
cd "$(dirname "$0")"; powershell.exe -NoProfile -ExecutionPolicy Bypass -File window.ps1; c=$1; shift; python uerun.py Build/91_ue_play_pictures.py 110 "$@"; N=(); for a in "$@"; do N+=("${a%%|*}"); done
python - "$PYL" "$c" "${N[@]}" <<'P'
import sys,os; sys.path.insert(0,sys.argv[1]); from PIL import Image
c=int(sys.argv[2]); I=[Image.open(f'../Saved/Shots/{n}.png').convert('RGB') for n in sys.argv[3:] if os.path.exists(f'../Saved/Shots/{n}.png')]; w=1500//c; h=round(w*I[0].height/I[0].width); r=-(-len(I)//c); o=Image.new('RGB',(w*c,h*r))
for i,m in enumerate(I): o.paste(m.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
o.save('../Saved/Shots/sheet.jpg',quality=88); print(o.size)
P
