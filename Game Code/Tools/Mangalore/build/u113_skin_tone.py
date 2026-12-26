# Unreal: natural brown skin for the town people, everybody a little different (before 24 Dec 2026 nearly black). Standing copies (PS_*) and walkers (MHC_*). ARGS: k=1.0 (all brighter or darker)
import unreal,json
eal=unreal.EditorAssetLibrary; mel=unreal.MaterialEditingLibrary; O=dict(a.split('=') for a in ARGS if '=' in a); K=float(O.get('k','1')); o={}
V=dict(P1=1.95,P2=1.70,P3=1.45,P4=2.05,P5=1.50,P6=2.20,P7=1.65,P8=2.30); SA=dict(P1=-.06,P2=-.05,P3=-.03,P4=-.07,P5=-.03,P6=-.09,P7=-.05,P8=-.10)
L=[a.split('.')[0] for a in eal.list_assets('/Game/Mangalore/Materials/PeopleSkin')]+[a.split('.')[0] for a in eal.list_assets('/Game/Mangalore/People',recursive=True) if '/MHC_P' in a and '/Materials/' in a]
for p in L:
    n=p.split('/')[-1]; who=next((k for k in V if f'_{k}_' in n or f'/MHC_{k}/' in p),None)
    if not who or not any(k in n for k in('Body','Face')) or 'Eye' in n or 'Hair' in n: continue
    m=eal.load_asset(p)
    if not isinstance(m,unreal.MaterialInstanceConstant): continue
    P=[str(x) for x in mel.get_scalar_parameter_names(m)]
    if 'Basecolor Global Value Post-Bake' not in P: o.setdefault('without',[]).append(n); continue
    b=round(mel.get_material_instance_scalar_parameter_value(m,'Basecolor Global Value Post-Bake'),2); mel.set_material_instance_scalar_parameter_value(m,'Basecolor Global Value Post-Bake',V[who]*K); mel.set_material_instance_scalar_parameter_value(m,'Basecolor Global Saturation Post-Bake',SA[who]); mel.update_material_instance(m); eal.save_loaded_asset(m,False); o[f'{who} {n}']=[b,round(V[who]*K,2)]
json.dumps(o)
