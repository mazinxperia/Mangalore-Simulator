exec(compile(open(ROOT+'/scripts/photos/rig.py',encoding='utf-8').read(),'rig','exec'),globals())
PV=ROOT+'/renders/previews/'
def night(expo=2.6,strength=.022,city=.75,street=1.6,win=.8):
    SC['window_lights']=win; SC['street_lights']=street; SC['city_lights']=city; SC['inside_lights']=1.; SC['facade_lights']=1.2; SC['lobby_lights']=1.; SC['wet_roads']=.6
    sky('qwantani_dusk_2_puresky_4k.hdr',285,strength,sun=0.,gain=(.42,.72,1.6),sat=1.2,el=2.); air((.030,.018,.014),(.010,.013,.024),thick=6000,band=5.,toward=3.,glow=.45,glowsize=.55,thresh=.9); film(expo,'AgX - Medium High Contrast')
