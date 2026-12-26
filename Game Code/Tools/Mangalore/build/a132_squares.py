"""The city in squares of 400 m, so that the game only keeps what is near. Everything that is drawn up to 180 m goes into N squares, up to 480 m into M squares, the rest (houses, far trees, rails) stays in the city level.
Reads inst/index.json + .bin (the lists) and city_now.json (c1_read_city.py: how each part really stands in the level). -> squares/kinds.json, squares/<N|M>_<ix>_<iy>.bin + squares.json. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1]]; import numpy as np,json,os,collections,hashlib,time
t0=time.time(); R=os.path.abspath(os.path.dirname(__file__)+'/../../..').replace('\\','/')+'/SourceFiles/Mangalore/'; P=R+'inst/'; O=R+'squares/'; os.makedirs(O,exist_ok=True)
SQ,OFF=400.,5200.; NEAR,MID=180,480; J=json.load(open(P+'index.json')); C=json.load(open(R+'city_now.json',encoding='utf-8'))['actors']; SKIP={'GreenOld','People','PeopleDry','PeopleRain','MyCars'}
now=collections.defaultdict(list)
for a in C.values():
    if a['label'].startswith('MG_I_'): now[a['label'][5:].rsplit('_',1)[0]]+=a['comps']
mp=lambda m:('/Game/Mangalore/Meshes/'+m if not m.startswith('/') else m).split('.')[0]
DP=json.load(open(P+'drop.json')) if os.path.exists(P+'drop.json') else dict(houses=[],zones=[],petrol=[]); from scipy.spatial import cKDTree
HT=cKDTree(DP['houses']) if DP['houses'] else None; PT=cKDTree(DP['petrol']) if DP['petrol'] else None; ZN=DP['zones']; out=collections.Counter()
def keep(G,a):
    x,y=a[:,0]/100,-a[:,1]/100; k=np.ones(len(a),bool)
    if G=='Houses' and HT: k&=HT.query(np.c_[x,y])[0]>.3
    if G=='Pumps' and PT: k&=PT.query(np.c_[x,y])[0]>55
    if G in('Real','Home','Houses','Pumps','Far','Rails','Landmarks','Piers','Stations','FlyLamps','MyCars','HomeCars') or not ZN: return k
    T=cKDTree(np.c_[x,y])
    for z in ZN:
        old=z['mode'] in('old','front')
        if old and G in('Trees','YardTrees','Poles','Green','Gates','Vehicles','Median','Animals'): continue      # trees and gates on the old plot stay, only what stands inside the new building goes
        if z['mode']=='open' and G not in('Gates','Trees','YardTrees','Green','Median','Extras','Yards'): continue
        c,n=np.cos(z['th']),np.sin(z['th']); mx,my=(z['x0']+z['x1'])/2,(z['y0']+z['y1'])/2; i=np.array(T.query_ball_point((z['x']+mx*c-my*n,z['y']+mx*n+my*c),np.hypot(z['x1']-z['x0'],z['y1']-z['y0'])/2+1),int)
        if not len(i): continue
        dx,dy=x[i]-z['x'],y[i]-z['y']; lx,ly=dx*c+dy*n,-dx*n+dy*c; e=0. if old else .5; k[i[(lx>z['x0']-e)&(lx<z['x1']+e)&(ly>z['y0']-e)&(ly<z['y1']+e)]]=False
    return k
K=[]; Z=[]; parts=collections.defaultdict(list); stay=collections.Counter(); moved=collections.Counter(); files=set()
for G,L in J.items():
    if G in SKIP: continue
    used=set()
    for k in L:
        if not k['n']: continue
        a=np.fromfile(P+k['file']+'.bin','f4').reshape(-1,10+k['cd']); c=None; w0=np.fromfile(P+'as_in_level/'+k['file']+'.bin','f4').reshape(-1,10+k['cd']) if k.get('was') else a      # w0 = as the level was read once (city_now.json)
        for i,q in enumerate(now[G]):
            if (i in used and not k.get('split')) or q.get('mesh','').split('.')[0]!=mp(k['mesh'].replace('_wood','') if k.get('split') else k['mesh']) or q['n']!=len(w0): continue
            if all(abs(w0[s[0],0]-s[1])<3 and abs(w0[s[0],1]-s[2])<3 for s in q['s']): c=q; used.add(i); break
        if G in('Real','Home'): c=dict(mesh=mp(k['mesh'])+'.'+k['mesh'].split('/')[-1],coll='Q' if k['coll'] else 'NO_COLLISION',cast_shadow=k['shadow'],affect_distance_field_lighting=k.get('df',0),instance_start_cull_distance=int((k.get('far') or 0)*80),instance_end_cull_distance=int((k.get('far') or 0)*100),instance_min_draw_distance=0,world_position_offset_disable_distance=int((k.get('wind') or 0)*100),shadow_cache_invalidation_behavior='STATIC',instancing_random_seed=1+len(K),mats=[],name=k['file'])
        if c is not None and k.get('split'): c=dict(c,mesh=mp(k['mesh'])+'.'+k['mesh'].split('/')[-1],coll='Q' if k['coll'] else 'NO_COLLISION',mats=[])      # wood and leaves of one tree
        if c is None and G in('Vehicles','HomeCars'):      # fewer parked ones now, or new panes: the settings of the same model (or of the Swift)
            w=lambda m:next((q for q in now[G] if q.get('mesh','').split('.')[0]==mp(m)),None); m0=k['mesh']; c=w(m0) or w('Cars2/SM_V2_swift'+m0[m0.rindex('_Glass'):]); c=dict(c,mesh=mp(m0)+'.'+m0.split('/')[-1],mats=c['mats'] if w(m0) else [])
        if c is None: raise SystemExit(f'not in the level: {G} {k["file"]}')
        far=c['instance_end_cull_distance']/100; cl='N' if 0<far<=NEAR else 'M' if 0<far<=MID else None
        kp=keep(G,a); out[G]+=int((~kp).sum()); a=a[kp]
        if not len(a): continue
        row=dict(g=G,file=k['file'],mesh=c['mesh'],cd=k['cd'],coll=int(c['coll']!='NO_COLLISION'),shadow=int(c['cast_shadow']),df=int(c['affect_distance_field_lighting']),a=c['instance_start_cull_distance'],b=c['instance_end_cull_distance'],mind=c['instance_min_draw_distance'],wind=c['world_position_offset_disable_distance'],inv=c['shadow_cache_invalidation_behavior'],seed=c['instancing_random_seed'],mats=[m or '' for m in c['mats']] if any(c['mats'] or []) else [],comp=c['name'],**({'hide':1} if k.get('hide') else {}))
        if G=='Houses' or k['file']=='track2':      # drawn everywhere, but no city-wide solid bodies (they stopped the game): houses are solid only in the near N squares (invisible copies), tracks are strips (a134_rail_solid.py)
            solid=row['coll']; row['coll']=0; stay[G]+=len(a); Z.append(dict(row,n=len(a))); a.astype('<f4').tofile(O+'stay_'+k['file']+'.dat')
            if G!='Houses' or not solid: continue
            row=dict(row,coll=1,hide=1,cd=0,shadow=0,df=0,a=0,b=0,mats=[]); a=a[:,:10]; cl='N'
        if cl is None: stay[G]+=len(a); Z.append(dict(row,n=len(a))); a.astype('<f4').tofile(O+'stay_'+k['file']+'.dat'); continue
        moved[G]+=len(a); kid=len(K); files.add(k['file']); K.append(row)
        ix=np.floor((a[:,0]/100+OFF)/SQ).astype(int); iy=np.floor((-a[:,1]/100+OFF)/SQ).astype(int); key=ix*1000+iy; o=np.argsort(key,kind='stable'); u,s=np.unique(key[o],return_index=True); s=list(s)+[len(o)]
        for j,q in enumerate(u): parts[f'{cl}_{q//1000:02d}_{q%1000:02d}'].append((kid,a[o[s[j]:s[j+1]]]))
json.dump(K,open(O+'kinds.json','w')); json.dump(Z,open(O+'stay.json','w')); idx={}; tot=0
for old in os.listdir(O):
    if old.endswith('.bin') and old[:-4] not in parts: os.remove(O+old)
for nm,L in parts.items():
    off=0; rows=[]; B=[]
    for kid,b in L: rows.append([kid,off,len(b)]); B.append(b.astype('f4').tobytes()); off+=b.size
    B=b''.join(B); h=hashlib.md5(B+json.dumps([[K[r[0]][k] for k in sorted(K[r[0]]) if k not in('actor','comp')]+r[1:] for r in rows]).encode()).hexdigest()[:12]; open(O+nm+'.bin','wb').write(B); idx[nm]=dict(parts=rows,n=sum(r[2] for r in rows),solid=sum(r[2] for r in rows if K[r[0]]['coll']),h=h); tot+=idx[nm]['n']
json.dump(dict(size=SQ,off=OFF,near=NEAR,mid=MID,squares=idx,files=sorted(files)),open(O+'squares.json','w'))
for c in 'NM':
    v=[q for n,q in idx.items() if n[0]==c]; print(c,'squares',len(v),'parts',sum(len(q['parts']) for q in v),'copies',sum(q['n'] for q in v),'most parts',max(len(q['parts']) for q in v),'most copies',max(q['n'] for q in v),'most solid',max(q['solid'] for q in v))
print('left out',dict(out)); print('kinds',len(K),'copies in squares',tot,'stay in the city',sum(stay.values()),dict(stay),'%.0f s'%(time.time()-t0)); print('ALLDONE')
