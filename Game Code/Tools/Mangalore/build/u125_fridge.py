# Unreal: surface of the drinks and the lit inside of the shop fridge (fill_fridge.py): colours from the points of the mesh, alpha = how much it shines by itself (the lamp of the fridge is always on)
import unreal,json,sys,importlib
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.path.insert(0,R+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,TX,mel,eal,at,SM,BL,Mat,NOISE
m=Mat('fridge_goods','Free'); n=m.hl('EM=C*A*max(max(LP,NO*.9),.45)*1.55; return C*.86;','FLOAT3',dict(EM='FLOAT3'),C=(m.vc(),''),A=(m.vc(),'A'),LP=m.lamps(),NO=m.cp('Noon')); m.out(BASE_COLOR=n,EMISSIVE_COLOR=(n,'EM'),ROUGHNESS=m.num(.20),SPECULAR=m.num(.5)); m.done(rain=False); json.dumps(['fridge_goods'])
