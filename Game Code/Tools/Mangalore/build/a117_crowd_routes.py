"""Footpath ways for the crowd that is always near the player (u118_crowd_near.py): thousands of short free stretches along the streets, sorted by 80 m cells. Uses the way finder of a105. -> crowd_routes.json. args: <pylib>"""
import sys,os,json; D_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); src=open(D_+'/a105_routes.py',encoding='utf-8').read(); src=src[:src.index("W=json.load(open(OUT+'people.json'))")]
src=src.replace("YardTrees=.35,Pumps=.6)","YardTrees=.35,Pumps=.6,StreetLife=.85,PeopleDry=.42,Animals=.6,Landmarks=3.,FlyLamps=.3,Shore=.5)"); exec(compile(src,'a105','exec'))
from scipy.ndimage import uniform_filter1d
AN={int(k):v['kind'] for k,v in json.load(open(OUT+'anchors.json')).items()}; SH=[]
for f in J['Houses']:
    if AN.get(int(f['mesh'][-3:])) in('shop','office','inst','flats'): a=np.fromfile(OUT+f"inst/{f['file']}.bin",'<f4').reshape(-1,10+f['cd']); SH.append(np.c_[a[:,0]/100,-a[:,1]/100])
TS=cKDTree(np.concatenate(SH)); C=q['c']; near=np.hypot(X,Y)<4850; busy=TS.query(np.c_[X,Y])[0]; st=np.arange(0,len(X),44)+rg.integers(0,16,len(np.arange(0,len(X),44))); st=st[st<len(X)]; st=st[near[st]&np.isin(C[st],[1,2,3,4,5,6,7])&~q['br'][st].astype(bool)]; pk=np.where(busy[st]<40,1.,np.where(busy[st]<110,.80,.45)); st=st[rg.random(len(st))<pk]; say('starts',len(st))
R=[]
for n_,j in enumerate(st):
    for s in((1,-1) if busy[j]<40 else (int(rg.choice([-1,1])),)):
        P=stretch(int(j),s,1,float(rg.choice([42,56,72])))
        if P is None: continue
        k=free(P)
        if k*1.2<15: continue
        P=P[:k]; keep=[0]
        for i in range(1,len(P)-1):
            a=P[i]-P[keep[-1]]; b=P[i+1]-P[i]; bend=abs(a[0]*b[1]-a[1]*b[0])/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9)
            if np.linalg.norm(a)>11 or bend>.10: keep.append(i)
        keep.append(len(P)-1); R.append(P[keep])
    if len(R)>=30000: break
say('ways',len(R),'length %.0f m'%np.mean([np.linalg.norm(np.diff(r,axis=0),axis=1).sum() for r in R]),'points',sum(map(len,R)))
A=np.concatenate(R); z=np.concatenate([(lambda a:RD.height(a[0],a[2],a[3],a[4],a[1],.018,A[i:i+20000,0],A[i:i+20000,1])+.16*(a[4].min(1)>0 if a[4].ndim>1 else a[4]>0))(RD.near(A[i:i+20000,0],A[i:i+20000,1],16)) for i in range(0,len(A),20000)])
G=128; CS=80.; own=np.repeat(np.arange(len(R)),[len(r) for r in R]); m=np.array([r[0] for r in R]); cell=((m[:,1]+E)//CS).astype(int).clip(0,G-1)*G+((m[:,0]+E)//CS).astype(int).clip(0,G-1); o=np.argsort(cell,kind='stable'); at=np.r_[0,np.cumsum([len(r) for r in R])]; pts=[]; fr=[0]
for i in o: pts+=[[round(float(A[k,0])*100),round(-float(A[k,1])*100),round(float(z[k])*100+90)] for k in range(at[i],at[i+1])]; fr.append(len(pts))
cf=np.searchsorted(cell[o],np.arange(G*G+1)).tolist(); json.dump(dict(G=G,cell=CS*100,off=E*100,pts=pts,frm=fr,cells=cf),open(OUT+'crowd_routes.json','w')); d=np.diff(cf); say('cells with ways',int((d>0).sum()),'most in one',int(d.max()),'ALLDONE')
