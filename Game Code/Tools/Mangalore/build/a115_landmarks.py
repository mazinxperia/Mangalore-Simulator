"""Temple towers of a114 at their places: big ones at Kadri, Kudroli and Mangaladevi, small ones at the other temples of the map; always on free ground, the entrance looks at the nearest road. -> inst/lm_*.bin, index group Landmarks. args: <pylib>"""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; from a9_instances import index,quat; from scipy.spatial import cKDTree
D=OUT+'inst/'; J=json.load(open(D+'index.json')); AN={int(k):v for k,v in json.load(open(OUT+'anchors.json')).items()}; rg=np.random.default_rng(115); rows=lambda f:np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f['cd'])
q=np.load(OUT+'road_samples.npz',allow_pickle=True); RX=np.stack([q['x'],q['y']],1); HW=q['hw']+np.maximum(q['fL'],q['fR']).clip(0,4); TR=cKDTree(RX); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); Z=np.load(OUT+'ground.npy',mmap_mode='r'); WM=np.load(OUT+'wall_pieces.npz')
gr=lambda x,y:np.asarray(Z[np.clip(((E-y)/ST).round().astype(int),0,8128),np.clip(((x+E)/ST).round().astype(int),0,8128)],float)
t=np.linspace(0,1,9)[:,None]; W=np.c_[(WM['px']+(WM['qx']-WM['px'])*t).ravel(),(WM['py']+(WM['qy']-WM['py'])*t).ravel()]; O=[np.c_[W,np.full(len(W),.25)]]
for g,r in dict(Trees=.8,YardTrees=.8,Poles=.4,Vehicles=1.6,People=.4,PeopleDry=.4,Life=1.2,StreetLife=.8,Gates=1.2,Animals=.6,Street=.7).items():
    for f in J.get(g,[]):
        if 'glass' in f['file'] or 'leaves' in f['file'].lower(): continue
        a=rows(f); O.append(np.c_[a[:,0]/100,-a[:,1]/100,np.full(len(a),r)])
O=np.concatenate(O); TO=cKDTree(O[:,:2]); T=[]
for f in J['Houses']:
    m=int(f['mesh'][-3:])
    if AN[m]['kind']!='temple': continue
    for r in rows(f): T.append((r[0]/100,-r[1]/100,r[2]/100,AN[m]['a']*r[7]*AN[m]['b']*r[8]))
T=np.array(T); SZ=dict(Gopuram=(11.5,10.5),Vimana=(10.6,10.7),Mandapam=(14.5,14.8)); used=[]; OUTL={k:[] for k in SZ}
def site(cx,cy,R,kind,s,back=0.):      # best free place: near the temple, entrance to the road
    a,b=SZ[kind][0]*s/2+.35,SZ[kind][1]*s/2+.35; rr=math.hypot(a,b); gx,gy=np.meshgrid(np.arange(-R,R+.1,1.),np.arange(-R,R+.1,1.)); k=np.hypot(gx,gy)<R; X,Y=cx+gx[k],cy+gy[k]; d,i=TR.query(np.c_[X,Y]); ok=(d>HW[i]+b+.5+back)&(d<HW[i]+b+26+back*2); X,Y,d,i=X[ok],Y[ok],d[ok],i[ok]; best=None
    for x,y,dd,ii in sorted(zip(X,Y,d,i),key=lambda v:math.hypot(v[0]-cx,v[1]-cy)*.7+v[2]*.6):
        w=math.atan2(RX[ii][1]-y,RX[ii][0]-x)+math.pi/2; c,s_=math.cos(w),math.sin(w); u,v=np.meshgrid(np.linspace(-a,a,9),np.linspace(-b,b,9)); xx,yy=(x+u*c-v*s_).ravel(),(y+u*s_+v*c).ravel()
        if BR[np.clip(((yy+E)*2).astype(int),0,BR.shape[0]-1),np.clip(((xx+E)*2).astype(int),0,BR.shape[1]-1)].any(): continue
        if any(math.hypot(x-p[0],y-p[1])<rr+p[2]+.5 for p in used): continue
        z=gr(xx,yy)
        if z.max()-z.min()>.9: continue
        n=TO.query_ball_point((x,y),rr+1.7); hit=False
        for e in n: dx,dy=O[e,0]-x,O[e,1]-y; lu,lv=dx*c+dy*s_,-dx*s_+dy*c; hit|=abs(lu)<a+O[e,2]-.3 and abs(lv)<b+O[e,2]-.3
        if hit: continue
        dr=TR.query(np.c_[xx,yy]);
        if (dr[0]<HW[dr[1]]+.3).any(): continue
        best=(x,y,float(z.min())-.04,w); break
    if best: used.append((best[0],best[1],rr))
    return best
def put(kind,b,s,style): OUTL[kind].append((*b,s,style,rg.random()))
for n,x,y,style in(('Kadri',-1430,2388,0.),('Mangaladevi',-2470,-1595,2.),('Kudroli',-4005,1378,1.)):
    o=[]
    for kind,S_ in(('Gopuram',(.78,.66,.56,.46,.38)),('Vimana',(.62,.52,.44,.36)),('Mandapam',(.56,.46,.38))):
        for s in S_:
            b=site(x,y,70,kind,s)
            if b: put(kind,b,s,style); o.append((kind,s,round(b[0]),round(b[1]),'%.0f m high'%(dict(Gopuram=24.2,Vimana=20.4,Mandapam=15.9)[kind]*s))); break
    print(n,o)
n=0
for x,y,z,a in sorted(T.tolist(),key=lambda v:-v[3]):
    if any(math.hypot(x-c,y-d)<130 for c,d in((-1430,2388),(-2470,-1595),(-4005,1378))) or math.hypot(x,y)>4950: continue
    big=a>230; kinds=('Gopuram','Vimana','Mandapam') if rg.random()<.86 else ('Vimana','Gopuram','Mandapam')
    for kind in kinds[:2]:
        done=False
        for s in((.44,.36,.30) if big else (.34,.28,.23)):
            b=site(x,y,26,kind,s)
            if b: put(kind,b,s,float(rg.choice([0,1,2,2,3]))); done=True; n+=1; break
        if done and rg.random()<(.6 if big else .8): break
L=[]
for k,v in OUTL.items():
    if not v: continue
    v=np.array(v); m=len(v); A=np.c_[v[:,0]*100,-v[:,1]*100,v[:,2]*100,quat(v[:,3]),v[:,4],v[:,4],v[:,4],v[:,5],v[:,6]].astype('<f4'); A.tofile(D+f'lm_{k}.bin'); L.append(dict(file='lm_'+k,mesh='Landmarks/SM_LM_'+k,n=m,cd=2,coll=1,shadow=1,df=1,far=2600))
index('Landmarks',L); print('small temples',len(T),'towers there',n,{k:len(v) for k,v in OUTL.items()})
