# Unreal: the one new surface of the house parts: leaves of small pot plants (colour from the mesh, light shines through)
import unreal,sys,json,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import SM,Mat
m=Mat('P_Plant','P',two_sided=True,shading_model=SM.MSM_TWO_SIDED_FOLIAGE); n=m.hl('float r=frac(R*7.3); float3 c=V*(.75+.5*r); c=lerp(c,c*float3(1.9,1.25,.7),step(.78,r)*.8); SS=c*float3(1.0,1.1,.4)*.7; return c;','FLOAT3',dict(SS='FLOAT3'),V=(m.vc(),''),R=m.one('PerInstanceRandom')); m.out(BASE_COLOR=n,SUBSURFACE_COLOR=(n,'SS'),ROUGHNESS=m.num(.45),SPECULAR=m.num(.35)); m.done(); json.dumps('ok')
