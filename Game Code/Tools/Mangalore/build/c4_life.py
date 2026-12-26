# Unreal without a window: traffic (AMGTraffic, lanes of a140_lanes.py), free camera (AMGFlyCam), entrances of the shops (a142_aprons.py); old letters without a house go out. In the city level.
import unreal,json,struct,time,array,wave
t0=time.time(); say=lambda *a:print('MGX',*a,'%.0f s'%(time.time()-t0),flush=True); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'SourceFiles/Mangalore/'; B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V=unreal.Vector
T=[]
for f in('Drive_Car','Drive_Bike','Horn'): t=unreal.AssetImportTask(); t.filename=f'{D}sounds/{f}.wav'; t.destination_path=B+'/Sounds'; t.destination_name=f; t.automated=True; t.replace_existing=True; t.save=False; T.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(T); SD={}
for f in('Drive_Car','Drive_Bike','Horn'): x=unreal.load_asset(f'{B}/Sounds/{f}'); x.set_editor_property('looping',f!='Horn'); eal.save_loaded_asset(x,False); SD[f]=x
unreal.SystemLibrary.execute_console_command(None,'grass.Enable 0'); say('open',les.load_level(B+'/Maps/Mangalore')); A=list(eas.get_all_level_actors()); n=0
for a in A:
    l=a.get_actor_label()
    if l in('MG_Traffic','MG_FlyCam') or l.startswith('MG_Apron') or l in('NSC_City_Shops_VISHWAS HEIGHTS','NSC_City_Shops_GATE WAY OF PUMPWELL'): eas.destroy_actor(a); n+=1
say('out',n); b=open(D+'life/lanes.bin','rb'); H=json.loads(b.readline()); rd=lambda t,k:array.array(t,b.read(k*4)); P=rd('f',H['p']*3); SP=rd('f',H['p']); X={k:list(rd('i',H[k])) for k in('First','NextFirst','NextLane','Junction','Rank')}; ST=list(rd('f',H['StopAt']))
a=eas.spawn_actor_from_class(unreal.MGTraffic,V(0,0,0)); a.set_actor_label('MG_Traffic'); a.set_folder_path('Game'); a.set_editor_property('Pts',[V(P[i],P[i+1],P[i+2]) for i in range(0,len(P),3)]); a.set_editor_property('PtSpeed',list(SP)); [a.set_editor_property(k,v) for k,v in X.items()]; a.set_editor_property('StopAt',ST); say('lanes in')
W,SI,GY,BK,RD,BL,BR,CR,GN,LB=(.66,.66,.64),(.40,.41,.42),(.12,.125,.13),(.012,.012,.013),(.29,.012,.013),(.014,.045,.18),(.13,.070,.040),(.56,.50,.38),(.014,.10,.045),(.10,.25,.40); CAR=[W]*7+[SI]*4+[GY]*3+[RD]*2+[BL]*2+[BK]+[BR]; TWO=[BK]*4+[GY]*3+[RD]*3+[BL]*3+[W]*2+[LB]; BUS=[W,W,LB,BL,RD,GN,CR]
#      name, how many, sort, pace, colours, driver, where he sits (cm)
RIDES=[('ola',12,1,1.02,TWO,'P1',(-18,0,30)),('vespa',8,1,.95,TWO,'P4',(-18,0,30)),('scooter_v',8,1,.98,TWO,'P3',(-18,0,30)),('pulsar',10,1,1.12,TWO,'P1',(-16,0,33)),('auto',16,2,.86,None,'P4',(26,0,30)),('swift',9,0,1.05,CAR,'P1',(12,34,-12)),('duster',5,0,1.05,CAR,'P4',(10,36,4)),('honda_city',6,0,1.08,CAR,'P3',(2,34,-14)),('alto',4,0,.98,CAR,'P1',(8,32,-12)),('landcruiser',2,0,1.,CAR,'P4',(10,40,18)),('carry',3,0,.95,[W,W,SI,CR],'P3',(60,34,8)),('minitruck',3,4,.85,[W,BL,CR],'P1',(80,34,14)),('lorry',2,4,.8,None,None,(0,0,0)),('bus',6,3,.88,BUS,None,(0,0,0))]
Q=[]
for nm,k,s,pc,col,drv,at_ in RIDES:
    r=unreal.MGRide(); m=unreal.load_asset(f'{B}/Meshes/Cars2/SM_V2_{nm}'); gl=f'{B}/Meshes/Cars2/SM_V2_{nm}_Glass'; d=json.load(open(D+f'v2_{nm}.json')) if nm!='auto' else dict(size=[2.64,1.31,1.69]); p=unreal.load_asset(f'{B}/Meshes/People/SM_{drv}_sit') if drv else None
    if not m or(drv and not p): raise SystemExit('missing '+nm)
    for q,v in dict(Body=m,Glass=unreal.load_asset(gl) if eal.does_asset_exist(gl) else None,Driver=p,DriverAt=V(*at_),Length=d['size'][0]*100.,Pace=pc,Count=k,Sort=s,Paint=[unreal.LinearColor(*c,1.) for c in col or []]).items(): r.set_editor_property(q,v)
    Q.append(r)
a.set_editor_property('Rides',Q); a.set_editor_property('EngineSound',SD['Drive_Car']); a.set_editor_property('BikeSound',SD['Drive_Bike']); a.set_editor_property('HornSound',SD['Horn']); a.set_editor_property('Numbers',unreal.load_asset(B+'/Materials/MPC_MG'))
c=eas.spawn_actor_from_class(unreal.MGFlyCam,V(0,0,0)); c.set_actor_label('MG_FlyCam'); c.set_folder_path('Game'); k=0
for nm in json.load(open(D+'real/aprons.json')):
    m=unreal.load_asset(f'{B}/Meshes/Aprons/{nm}')
    if not m: raise SystemExit('missing '+nm)
    e=eas.spawn_actor_from_class(unreal.StaticMeshActor,V(0,0,0)); e.set_actor_label('MG_Apron'+nm[8:]); e.set_folder_path('Mangalore/Aprons'); e.static_mesh_component.set_static_mesh(m); e.static_mesh_component.set_cast_shadow(False); k+=1
say('entrances',k)      # (duplicate_actor crashes without a window: no more walkers from here)
say('saved',les.save_current_level()); say('DONE')
