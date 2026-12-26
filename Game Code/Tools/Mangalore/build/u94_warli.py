# Unreal: the painted round pictures on the Pumpwell flyover (tex T_MG_Warli from a76_warli.py): surface Fly_Warli on the circles in the Mangalore level (cream and pale violet ones in turn). Needs the city.
import unreal,sys,json,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,NOISE,eal,Mat
m=Mat('Fly_Warli'); u=m.uv(0); W=m.world(); m.out(BASE_COLOR=m.hl('float3 t=C; float k=step(.5,R); float l=dot(t,float3(.3,.55,.15)); t=lerp(t,lerp(float3(.05,.028,.03),float3(.36,.32,.47),saturate(l*2.2)),k); t*=.80+.40*N.g; return lerp(t,float3(.20,.135,.09),.10+.22*smoothstep(.45,.75,N.r));','FLOAT3',C=m.tx(B+'/Textures/T_MG_Warli',m.hl('return float2(U.x*.5+.5,U.y*.5);','FLOAT2',U=u),'COLOR'),N=m.tx(NOISE,m.mulc(W,.113)),R=m.one('PerInstanceRandom')),ROUGHNESS=m.num(.9),SPECULAR=m.num(.25)); m.done(tall=False); f=eal.load_asset(MT+'/Fly_Warli'); n=0; k=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if 'Warli' not in a.get_actor_label(): continue
    for c in a.get_components_by_class(unreal.MeshComponent):
        for i in range(c.get_num_materials()): c.set_material(i,f); n+=1
        k.append(c.static_mesh.get_name() if hasattr(c,'static_mesh') and c.static_mesh else '?')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(circles=n,mesh=sorted(set(k))))
