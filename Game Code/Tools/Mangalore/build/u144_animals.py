# Unreal: cows, dogs, cats and hens are not statues any more: head goes down and up, tail swings, they breathe (moves the points in the material, no skeleton). Also: palms and bananas bend from the root of the leaf (number Palm of M_FreeLeaf).
import unreal,sys,json,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,Mat
q=open(R+'Tools/Mangalore/build/u103_vehicles.py',encoding='utf-8').read(); exec(q[q.index("F='Cars'"):q.index('def imp(')]); exec(q[q.index("LP='LocalPosition'"):q.index("if 'auto' in ARGS:")]); done=[]
m=Mat('V2_Animal',F,two_sided=True,shading_model=SM.MSM_CLEAR_COAT); c=common(m); c['AO']=m.hl('return U.y;','FLOAT1',U=m.uv(1)); t=m.e('TextureSampleParameter2D',parameter_name='Pic',texture=tex('Plates_D'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); m.c(m.uv(0),t,'UVs'); n=m.hl(BODY.replace('BASE','T').replace('PAINT','').replace('LAMP',LAMP),'FLOAT3',OUTS,T=(t,'RGB'),**c); finish(m,n)
v=m.hl('''float t=T*SP+R*61.; float x=L.x/LEN; float h=L.z/HI; float act=smoothstep(-.1,.5,sin(t*.31)); float head=smoothstep(.22,.5,x); head*=head; float nod=(.55*act*(1.+.12*sin(t*5.2))+.10*sin(t*.9))*NOD*LEN; float look=sin(t*.23+2.)*smoothstep(.3,.9,abs(sin(t*.17)))*NOD*LEN*.6; float tail=smoothstep(-.40,-.49,x)*saturate(1.25-h); float sw=sin(t*2.1)*(.35+.65*smoothstep(0.,.8,sin(t*.43)))*TAIL*LEN; float br=sin(t*1.5)*.004*LEN*smoothstep(.25,.6,h)*(1.-head)*sign(L.y); return float3(-head*nod*.18,head*look+tail*sw+br,-head*nod);''','FLOAT3',R=m.one('PerInstanceRandom'),T=m.one('Time'),L=m.one('LocalPosition'),LEN=m.par('Length',230.),HI=m.par('Height',130.),NOD=m.par('Nod',.10),TAIL=m.par('Tail',.06),SP=m.par('Pace',1.))
tr=m.e('Transform',transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); m.c(v,tr,''); m.out(WORLD_POSITION_OFFSET=tr); m.done(); P=eal.load_asset(MT+'/Cars/V2_Animal'); o={}
for nm,(nod,tail,pace) in dict(cow_f=(.10,.055,.8),zebu=(.10,.055,.75),dog=(.05,.09,1.6),dog_shiba=(.05,.07,1.4),cat=(.04,.07,1.1),chicken=(.13,.0,2.6)).items():
    d=json.load(open(R+f'SourceFiles/Mangalore/v2_{nm}.json')); k=0
    for i in range(4):
        p=f'{MT}/Cars/V2I_{nm}_{i}'
        if not eal.does_asset_exist(p): continue
        a=eal.load_asset(p); x=mel.get_material_instance_texture_parameter_value(a,'Pic'); mel.set_material_instance_parent(a,P); mel.set_material_instance_texture_parameter_value(a,'Pic',x); [mel.set_material_instance_scalar_parameter_value(a,s,float(v_)) for s,v_ in dict(Length=d['size'][0]*100,Height=d['size'][2]*100,Nod=nod,Tail=tail,Pace=pace).items()]; mel.update_material_instance(a); eal.save_loaded_asset(a,False); k+=1
    o[nm]=k
for a in eal.list_assets(MT+'/Free',recursive=False):
    s=a.split('.')[-1]
    if s.endswith('_leaf') and any(w_ in s for w_ in('palm','banana','coconut')): i=eal.load_asset(a.split('.')[0]); mel.set_material_instance_scalar_parameter_value(i,'Palm',1.); mel.set_material_instance_scalar_parameter_value(i,'Sway',.13 if 'banana' not in s else .09); mel.update_material_instance(i); eal.save_loaded_asset(i,False); o[s]=1
json.dumps(o)
