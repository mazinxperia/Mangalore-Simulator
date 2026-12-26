# Unreal: after u2_import.py of v2_*.glb (folder=Cars2): pictures of the models become surfaces (children of V2_Tex), every vehicle gets simple boxes to bump into (cheap), glass gets none. ARGS: names (none = all v2_*.json); again = pictures again
import unreal,json,os,asyncio,sys,importlib,glob
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.path.insert(0,R+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,TX,mel,eal,at
O=R+'SourceFiles/Mangalore/'; F=[a for a in ARGS if a not in('anylevel','again')] or [os.path.basename(f)[3:-5] for f in glob.glob(O+'v2_*.json')]+['auto']; o=dict(surfaces=0,boxes=0,missing=[],bad=[]); par=eal.load_asset(MT+'/Cars/V2_Tex'); V=unreal.Vector
def box(cx,cy,cz,x,y,z): k=unreal.KBoxElem(); [k.set_editor_property(a,b) for a,b in dict(center=V(cx,cy,cz),x=x,y=y,z=z).items()]; return k
for n in F:
    p=O+f'v2_{n}.json'; d=json.load(open(p)) if os.path.exists(p) else dict(size=[2.64,1.31,1.69],pictures={})
    for m,t in d['pictures'].items():
        a=TX+m+'_D'
        if not eal.does_asset_exist(a) or 'again' in ARGS:
            k=unreal.AssetImportTask(); k.filename=O+'tex/'+t; k.destination_path=B+'/Textures'; k.destination_name=t[:-4]; k.automated=True; k.replace_existing=True; k.save=False; at.import_asset_tasks([k]); x=eal.load_asset(a)
            if not x: o['bad'].append('picture '+t); continue
            x.set_editor_property('max_texture_size',2048 if n in('lorry','bus','jcb') else 1024); x.set_editor_property('compression_no_alpha',True); eal.save_loaded_asset(x,False)
        q=f'{MT}/Cars/{m}'; i=eal.load_asset(q) if eal.does_asset_exist(q) else at.create_asset(m,MT+'/Cars',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,par); mel.set_material_instance_texture_parameter_value(i,'Pic',eal.load_asset(a)); mel.update_material_instance(i); eal.save_loaded_asset(i,False); o['surfaces']+=1
    await asyncio.sleep(0)
    for suf in('','_Glass','_GlassFar'):
        q=f'{B}/Meshes/Cars2/SM_V2_{n}{suf}'
        if not eal.does_asset_exist(q): suf or o['missing'].append(n); continue
        m=eal.load_asset(q)
        for i,s in enumerate(m.get_editor_property('static_materials')):
            w=str(s.material_slot_name); x=next((eal.load_asset(f'{MT}/{f}/{w}') for f in('Cars',) if eal.does_asset_exist(f'{MT}/{f}/{w}')),None)
            if x and (not s.material_interface or s.material_interface.get_name()!=w): m.set_material(i,x)
            elif not x: o['bad'].append(n+' no surface '+w)
        b=m.get_editor_property('body_setup'); g=b.get_editor_property('agg_geom'); X,Y,Z=[v*100 for v in d['size']]; L=[]
        if not suf:
            if n in('swift','alto','honda_city','duster','landcruiser','audi','ambassador'): L=[box(0,0,Z*.31,X*.97,Y*.86,Z*.46),box(-X*.05,0,Z*.72,X*.52,Y*.74,Z*.52)]
            elif n in('auto','carry','bus'): L=[box(0,0,Z*.53,X*.96,Y*.90,Z*.92)]
            elif n in('lorry','minitruck'): L=[box(X*.34,0,Z*.52,X*.30,Y*.86,Z*.9),box(-X*.15,0,Z*.33,X*.66,Y*.86,Z*.40)]
            elif n=='jcb': L=[box(X*.05,0,Z*.40,X*.62,Y*.95,Z*.75),box(X*.40,0,Z*.16,X*.20,Y*.95,Z*.30),box(-X*.38,0,Z*.5,X*.2,Y*.5,Z*.95)]
            elif n in('ola','vespa','scooter_v','scooter_y','pulsar','jawa','bic_v','bic'): L=[box(0,0,Z*.40,X*.94,min(Y*.55,42),Z*.78)]
            elif n in('crow','tiffin','fruits','umbrella_c','banana'): L=[]
            else: L=[box(0,0,Z*.46,X*.90,Y*.86,Z*.90)]
        for k in('box_elems','sphyl_elems','sphere_elems','convex_elems'): g.set_editor_property(k,L if k=='box_elems' else [])
        b.set_editor_property('agg_geom',g); b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX); o['boxes']+=len(L); eal.save_loaded_asset(m,False)
    await asyncio.sleep(0)
o['bad']=o['bad'][:12]; json.dumps(o)
