# Unreal without a window (cmdlet.sh): takes everything that is now in the squares out of the city level, puts back what stays (houses, far trees, rails ...) as static things and places the loader BP_Squares with its lists. Run after a132_squares.py, u132_squares.py, u133_squares_bp.py.
import unreal,json,time,array,os
t0=time.time(); ROOT=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); exec(open(ROOT+'Tools/Mangalore/build/sq_part.py',encoding='utf-8').read())
R=ROOT+'SourceFiles/Mangalore/'; S=json.load(open(R+'squares/squares.json')); Z=json.load(open(R+'squares/stay.json')); LV='/Game/Mangalore/Maps/Mangalore'; have=set(q[:-5] for q in os.listdir(ROOT+'Content/Mangalore/Squares') if q.endswith('.umap')); lack=[q for q in S['squares'] if q not in have]; ONLY=os.environ.get('MG_LOADER')      # MG_LOADER=1: only the loader and its lists again
if lack: raise SystemExit('squares missing: '+str(lack[:9]))
unreal.SystemLibrary.execute_console_command(None,'grass.Enable 0'); say('open',les.load_level(LV),'%.0f s'%(time.time()-t0)); A=list(eas.get_all_level_actors()); say('actors',len(A)); gone=0
for a in A:
    l=a.get_actor_label()
    if (not ONLY and l.startswith('MG_I_') and not l.startswith('MG_I_MyCars')) or l=='MG_Squares' or l.startswith('MG_Solid_RailCol'): eas.destroy_actor(a); gone+=1
say('taken out',gone,'%.0f s'%(time.time()-t0)); by={}
for k in ([] if ONLY else Z): by.setdefault(k['g'],[]).append(k)
n=0
for g,L in by.items():
    for i,k in enumerate(L):
        if i%20==0: act,h=group(f'MG_I_{g}_{i//20:03d}','Mangalore/'+g)
        a=array.array('f'); a.fromfile(open(R+'squares/stay_'+k['file']+'.dat','rb'),k['n']*(10+k['cd'])); part(h,k,a,k['seed']); n+=k['n']
say('put back',n,'errors',err[:4],'%.0f s'%(time.time()-t0))
m=0
for nm in json.load(open(R+'tiles.json')).get('RailCol',[]):
    M=unreal.load_asset('/Game/Mangalore/Meshes/RailCol/'+nm)
    if not M: err.append('no '+nm); continue
    a=eas.spawn_actor_from_class(unreal.StaticMeshActor,V(0,0,0)); a.set_actor_label('MG_Solid_'+nm.replace('SM_','')); a.set_folder_path('Mangalore/RailCol'); c=a.static_mesh_component; c.set_static_mesh(M); c.set_cast_shadow(False); c.set_editor_property('affect_distance_field_lighting',False); c.set_editor_property('visible',False); a.set_actor_hidden_in_game(True); c.set_collision_profile_name('BlockAll'); c.set_editor_property('can_ever_affect_navigation',False); c.set_editor_property('generate_overlap_events',False); m+=1
say('rail strips',m,'errors',err[:3]); names=sorted(S['squares']); c=unreal.load_asset('/Game/Mangalore/Player/BP_Squares').generated_class(); s=eas.spawn_actor_from_class(c,V(0,0,0)); s.set_actor_label('MG_Squares'); s.set_folder_path('Mangalore'); grid=[-1]*1352; px=[]; py=[]; rad=[]
for i,q in enumerate(names):
    ix,iy=int(q[2:4]),int(q[5:7]); px.append(ix*400.+200.-5200.); py.append(iy*400.+200.-5200.); rad.append(180. if q[0]=='N' else 480.); grid[(0 if q[0]=='N' else 676)+iy*26+ix]=i
for k,v in dict(Sq=['/Game/Mangalore/Squares/'+q for q in names],Px=px,Py=py,Rad=rad,Grid=grid).items(): s.set_editor_property(k,v)
say('loader',len(s.get_editor_property('Sq')),'squares'); say('saved',les.save_current_level(),'%.0f s'%(time.time()-t0)); say('DONE')
