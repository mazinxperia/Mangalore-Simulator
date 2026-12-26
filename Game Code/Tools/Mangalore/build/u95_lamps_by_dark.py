# Unreal: lamps, lit letters and lit windows of NorthernSky glow only when the street lamps burn (number Lamps in MPC_MG), in the Mangalore level only (the materials of the first level stay as they are). ARGS: off = back to the old ones. Needs the city.
import unreal,sys,json,importlib,collections
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,mel,eal,at,Mat
D=MT+'/Lamps'; OLD='/Game/NorthernSky/Materials/Lamps/'; W=('NSC_Pool','NSC_Gate','NSC_Garden','NSC_Courts','NSC_Towers_Sign','NSC_Towers_Lights'); n=collections.Counter(); off='off' in ARGS
if not off:
    m=Mat('M_MG_LampDusk'); g=m.e('VectorParameter',parameter_name='Glow',default_value=unreal.LinearColor(1,.8,.55,1)); st=m.pn('Strength',10.) if hasattr(m,'pn') else m.e('ScalarParameter',parameter_name='Strength',default_value=10.); ba=m.e('VectorParameter',parameter_name='Base',default_value=unreal.LinearColor(.62,.62,.60,1)); lo=m.e('ScalarParameter',parameter_name='DayLeft',default_value=0.)
    m.out(EMISSIVE_COLOR=m.hl('return G.rgb*S*max(L,DL);','FLOAT3',G=g,S=st,L=m.cp('Lamps'),DL=lo),BASE_COLOR=m.hl('return B_.rgb;','FLOAT3',B_=ba),ROUGHNESS=m.num(.28),SPECULAR=m.num(.5)); m.done(tall=False); par=eal.load_asset(MT+'/M_MG_LampDusk')
def dusk(o):
    k='MI_Dusk_'+o.get_name()[3:]; p=f'{D}/{k}'; i=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(k,D,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,par); c=mel.get_material_instance_vector_parameter_value(o,'Glow'); mel.set_material_instance_vector_parameter_value(i,'Glow',c); mel.set_material_instance_scalar_parameter_value(i,'Strength',mel.get_material_instance_scalar_parameter_value(o,'Strength'))
    if 'Letter' in k: mel.set_material_instance_vector_parameter_value(i,'Base',unreal.LinearColor(.04,.10,.42,1) if 'Blue' in k else unreal.LinearColor(.55,.55,.56,1))
    mel.update_material_instance(i); eal.save_loaded_asset(i,False); return i
C={}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if not a.get_actor_label().startswith(W): continue
    for c in a.get_components_by_class(unreal.MeshComponent):
        for i,q in enumerate(c.get_materials()):
            if not q: continue
            k=q.get_name()
            if off and k.startswith('MI_Dusk_'): c.set_material(i,eal.load_asset(OLD+'MI_'+k[8:])); n[k]+=1
            elif not off and q.get_path_name().startswith(OLD):
                if k not in C: C[k]=dusk(q)
                c.set_material(i,C[k]); n[k]+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(n))
