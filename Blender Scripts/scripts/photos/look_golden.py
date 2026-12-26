exec(compile(open(ROOT+'/scripts/photos/rig.py',encoding='utf-8').read(),'rig','exec'),globals())
PV=ROOT+'/renders/previews/'
def gold(seen,tint,warm,expo):
    SC['window_lights']=1.5; SC['street_lights']=.8; SC['city_lights']=.3
    camera((172,-64,38),(0,-23,50),24); sky('kloppenheim_06_puresky_16k.hdr',281,.80,sun=8.5,suncol=(1,.44,.12),el=6,cut=60); air(warm,(.33,.31,.38),thick=3800,tint=tint,band=5.,toward=3.,glow=.6,glowsize=.8,thresh=1.8,seen=seen); film(expo,'AgX - High Contrast')
