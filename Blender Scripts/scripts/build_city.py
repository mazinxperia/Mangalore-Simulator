"""NorthernSky City: Towers A, B and C + full compound + real 3 km map.
Run:  blender -b --factory-startup -P scripts/build_city.py      (saves NorthernSky_City_3_Towers.blend)"""
import os,sys,time
T0=time.time(); MASTER=True; __file__=os.path.abspath(__file__); HERE=os.path.dirname(__file__)
SKIP=set(os.environ.get('NSC_SKIP','').split(',')); OUT=os.environ.get('NSC_OUT','NorthernSky_City_3_Towers.blend')
def run(f):
    if f in SKIP: print('   (skipped)',f); return
    t=time.time(); exec(compile(open(os.path.join(HERE,f+'.py'),encoding='utf-8').read(),f+'.py','exec'),globals()); print(f'   {f}: {time.time()-t:.1f} s',flush=True)
SHOWF=14                                                      # the floor of Tower A with real, furnished flats
NOTREE=[(-470,612,40),(-505,612,30),(-188,-12,40),(-74.2,101.4,21),(-84,86,16)]
run('build_tower_a'); run('towers_bc'); run('city'); run('city2'); run('towers_bc2'); run('vehicles'); run('compound'); run('clubhouse'); run('flats'); run('highway'); run('city_looks')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,OUT),compress=True); print('>> saved',OUT,'objects',len(bpy.data.objects),'time',round(time.time()-T0),flush=True)
