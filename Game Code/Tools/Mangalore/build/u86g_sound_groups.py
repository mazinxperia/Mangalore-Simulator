# Unreal, ONE TIME, touches the sounds of the city (outside of /Game/Mangalore/UI, so the main session decides): puts every sound into its group, then the slider "City" in the settings works. Steps get their own group (their volume comes from VolSteps in BP_Man).
import unreal,json
eal=unreal.EditorAssetLibrary; U='/Game/Mangalore/UI/SC_MG_'; C,S=eal.load_asset(U+'City'),eal.load_asset(U+'Steps'); o={}
for d in('/Game/Mangalore/Sounds','/Game/NorthernSky/Sounds'):
    for p in eal.list_assets(d,False,False):
        x=eal.load_asset(p)
        if not isinstance(x,unreal.SoundWave): continue
        n=x.get_name(); g=S if n.startswith('Step') else C if n.startswith(('City_','Leaves','Drip','Rain','Market','Petrol','Station','Tube','Fridge','Outside','Inside')) else None
        if g and x.get_editor_property('sound_class_object')!=g: x.set_editor_property('sound_class_object',g); eal.save_loaded_asset(x,False); o[n]=g.get_name()
json.dumps(o)
