"""Realistic version of the whole map.
Run:  blender -b --factory-startup NorthernSky_City_3_Towers.blend -P scripts/build_real.py -- [only=land,trees] [out=file.blend]"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); ARG=dict(a.split('=') for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) if '=' in a)
def step(f): exec(compile(open(os.path.join(HERE,f'real_{f}.py'),encoding='utf-8').read(),f'real_{f}.py','exec'),globals())
step('core'); ALL=['land','trees','houses','roads','life','compound','rooms','fix_outside','lobby','cams','cams2','looks','grass','finish']
for f in (ARG['only'].split(',') if 'only' in ARG else ALL): step(f)
OUTF=ARG.get('out',ROOT+'/NorthernSky_City_Real_2.blend')
if OUTF!='none':
    bpy.ops.wm.save_as_mainfile(filepath=OUTF,compress=True)
    try: bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_as_mainfile(filepath=OUTF,compress=True)
    except Exception as e: print('paths',e)
    say('saved',OUTF)
if os.environ.get('NSC_QUICK'): print('ALLDONE',flush=True); os._exit(0)
