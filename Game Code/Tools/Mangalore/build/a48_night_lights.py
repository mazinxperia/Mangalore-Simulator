"""The light of the city at night. 1) every lamp of the map gets a kind: white LED, orange sodium, broken, flickering (rows of one road are alike); 2) light points for the game (inst/nl_*.bin: near the player real lamps are lit there);
3) a map of the lamp light on the ground (tex/T_MG_Night_M.png, 4096, R warm, G white, square root coded, full = 12 lux) and of the ground height (tex/T_MG_GroundZ_M.png, 16 bit, -25..115 m), so far streets are lit too. args: <pylib>
Run after a9/a13/a15/a17/a24/a40/a42 and before u10_instances.py Poles Details."""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a9_instances import index; import struct,zlib
from scipy.signal import fftconvolve; from PIL import Image
P=OUT+'inst/index.json'; J=json.load(open(P)); MP_='/Game/Mangalore/Materials/P/'
def raw(fn):
    f=open(fn,'rb'); f.read(12); n,_=struct.unpack('<II',f.read(8)); j=json.loads(f.read(n)); n,_=struct.unpack('<II',f.read(8)); b=f.read(n); CT={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(b,CT[a['componentType']],a['count']*k,o).reshape(-1,k)
    return j,acc
def spots(fn,mat,gap=1.3,nrm=False):
    """middle points (local, Unreal axes, metres) of the parts of one surface in every mesh of a file"""
    j,acc=raw(OUT+f'glb/{fn}.glb'); M=[m['name'] for m in j['materials']]; o={}
    if mat not in M: return o
    for m in j['meshes']:
        for p in m['primitives']:
            if M[p['material']]!=mat: continue
            X=acc(p['attributes']['POSITION'])[:,[0,2,1]].astype(float); N=acc(p['attributes']['NORMAL'])[:,[0,2,1]].astype(float); q=[]
            for v,n in zip(X[::1 if len(X)<4000 else 3],N[::1 if len(X)<4000 else 3]):
                for a in q:
                    if np.linalg.norm(a[0]/a[2]-v)<gap: a[0]+=v; a[1]+=n; a[2]+=1; break
                else: q.append([v.copy(),n.copy(),1])
            o.setdefault(m['name'],[]).extend((a[0]/a[2],a[1]/max(np.linalg.norm(a[1]),1e-6)) for a in q)
    return o
def rows(q): return np.fromfile(OUT+f"inst/{q['file']}.bin",'<f4').reshape(-1,10+q['cd'])
def put(A,l):
    """local point (metres) -> world cm for all rows"""
    v=np.asarray(l)*100*A[:,7:10]; q=A[:,3:7]; t=2*np.cross(q[:,:3],v); return A[:,:3]+v+q[:,3:4]*t+np.cross(q[:,:3],t)
def h01(x,y,k): s=np.sin(np.floor(x)*12.9898+np.floor(y)*78.233+k*37.719)*43758.5453; return s-np.floor(s)
def whole(L,ends):
    """puts lists that were split by an earlier run together again"""
    o={}; r=[]
    for q in L:
        b,e=q['file'].rsplit('_',1) if '_' in q['file'] else (q['file'],'')
        if e in ends: o.setdefault(b,[]).append(q)
        else: r.append(q)
    for b,G in o.items(): A=np.concatenate([rows(q) for q in G]); A.astype('<f4').tofile(OUT+f'inst/{b}.bin'); r.append(dict({k:v for k,v in G[0].items() if k!='slot'},file=b,n=len(A)))
    return r
J['Poles']=whole(J['Poles'],('led','sod','off','flick')); J['Details']=whole(J['Details'],('on','off'))
q0=np.load(OUT+'road_samples.npz',allow_pickle=True); from scipy.spatial import cKDTree; RT=cKDTree(np.stack([q0['x'],q0['y']],1)); mv=0          # more lamps: on main roads nearly every pole has one, in small streets about half
for k in range(4):
    a,b=[next(q for q in J['Poles'] if q['file']==f'pole_{k}_{l}') for l in(0,1)]; A,B=rows(a),rows(b); _,i=RT.query(np.stack([A[:,0]/100,-A[:,1]/100],1)); c=q0['c'][i]; m=h01(A[:,0]/11,A[:,1]/11,9)<np.where(c<=3,.88,np.where(c<=5,.62,.34)); mv+=int(m.sum())
    if m.any(): A[~m].astype('<f4').tofile(OUT+f"inst/{a['file']}.bin"); np.concatenate([B,A[m]]).astype('<f4').tofile(OUT+f"inst/{b['file']}.bin"); a['n']=int((~m).sum()); b['n']=len(B)+int(m.sum())
print('poles that got a lamp',mv,'classes',np.bincount(q0['c'].astype(int)))
PT={k:[] for k in('led','sod','flick','shop','porch','area')}; heads=spots('poles','P_Light'); G=[]; cnt={}
for q in J['Poles']:
    q={k:v for k,v in q.items() if k!='slot'}; nm=q['mesh'].split('/')[-1]
    if nm not in heads: G.append(q); continue
    A=rows(q); big='Lamp_' in nm; r=h01(A[:,0]/7,A[:,1]/7,1); road=h01(A[:,0]/38000,A[:,1]/38000,2); kind=np.where(r<(.05 if big else .15),'off',np.where(r<(.07 if big else .20),'flick',np.where(road<(.25 if big else .42),'sod','led')))
    for k in('led','sod','off','flick'):
        B=A[kind==k]; cnt[k]=cnt.get(k,0)+len(B)
        if not len(B): continue
        f=f"{q['file']}_{k}"; B.astype('<f4').tofile(OUT+f'inst/{f}.bin'); G.append(dict(q,file=f,n=len(B),slot={'P_Light':MP_+dict(led='P_Light_LED',sod='P_Light_Sod',off='P_Light_Off',flick='P_Light_Flick')[k]}))
        if k!='off': [PT[k].append(put(B,c-np.array([0,0,.12]))) for c,_ in heads[nm]]
index('Poles',G)
wl=spots('details','P_Light')['SM_D_WallLamp']; G=[]
for q in J['Details']:
    if not q['file'].endswith('WallLamp'): G.append(q); continue
    A=rows(q); on=h01(A[:,0]/9,A[:,1]/9,3)<.5
    for k,B in(('on',A[on]),('off',A[~on])): B.astype('<f4').tofile(OUT+f"inst/{q['file']}_{k}.bin"); G.append(dict({a:b for a,b in q.items() if a!='slot'},file=f"{q['file']}_{k}",n=len(B),**({} if k=='on' else dict(slot={'P_Light':MP_+'P_Light_Off'}))))
    PT['porch'].append(put(A[on],wl[0][0]+wl[0][1]*.12))
index('Details',G)
for q in J['Life']:
    if q['file'].startswith('stall_'): PT['shop'].append(put(rows(q),[0,.35,1.95]))
    if q['file']=='bus_stop': [PT['shop'].append(put(rows(q),c-np.array([0,0,.15]))) for c,_ in spots('life','P_Light')['SM_Bus_Stop']]
pu=spots('pumps','P_Light')
for q in J['Pumps']: L=pu.get(q['mesh'].split('/')[-1],[]); [PT['area'].append(put(rows(q),c-np.array([0,0,.12]))) for i,(c,_) in enumerate(L) if i%2==0 and c[2]>3]
st=spots('stations','P_Light')
for q in J['Stations']:
    n=q['mesh'].split('/')[-1]; L=st.get(n,[])
    if n=='SM_Station_Roof': PT['area'].append(put(rows(q),np.mean([c for c,_ in L],0)-np.array([0,0,.2])))
    elif n=='SM_Station_Lamp': [PT['area'].append(put(rows(q),c-np.array([0,0,.15]))) for c,_ in L]
    elif n=='SM_Station_TeaStall': PT['shop'].append(put(rows(q),np.mean([c for c,_ in L],0)-np.array([0,.3,.2])))
HL={},{}; H={q['mesh'].split('/')[-1]:q for q in J['Houses']}; ng=0
for i in range(13):
    for k,c in spots(f'house_{i:02d}','H_Lamp').items(): A=rows(H[k]); A=A[np.modf(A[:,17]*37.1)[0]<.62] if k in H else A[:0]; [PT['porch'].append(put(A,p-np.array([0,0,.12]))) for p,_ in c]
    for k,c in spots(f'house_{i:02d}','H_Goods',2.2).items():
        if k in H: A=rows(H[k]); ng+=len(A)*len(c); [PT['shop'].append(put(A,p+n*[1,1,0]*1.0+np.array([0,0,1.0 if p[2]<1.9 else .3]))) for p,n in c]
PT={k:np.concatenate(v) for k,v in PT.items()}
for k,v in PT.items(): v=v[(np.abs(v[:,:2])<505000).all(1)]; np.c_[v,np.zeros((len(v),3)),np.ones((len(v),4))].astype('<f4').tofile(OUT+f'inst/nl_{k}.bin'); PT[k]=v
json.dump({k:len(v) for k,v in PT.items()},open(OUT+'night_lights.json','w')); print({k:len(v) for k,v in PT.items()},'shop fronts',ng,cnt)
N=4096; C=2*E/N; Z=np.load(OUT+'ground.npy',mmap_mode='r'); M=np.zeros((2,N,N),np.float32)
for k,I,rc,ch in(('led',230,24,1),('sod',210,24,0),('flick',90,24,1),('shop',11,8,1),('porch',7,7,0),('area',75,14,1)):
    v=PT[k]; u=(v[:,0]/100+E)/C-.5; w=(v[:,1]/100+E)/C-.5; i0,j0=np.floor(w).astype(int),np.floor(u).astype(int); fi,fj=w-i0,u-j0; D=np.zeros((N,N),np.float32)
    for a,b,wt in((0,0,(1-fi)*(1-fj)),(0,1,(1-fi)*fj),(1,0,fi*(1-fj)),(1,1,fi*fj)): np.add.at(D,(np.clip(i0+a,0,N-1),np.clip(j0+b,0,N-1)),wt)
    gz=np.asarray(Z)[np.clip(((E-(-v[:,1]/100))/ST).astype(int),0,8128),np.clip(((v[:,0]/100+E)/ST).astype(int),0,8128)]; h=float(np.clip(np.median(v[:,2]/100-gz),1.5,9.)); n=int(rc/C)+1; y,x=np.mgrid[-n:n+1,-n:n+1]*C; r=np.hypot(x,y); K=I*h/(r*r+h*h)**1.5*np.clip(1.15-(r/rc)**2,0,1); M[ch]+=np.maximum(fftconvolve(D,K.astype(np.float32),'same'),0); print(k,'height',round(h,1),'under lamp',round(float(K.max()),2),'lux')
M=6*(1-np.exp(-M/6)); e=np.sqrt(np.clip(M/12,0,1)); im=np.zeros((N,N,3),np.uint8); im[...,0]=e[0]*255; im[...,1]=e[1]*255; Image.fromarray(im).save(OUT+'tex/T_MG_Night_M.png')
k=np.linspace(0,8128,2049); k=((k[1:]+k[:-1])/2).astype(int); z=np.asarray(Z)[np.ix_(k,k)]; Image.fromarray(np.clip((z+25)/140*65535,0,65535).astype(np.uint16)).save(OUT+'tex/T_MG_GroundZ_M.png'); print('map max lux',float(M.max()),'lit part',round(float((M.sum(0)>.3).mean()),3)); Image.fromarray(im).resize((1000,1000)).save(sys.argv[2]) if len(sys.argv)>2 else 0
