"""Makes the .glb files of all copied models again after a change of kit.py, houses.py, street_shapes.py, a40, a41, a42 or a48. Only shapes: no place, no dice, no list in inst/ is touched.
args: <pylib> then any of: houses gates poles pumps life rails roadsigns details home stations (or all) [out=folder] [workers=3]
houses 1 minute, stations half a minute (a40 and a48 work in a folder of their own with the ground and the plan from before the stations), the rest seconds.
Compound walls and shop boards: a91_round_tiles.py. The slots of every mesh keep the order of the file that is there now, so lists by number in Unreal stay right."""
import sys,os,subprocess,shutil,tempfile; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[sys.argv[1],HERE]
from mlib import *; import mlib
O=dict(a.split('=',1) for a in sys.argv[2:] if '=' in a); W=[a for a in sys.argv[2:] if '=' not in a]; DST=O.get('out',OUT+'glb/'); ALL='houses gates poles pumps life rails roadsigns details home stations'.split(); W=ALL if 'all' in W else W; os.makedirs(DST,exist_ok=True)
def header(fn):
    with open(fn,'rb') as f: f.read(12); n,_=struct.unpack('<II',f.read(8)); return json.loads(f.read(n)),20+n
def slots_like(new,old):
    """same order of the slots as in the old file (only the header is written again)"""
    a,sa=header(new); b,_=header(old); od={m['name']:[b['materials'][p['material']]['name'] for p in m['primitives']] for m in b['meshes']}; ch=0
    for m in a['meshes']:
        w=od.get(m['name'])
        if not w: continue
        k=lambda p:(w.index(n) if (n:=a['materials'][p['material']]['name']) in w else 99); q=sorted(m['primitives'],key=k); ch+=q!=m['primitives']; m['primitives']=q
    if not ch: return
    h=json.dumps(a,separators=(',',':')).encode(); h+=b' '*(-len(h)%4)
    with open(new,'rb') as f, open(new+'.t','wb') as g:
        f.seek(0,2); n=f.tell()-sa; f.seek(sa); g.write(struct.pack('<III',0x46546C67,2,20+len(h)+n)+struct.pack('<II',len(h),0x4E4F534A)+h)
        while (d:=f.read(1<<24)): g.write(d)
    os.replace(new+'.t',new)
def put(name,make):
    t=DST+name+'.new'; T=make(t)
    if os.path.exists(OUT+'glb/'+name): slots_like(t,OUT+'glb/'+name)
    os.replace(t,DST+name); say(name,sum(T.values()) if isinstance(T,dict) else sum(T) if isinstance(T,list) else '')
def places(fn):
    """where the road boards stand: read from their pictures in the present file"""
    j,b0=header(fn); f=open(fn,'rb'); L=[]
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k={'VEC2':2,'VEC3':3}[a['type']]; f.seek(b0+8+v.get('byteOffset',0)); return np.frombuffer(f.read(a['count']*k*4),'<f4').reshape(-1,k).astype(float)
    for n,mat,st,cl in(('SM_Dir_Boards','Sign_Dir',4,2.3),('SM_Street_Boards','Sign_Street',8,1.95)):
        p=next(p for m in j['meshes'] if m['name']==n for p in m['primitives'] if j['materials'][p['material']]['name']==mat); P=acc(p['attributes']['POSITION']); P=np.stack([P[:,0],-P[:,2],P[:,1]],1); U=acc(p['attributes']['TEXCOORD_0']); Q=[]
        for i in range(0,len(P),st): t=P[i+1]-P[i]; t/=np.linalg.norm(t); c,s=t[1],-t[0]; m=(P[i]+P[i+1])/2; Q.append((m[0]-.03*c,m[1]-.03*s,P[i,2]-cl,math.atan2(s,c),(U[i,0],U[i+2,1],U[i+1,0],U[i,1])))
        L.append(Q)
    f.close(); return L
def script(name,*a,cwd=HERE): r=subprocess.run([sys.executable,os.path.join(cwd,name),sys.argv[1],*a],capture_output=True,text=True); print((r.stdout+r.stderr).strip()[-300:],flush=True); r.check_returncode()
def own_folder(link):
    """copies of the scripts whose OUT is an own folder; big inputs are hard links (read only), results stay there"""
    d=tempfile.mkdtemp(prefix='round_',dir=O.get('tmp')).replace('\\','/')+'/'; [os.makedirs(d+q,exist_ok=True) for q in('o/glb','o/inst','o/signs','b')]
    for a,b in link.items(): os.link(OUT+b,d+'o/'+a) if os.path.getsize(OUT+b)>1e6 else shutil.copy(OUT+b,d+'o/'+a)
    for f in os.listdir(HERE):
        if f.endswith('.py'): shutil.copy(os.path.join(HERE,f),d+'b/'+f)
    t=open(d+'b/mlib.py',encoding='utf-8').read(); a="OUT=PRJ+'SourceFiles/Mangalore/'"; assert a in t; open(d+'b/mlib.py','w',encoding='utf-8').write(t.replace(a,f"OUT='{d}o/'")); return d
if __name__=='__main__':
    import street_shapes as S
    if 'gates' in W: put('gates.glb',S.gates_glb)
    if 'poles' in W: put('poles.glb',S.poles_glb)
    if 'pumps' in W: put('pumps.glb',S.pumps_glb)
    if 'life' in W: put('life.glb',lambda f:S.life_glb(f,OUT+'potholes_shape.json') is None or {})
    if 'rails' in W: put('rails.glb',S.rails_glb)
    if 'roadsigns' in W: L=places(OUT+'glb/roadsigns.glb'); put('roadsigns.glb',lambda f:S.road_boards_glb(f,*L))
    base={'archetypes.json':'archetypes.json','archetypes_meta.json':'archetypes_meta.json'}
    if 'details' in W: d=own_folder(base); script('a42_street_details.py','meshes',cwd=d+'b'); put('details.glb',lambda f:shutil.copy(d+'o/glb/details.glb',f)); shutil.rmtree(d)
    if 'home' in W: d=own_folder(base); script('a41_home_objects.py',cwd=d+'b'); put('home_objects.glb',lambda f:shutil.copy(d+'o/glb/home_objects.glb',f)); shutil.copy(d+'o/home_objects.json',DST+'../home_objects.json' if DST==OUT+'glb/' else DST+'home_objects.json'); shutil.rmtree(d)
    if 'houses' in W:
        d=own_folder(base); script('a8_house_models.py','workers='+O.get('workers','3'),cwd=d+'b')
        for f in sorted(os.listdir(d+'o/glb')): put(f,lambda t:shutil.move(d+'o/glb/'+f,t) and None)
        shutil.copy(d+'o/archetypes_meta.json',DST+'../archetypes_meta.json' if DST==OUT+'glb/' else DST+'archetypes_meta.json'); shutil.rmtree(d)
    if 'stations' in W:
        d=own_folder({'ground.npy':'ground_before_station.npy','plan.npz':'plan_before_station.npz','signs/T_MG_Sign_Station_D.png':'signs/T_MG_Sign_Station_D.png',**{f:f for f in('bld_final.npy','road_samples.npz','compound.npy','inst/track.bin','inst/rail_deck.bin','inst/pier_rail.bin','inst/mast.bin')}})
        for q,g in(('a40_stations.py','stations.glb'),('a48_station_more.py','stations2.glb')): script(q,cwd=d+'b'); put(g,lambda f:shutil.copy(d+'o/glb/'+g,f))
        shutil.rmtree(d)
    say('ALLDONE',W)
