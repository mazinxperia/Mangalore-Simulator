# Unreal: real light from the lamps. One rule per kind of lamp: type, strength (candela), reach (cm), cone, colour, how far away it still shows.
import unreal,json,math,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); L=json.load(open(R+'SourceFiles/Layout/lamps.json')); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); G=float(ARGS[0]) if ARGS else 1.; C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40))
W=(255,208,158); N=(255,232,204); K=(236,244,255)
RULE={'Corridor Lamp':('spot',11,560,78,W,9000),'Tunnel Lamp':('spot',16,620,80,N,14000),'Wall Lamp':('spot',0,0,44,W,9000),'Lift Lamp':('point',4,260,0,N,5000),'Garden Lamp':('point',20,1500,0,W,26000),'Pool Lamp':('point',16,800,0,(150,226,255),20000),'Parking Lamp':('point',8,950,0,K,7000),'Club Light Panel':('spot',13,800,78,N,8000),'Club Spot':('spot',6,520,60,W,6000),'Gold Cove':('point',5,500,0,W,6000),'Home Spot':('spot',3.2,360,56,W,3500),'Table Lamp Light':('point',2.2,320,0,W,3500),'Bulb Amber':('point',.9,320,0,W,3500),'Stair Lamp':('point',4,480,0,W,5000),'Exit Lamp':('point',.6,200,0,(80,255,150),3000)}
[eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('LAMP_')]
cnt={}; done=[]
def mk(kind,p,d,typ,cd,reach,cone,col,show,folder,sz=None):
    cls=dict(spot=unreal.SpotLight,point=unreal.PointLight,rect=unreal.RectLight)[typ]; a=eas.spawn_actor_from_class(cls,unreal.Vector(*p),unreal.MathLibrary.make_rot_from_x(unreal.Vector(*d)) if typ!='point' else unreal.Rotator(0,0,0)); cnt[kind]=cnt.get(kind,0)+1; a.set_actor_label(f'LAMP_{kind}_{cnt[kind]:03d}'); a.set_folder_path('Lights/'+folder); l=a.light_component; l.set_mobility(unreal.ComponentMobility.MOVABLE)
    P=dict(intensity_units=unreal.LightUnits.CANDELAS,intensity=cd*G,attenuation_radius=reach,light_color=unreal.Color(r=col[0],g=col[1],b=col[2]),cast_shadows=False,max_draw_distance=show,max_distance_fade_range=show*.2,source_radius=4. if typ!='rect' else None,volumetric_scattering_intensity=0.)
    if typ=='spot': P.update(outer_cone_angle=cone,inner_cone_angle=cone*.35)
    if typ=='rect': P.update(source_width=sz[0],source_height=sz[1],barn_door_angle=88.); P.pop('source_radius')
    for k,v in P.items(): v is not None and l.set_editor_property(k,v)
for x in L:
    k=x['k']; p=x['p']; d=x['d']; s=max(x['s']); o=x['o']; X,Y=p[0]/100,-p[1]/100; px,py=X*C+Y*S,-X*S+Y*C; folder='Lobby' if 'Lobby' in o or 'Lamp up' in o or 'Lamp down' in o or 'Ground' in o else 'Floor 14' if 'Floor 14' in o or 'Flat' in o else 'Compound'
    if k=='Shop LED':
        if s>1: a=x['s']; q=math.radians(40); mk('Shop',[p[0],p[1],p[2]-4],[0,0,-1],'rect',34,950,0,K,9000,'Supermarket',(max(a[0],a[1])*90,min(a[0],a[1])*90))
        else: mk('Shop Spot',[p[0],p[1],p[2]-3],[0,0,-1],'spot',5,450,70,K,9000,'Supermarket')
        continue
    if k not in RULE: continue
    if any(q in o for q in('Gym','Yoga','Table Tennis','Changing','Squash')): continue          # these rooms bring their own lights (club_lights.json)
    typ,cd,reach,cone,col,show=RULE[k]
    if k=='Corridor Lamp' and (s<.13 or d[2]>-.8): continue
    if 'Flat' in o and not (8<px<21 and 0<py<12.4 and 40<p[2]/100<47): continue          # only the flat you can visit gets real lamps
    if k in('Bulb Amber','Lift Lamp','Exit Lamp','Club Light Panel','Garden Lamp'):        # neighbours of the same kind share one light
        near=next((q for q in done if q[0]==k and math.dist(q[1],p)<(95 if k!='Garden Lamp' else 60)),None)
        if near: continue
        done.append((k,p))
    if k=='Bulb Amber': cd=4
    if k=='Corridor Lamp' and 'Floor 14' in o: cd,reach=26,640
    if k=='Wall Lamp': w=x['w']; cd=w*1.25; reach=900 if w>20 else 380
    q=[p[0]+d[0]*5,p[1]+d[1]*5,p[2]+d[2]*5]
    if k=='Garden Lamp': q=[p[0],p[1],p[2]-25]
    if k=='Parking Lamp': q=[p[0],p[1],p[2]-12]
    mk(k,q,d if any(abs(v)>.01 for v in d) else [0,0,-1],typ,cd,reach,cone,col,show,folder)
    if sum(cnt.values())%60==0: await asyncio.sleep(0)
# floodlights of the courts (they are on in the real evening photos), small lights at the flat doors
def pl(x,y,z): return [(x*C-y*S)*100,-(x*S+y*C)*100,z*100]
def flood(kind,e,t,cd): a,b=pl(*e),pl(*t); mk(kind,a,[b[i]-a[i] for i in range(3)],'spot',cd,5200,58,(255,240,218),60000,'Courts')
for x,tx in((101.,109.),(124.7,116.)):
    for y,ty in((-55.6,-50.),(-35.6,-41.)): flood('Football Flood',(x,y,8.4),(tx,ty,0),430)
for x,tx in((69.,76.),(94.5,87.5)):
    for y,ty in((-54.2,-60.),(-70.4,-65.)): flood('Basketball Flood',(x,y,7.),(tx,ty,0),260)
for e in json.load(open(R+'SourceFiles/Layout/club_lights.json')): mk(e['k'],e['p'],e['d'],e.get('t','spot'),e['cd'],e['reach'],e['cone'],e['col'],4200,'Clubhouse')     # rooms rebuilt after the videos
for y in(1.45,-1.45): mk('Door Lamp',pl(11.45,y,42.7+1.75),[0,0,-1],'point',1.6,320,0,W,4000,'Floor 14')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(lamps=sum(cnt.values()),kinds=cnt))
