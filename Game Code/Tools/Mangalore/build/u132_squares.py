# Unreal without a window (cmdlet.sh): makes one small level per square of a132_squares.py -> /Game/Mangalore/Squares/<N|M>_xx_yy. Only squares whose content changed are made again (squares/done_*.json). Every file is checked after saving; a locked file (virus scanner) is tried again.
# start it with squares.sh (squares_prep.py cuts the shares and takes the old files away first). environment: MG_PART=i (which share), MG_ONLY=N_12_13,M_12_13 (only these)
import unreal,json,time,os,array
t0=time.time(); ROOT=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); exec(open(ROOT+'Tools/Mangalore/build/sq_part.py',encoding='utf-8').read())
R=ROOT+'SourceFiles/Mangalore/squares/'; S=json.load(open(R+'squares.json')); K=json.load(open(R+'kinds.json')); D='/Game/Mangalore/Squares/'; F=ROOT+'Content/Mangalore/Squares/'; ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
i=int(os.environ.get('MG_PART','0')); ONLY=[q for q in os.environ.get('MG_ONLY','').split(',') if q]; todo=ONLY or json.load(open(R+f'share_{i}.json')); say('worker',i,'squares',len(todo)); mine={}; my=R+f'done_{i+1:02d}_{int(t0)}.json'
def here(): return ues.get_editor_world().get_path_name().split('.')[0]
for z,nm in enumerate(todo):
    q=S['squares'][nm]; B=array.array('f'); B.frombytes(open(R+nm+'.bin','rb').read()); ix,iy=int(nm[2:4]),int(nm[5:7]); ok=False
    for t in range(6):
        if les.new_level(D+nm) and here()==D+nm: ok=True; break
        time.sleep(1); les.new_level(f'/Temp/leer_{i}_{z}_{t}')
    if not ok: err.append('no level '+nm); say('NO LEVEL',nm,here()); continue
    for t,L in ((t,[x for x in q['parts'] if kind(K[x[0]])==t]) for t in 'HPRX'):
        for j,(kid,off,m) in enumerate(L):
            k=K[kid]
            if j%40==0: act,h=group(f'SQ_{nm}_{t}{j//40}'); act.set_editor_property('tags',['SQ',nm]+([] if t=='X' else ['SQ'+t]))
            part(h,k,B[off:off+m*(10+k['cd'])],k['seed']+ix*7919+iy*104729)
    s0=os.path.getsize(F+nm+'.umap'); m0=os.path.getmtime(F+nm+'.umap'); ok=False
    for t in range(8):
        les.save_current_level()
        if os.path.getsize(F+nm+'.umap')>s0 and os.path.getmtime(F+nm+'.umap')>=m0: ok=True; break
        time.sleep(1)
    if not ok: err.append('not saved '+nm); say('NOT SAVED',nm); continue
    mine[nm]=q['h']
    if z%20==19 or z==len(todo)-1: json.dump(mine,open(my,'w')); say(z+1,'of',len(todo),nm,'%.0f s'%(time.time()-t0),'errors',len(err),err[:3])
    if z%40==39: unreal.SystemLibrary.collect_garbage()
json.dump(mine,open(my,'w')); say('DONE',len(mine),'errors',len(err),err[:5],'%.0f s'%(time.time()-t0))
