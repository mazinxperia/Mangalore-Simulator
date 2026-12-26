#!/bin/bash
# all calculations after the ground. args: <pylib>
cd "$(dirname "$0")"; for f in a4_road_mesh a6_masks; do echo "== $f"; python $f.py "$1" 2>&1 | tail -1 | cut -c1-200; done; echo "== a15"; python a15_pumps.py "$1" fresh 2>&1 | grep -E "cut back|away|ALLDONE|rror"; for f in a5_heightfile a9_instances a10_walls a11_trees a12_poles a13_signs a14_water_rails_far a17_life a18_roadsigns a19_people_routes a20_posters a22_wall_solid a23_extras; do echo "== $f"; python $f.py "$1" 2>&1 | grep -v "handmade\|old highway" | tail -2 | cut -c1-240; done
python - "$1" <<'P'
import sys; sys.path[:0]=[sys.argv[1],'.']
from mlib import *; import glob
def names(p):
    o=[]
    for f in glob.glob(OUT+'glb/'+p): h=open(f,'rb'); h.read(12); n,_=struct.unpack('<II',h.read(8)); o+=[m['name'] for m in json.loads(h.read(n))['meshes']]
    return sorted(o)
json.dump(dict(Roads=names('roads_[0-9]*.glb'),Walls=names('walls_*.glb')+names('gates.glb'),Wires=names('wires_*.glb'),Signs=names('signs.glb'),Signs2=names('roadsigns.glb'),WallCol=names('wallcol_*.glb')),open(OUT+'tiles.json','w'))
import json as J; D=OUT+'signs/'; j=J.load(open(D+'jobs.json',encoding='utf-8')); open(D+'pages.tsv','w',encoding='utf-8').write('\n'.join('\t'.join([str(p),e['t'],e['k'],e['bg'],e['fg'],e['ac'],str(e['st'])]) for p,L in enumerate(j['pages']) for e in L))
P
powershell.exe -NoProfile -ExecutionPolicy Bypass -File draw_signs.ps1 "C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/SourceFiles/Mangalore/signs" | tail -1; cp ../../../SourceFiles/Mangalore/signs/T_MG_*.png ../../../SourceFiles/Mangalore/tex/; echo REBUILD DONE
