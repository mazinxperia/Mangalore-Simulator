# Unreal: the real man runs along a route of SourceFiles/Mangalore/routes.json on the real roads; reports where he gets stuck or falls. ARGS: route names, fast=1200 (cm/s), max=seconds
import unreal,asyncio,json,math,time
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); RT={r['name']:r for r in json.load(open(R+'SourceFiles/Mangalore/routes.json'))}; O=dict(a.split('=') for a in ARGS if '=' in a); NM=[a for a in ARGS if '=' not in a and a not in('keep','anylevel')]; ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':4})
w=ues.get_game_world(); pw=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); mv=pw.get_editor_property('character_movement'); old=mv.get_editor_property('max_walk_speed'); sp=float(O.get('fast','1200')); T0=time.time(); LIM=float(O.get('max','420')); out={}; LOG=R+'Saved/mg_walk.log'
mv.set_editor_property('max_acceleration',9000.); mv.set_editor_property('braking_deceleration_walking',9000.); V=unreal.Vector
for nm in NM:
    P=RT[nm]['pts']; Q=[P[0]]
    for p in P[1:]:
        if math.dist(p[:2],Q[-1][:2])>4.: Q.append(p)
    pw.set_actor_location(V(Q[0][0]*100,-Q[0][1]*100,Q[0][2]*100+120),False,True); await asyncio.sleep(3.); stuck=[]; fall=0; i=1; last=time.time(); best=1e9; done=0.; t1=time.time()
    while i<len(Q) and time.time()-T0<LIM:
        mv.set_editor_property('max_walk_speed',sp); l=pw.get_actor_location(); dx,dy=Q[i][0]*100-l.x,-Q[i][1]*100-l.y; d=math.hypot(dx,dy)
        if d<170: done+=math.dist(Q[i][:2],Q[i-1][:2]); i+=1; best=1e9; last=time.time(); continue
        if l.z/100<Q[i][2]-6: fall+=1; stuck.append((round(l.x/100),round(-l.y/100),round(l.z/100,1),'fell')); pw.set_actor_location(V(Q[i][0]*100,-Q[i][1]*100,Q[i][2]*100+130),False,True); await asyncio.sleep(.5); continue
        if d<best-12: best=d; last=time.time()
        if time.time()-last>2.6: stuck.append((round(l.x/100),round(-l.y/100),round(l.z/100,1),'stuck')); pw.set_actor_location(V(Q[i][0]*100,-Q[i][1]*100,Q[i][2]*100+130),False,True); best=1e9; last=time.time(); i+=1; await asyncio.sleep(.3); continue
        pw.add_movement_input(V(dx/d,dy/d,0),1.,True); await asyncio.sleep(0)
    out[nm]=dict(km=round(done/1000,2),of=RT[nm]['km'],end=i>=len(Q),stuck=stuck,secs=round(time.time()-t1)); open(LOG,'a').write(json.dumps({nm:out[nm]})+'\n')
mv.set_editor_property('max_walk_speed',old)
if 'keep' not in ARGS: await call_tool('EditorToolset.EditorAppToolset.StopPIE')
json.dumps(out)
