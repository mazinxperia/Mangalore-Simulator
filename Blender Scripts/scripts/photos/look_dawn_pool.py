exec(compile(open(ROOT+'/scripts/photos/rig.py',encoding='utf-8').read(),'rig','exec'),globals())
PV=ROOT+'/renders/previews/'
def blue(expo=2.3,strength=.13,win=.9,inside=1.3):
    SC['window_lights']=win; SC['street_lights']=1.; SC['city_lights']=.35; SC['inside_lights']=inside; SC['facade_lights']=1.; SC['lobby_lights']=1.; SC['wet_roads']=1.
    sky('qwantani_dusk_2_puresky_4k.hdr',285,strength,sun=0.,gain=(.55,.74,1.18),sat=1.2,el=2.); air((.105,.075,.085),(.045,.060,.105),thick=5000,band=3.,toward=3.,glow=.35,glowsize=.6,thresh=1.); film(expo,'AgX - Medium High Contrast')
def calm(k=.18):
    b=next(q for q in bpy.data.materials['Pool Water'].node_tree.nodes if q.type=='BUMP')
    if 'was' not in b: b['was']=b.inputs['Strength'].default_value if not b.inputs['Strength'].is_linked else -1.
    if b['was']>=0: b.inputs['Strength'].default_value=b['was']*k
    print('water',b['was'],[(i.name,i.is_linked,getattr(i,'default_value',None)) for i in b.inputs][:3])
AZ=116.
def deep(expo=2.5,strength=.085,win=.75):      # half an hour after sunset: the sky is deep blue, a rest of orange, the lamps take over
    blue(expo,strength,win,1.2); sky('qwantani_dusk_2_puresky_4k.hdr',AZ,strength,sun=0.,gain=(.50,.72,1.50),sat=1.22,el=2.); air((.30,.105,.022),(.022,.034,.080),thick=5000,band=8.,toward=9.,tint=(1.7,.92,.55),glow=.35,glowsize=.6,thresh=1.); film(expo,'AgX - Medium High Contrast')
