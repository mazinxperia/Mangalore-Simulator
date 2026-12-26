# Unreal: the older woman (P7): the loose strands of her hair hung down her cheeks like a beard. ARGS: look = only list the hair groups; hide=1 = group 1 is not drawn at any distance
import unreal,json
eal=unreal.EditorAssetLibrary; O=dict(a.split('=') for a in ARGS if '=' in a); g=eal.load_asset('/Game/Mangalore/People/MHC_P7/Grooms/Hair_S_Updo'); o=dict(cls=str(type(g)),props=[p for p in dir(g) if 'hair' in p.lower() or 'group' in p.lower()][:40])
show=lambda x:x.export_text()[:2600]
L=g.get_editor_property('hair_groups_lod'); o['lod']=[show(x) for x in L]
for n in('hair_groups_info','hair_groups_materials','hair_groups_rendering'):
    try: o[n]=[show(q) for q in g.get_editor_property(n)]
    except Exception as e: o[n]=str(e)[:200]
if 'hide' in O:
    k=int(O['hide']); X=list(L); y=X[k]; t=y.export_text().replace('bVisible=False,','').replace('GeometryType=','bVisible=False,GeometryType='); y.import_text(t); X[k]=y; g.set_editor_property('hair_groups_lod',X); eal.save_loaded_asset(g,False); o=dict(hidden=k,now=g.get_editor_property('hair_groups_lod')[k].export_text()[:300],other=g.get_editor_property('hair_groups_lod')[1-k].export_text()[:200])
json.dumps(o)
