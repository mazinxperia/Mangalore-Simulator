# Unreal: builds a rigged MetaHuman design into real game parts. ARGS: name=Man q=HIGH|MEDIUM|LOW -> /Game/Mangalore/People/<name>
import unreal,json,time
eal=unreal.EditorAssetLibrary; sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); O=dict(a.split('=') for a in ARGS if '=' in a); n=O['name']; c=eal.load_asset('/Game/Mangalore/People/MHC_'+n); t0=time.time(); o={}
if not sub.is_object_added_for_editing(c): sub.try_add_object_to_edit(c)
o['can']=str(sub.can_build_meta_human(c)); p=unreal.MetaHumanCharacterEditorBuildParameters(); o['fields']=[x for x in dir(p) if not x.startswith('_')]
p.pipeline_type=unreal.MetaHumanDefaultPipelineType.OPTIMIZED; p.pipeline_quality=getattr(unreal.MetaHumanQualityLevel,O.get('q','HIGH')); p.absolute_build_path='/Game/Mangalore/People'; p.common_folder_path='/Game/Mangalore/People/Common'; p.enable_wardrobe_item_validation=False
try: o['r']=str(sub.build_meta_human(c,p))[:300]
except Exception as e: o['err']=str(e)[:400]
o['made']=[a.split('/')[-1].split('.')[0] for a in eal.list_assets('/Game/Mangalore/People',recursive=True)][:60]; o['secs']=round(time.time()-t0); json.dumps(o)
