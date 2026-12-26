"""One hidden solid shape per 200 m square for trees, poles, gates and all small things (24 Dec 2026: 460,000 single bodies stopped the game for 8 to 13 s).
From the real triangles (solid_shapes.json, u130) every kind gets a few upright blocks where a walking man (up to 2 m) would touch it; trees only the trunk. -> glb/solid_XX.glb, tiles.json SolidCol, inst/solid_off.json"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import glob,collections
SH=json.load(open(OUT+'solid_shapes.json')); J=json.load(open(OUT+'inst/index.json')); SZ=200.; rg=np.random.default_rng(1); H=200.; CE=15.
TREE={'Trees','YardTrees'}
def samples(q,wood):
    A=[]
    for s in q['s']:
        if not s['v'] or wood and any(w in s['mat'].lower() for w in('leaf','leaves','crown','frond','foli','flower')): continue
        v=np.array(s['v'],float); t=np.array(s['t'],int).reshape(-1,3); a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; k=np.minimum(np.ceil(ar/40).astype(int)+1,400); i=np.repeat(np.arange(len(t)),k); u=rg.random((len(i),2)); f=u.sum(1)>1; u[f]=1-u[f]; A.append(a[i]+(b-a)[i]*u[:,:1]+(c-a)[i]*u[:,1:]); A.append(v)
    return np.concatenate(A) if A else np.zeros((0,3))
def blocks(q,g,sc):
    """kind -> list of (x0,x1,y0,y1,z0,z1) in cm of the model; sc = usual size of the copies"""
    if g in TREE:
        P=samples(q,True); P=P if len(P) else samples(q,False); z=P[:,2]*sc; k=P[(z>30)&(z<150)]
        if len(k)<5: return [(-14/sc,14/sc,-14/sc,14/sc,0,H/sc)]
        m=np.median(k[:,:2],0); r=np.percentile(np.hypot(*(k[:,:2]-m).T),60)*sc; r=float(np.clip(r,9,55))/sc; return [(m[0]-r,m[0]+r,m[1]-r,m[1]+r,0.,H/sc)]
    P=samples(q,False); z=P[:,2]*sc; P=P[(z>18)&(z<175.)]
    if len(P)<3: return []
    C=CE/sc; o=np.floor(P[:,:2].min(0)/C)*C; ij=np.floor((P[:,:2]-o)/C).astype(int); n=ij.max(0)+1
    while n.max()>60: C*=2; o=np.floor(P[:,:2].min(0)/C)*C; ij=np.floor((P[:,:2]-o)/C).astype(int); n=ij.max(0)+1
    top=np.full(n,-1.); np.maximum.at(top,(ij[:,0],ij[:,1]),P[:,2]); occ=top>=0; R=[]
    while occ.any():      # biggest rectangle first
        best=(0,)
        for i0 in range(n[0]):
            row=np.ones(n[1],bool)
            for i1 in range(i0,n[0]):
                row=row&occ[i1]
                if not row.any(): break
                e=np.flatnonzero(np.diff(np.r_[0,row.astype(int),0])); s_,t_=e[::2],e[1::2]; w=(t_-s_)*(i1-i0+1); j=int(w.argmax())
                if w[j]>best[0]: best=(int(w[j]),i0,i1+1,int(s_[j]),int(t_[j]))
        _,a,b,c,d=best; R.append((a,b,c,d,float(top[a:b,c:d].max()))); occ[a:b,c:d]=False
        if len(R)>=14: 
            i=np.argwhere(occ)
            if len(i): R.append((i[:,0].min(),i[:,0].max()+1,i[:,1].min(),i[:,1].max()+1,float(top[occ].max())))
            break
    lo,hi=P[:,:2].min(0),P[:,:2].max(0)
    return [(max(o[0]+a*C,lo[0]),min(o[0]+b*C,hi[0]),max(o[1]+c*C,lo[1]),min(o[1]+d*C,hi[1]),0.,z_) for a,b,c,d,z_ in R]
def rot(q,v):
    u=q[:,None,:3]; w=q[:,None,3:]; t=2*np.cross(u,v); return v+w*t+np.cross(u,t)
F4=np.array([[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,6],[4,6,7]]); T=collections.defaultdict(list); off={}; stat={}
for g,L in J.items():
    for e in L:
        if not e.get('coll') or e['mesh'] not in SH or e['file'] in off: continue
        a=np.fromfile(OUT+f"inst/{e['file']}.bin",'<f4').reshape(e['n'],10+e['cd']).astype(float); sc=float(np.median(a[:,7:10])); B=blocks(SH[e['mesh']],g,sc); off[e['file']]=len(B); s=stat.setdefault(g,[0,0]); s[0]+=e['n']; s[1]+=e['n']*len(B)
        for x0,x1,y0,y1,z0,z1 in B:
            v=np.array([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],float); w=rot(a[:,3:7],v[None]*a[:,None,7:10])+a[:,None,:3]; w=w/100*np.array([1,-1,1]); k=((a[:,0]/100+6000)//SZ).astype(int)*1000+((-a[:,1]/100+6000)//SZ).astype(int)
            for t in np.unique(k): T[t].append(w[k==t])
say('kinds',len(off),{g:tuple(s) for g,s in stat.items()}); print('no block',[f for f,b in off.items() if not b][:20]); [os.remove(q) for q in glob.glob(OUT+'glb/solid_[0-9]*.glb')]; K=sorted(T); tri=0; names=[]
for b in range(0,len(K),400):
    G=GLB()
    for t in K[b:b+400]:
        w=np.concatenate(T[t]); n=len(w); P=w.reshape(-1,3).copy(); F=(np.arange(n)[:,None,None]*8+F4[None]).reshape(-1,3)[:,[0,2,1]]; tri+=len(F); m=f'SM_SolidCol_{t//1000:02d}_{t%1000:02d}'; names.append(m); G.add(m,[dict(mat='W_Metal',P=P,F=F,N=np.tile([0,0,1.],(len(P),1)),UV=[np.zeros((len(P),2))])])
    G.save(OUT+f'glb/solid_{b//400:02d}.glb')
j=json.load(open(OUT+'tiles.json')); j['SolidCol']=names; json.dump(j,open(OUT+'tiles.json','w')); json.dump(sorted(off),open(OUT+'inst/solid_off.json','w')); say('tiles',len(K),'triangles',tri,'ALLDONE')
