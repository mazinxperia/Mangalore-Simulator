# Unreal: hair colours of the town people after building: grey and white hair for the old ones, near black for the others. Looks for the colour numbers in the hair surfaces. ARGS: P3=.92 P7=.72 ...
import unreal,json
mel=unreal.MaterialEditingLibrary; eal=unreal.EditorAssetLibrary; O=dict(a.split('=') for a in ARGS if '=' in a); out={}
for p,g in O.items():
    d=f'/Game/Mangalore/People/MHC_{p}/Grooms'; g=float(g)
    for a in eal.list_assets(d,recursive=False) if eal.does_directory_exist(d) else []:
        n=a.split('.')[-1]
        if not n.startswith('MI_'): continue
        m=eal.load_asset(a); S=[str(x) for x in mel.get_scalar_parameter_names(m)]; hit=[]
        for x in S:
            l=x.lower()
            if 'melanin' in l and 'red' not in l: mel.set_material_instance_scalar_parameter_value(m,x,max(.03,1.-.95*g)); hit.append(x)
            elif 'white' in l and ('amount' in l or 'ness' in l or l in('white','whiteamount')): mel.set_material_instance_scalar_parameter_value(m,x,g); hit.append(x)
            elif 'redness' in l: mel.set_material_instance_scalar_parameter_value(m,x,.02); hit.append(x)
        for x in [str(x) for x in mel.get_vector_parameter_names(m) if 'hairdye' in str(x).lower()]: q=.34+.66*min(1.,g*1.6); mel.set_material_instance_vector_parameter_value(m,x,unreal.LinearColor(q,q*.97,q*.94,1))     # Indian hair is nearly black
        mel.update_material_instance(m); eal.save_loaded_asset(m,False); out[p+' '+n]=hit or S[:14]
json.dumps(out)
