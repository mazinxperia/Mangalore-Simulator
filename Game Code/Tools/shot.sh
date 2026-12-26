#!/bin/bash
# shot.sh cols name|eye|target|fov ... : small contact sheet of the open level -> Saved/Shots/sheet.jpg
cd "$(dirname "$0")"; powershell.exe -NoProfile -ExecutionPolicy Bypass -File window.ps1; c=$1; shift; mapfile -t A < <(python cam2arg.py "$@"); set -- "${A[@]}"; python uerun.py Build/shot_ue.py 100 "$@"; N=(); for a in "$@"; do N+=("${a%%|*}"); done
python - "$PYL" "$c" "${N[@]}" <<'P'
import sys; sys.path.insert(0,sys.argv[1]); from PIL import Image
c=int(sys.argv[2]); I=[Image.open(f'../Saved/Shots/{n}.png').convert('RGB') for n in sys.argv[3:]]; w=1500//c; h=round(w*I[0].height/I[0].width); r=-(-len(I)//c); o=Image.new('RGB',(w*c,h*r))
for i,m in enumerate(I): o.paste(m.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
o.save('../Saved/Shots/sheet.jpg',quality=88); print(o.size)
P
