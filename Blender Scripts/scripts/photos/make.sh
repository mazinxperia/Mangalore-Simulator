#!/bin/bash
# makes one finished set: 4K photo + grey 1080p, both as JPG. args: <name> <python line with look and camera> [samples] [noise]
cd "$(dirname "$0")/../.."; S="/c/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/scripts/photos/work"; q="$S/q"; mkdir -p "$q"; n="$1"; t0=$(date +%s); rm -f "$q/f.png" "$q/g.png"
L="exec(compile(open(ROOT+'/scripts/photos/looks.py',encoding='utf-8').read(),'looks','exec'),globals())"; Q="$(cygpath -m "$q")"
printf '%s\n%s\n%s\n' "$L" "$2" "tell('4K picture: $n'); shot('$Q/f.png',3840,2160,${3:-170},${4:-.028},True)" > "$q/a.py"; bash scripts/photos/do.sh "$q/a.py" 120 | grep -i fail -A8; bash scripts/photos/wait.sh "$q/f.png" 1500
printf '%s\n%s\n%s\n' "$L" "$2" "import shutil; grey('$n - grey'); " | sed "s#grey('#OUTP='$Q/'; grey('#" > "$q/b.py"; mkdir -p "$q/Grey models"; rm -f "$q/Grey models/"*; bash scripts/photos/do.sh "$q/b.py" 120 | grep -i fail -A8; bash scripts/photos/wait.sh "$q/Grey models/$n - grey.png" 300
"/d/AI Models/programs/py/Scripts/python" - "$Q" "$n" <<'P'
import sys; sys.path[:0]=["D:/AI Models/programs/py/Lib/site-packages"]; from PIL import Image
q,n=sys.argv[1:]; Image.open(q+'/f.png').convert('RGB').save(f'../Pictures/Photos 4K/{n}.jpg',quality=96,subsampling=0); Image.open(f'{q}/Grey models/{n} - grey.png').convert('RGB').save(f'../Pictures/Photos 4K/{n} - grey.jpg',quality=94); print('FINISHED',n)
P
echo "$n: $(( $(date +%s) - t0 )) s"
