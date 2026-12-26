"""looks through all road models for surfaces that should be flat but stand up like spikes (bridge height and ground height mixed up). args: pylib [list]"""
import sys,json,struct,glob,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]; import numpy as np
from mlib import OUT
from concurrent.futures import ProcessPoolExecutor
FLAT=('Road_Tar','Road_Concrete','Road_Edge','Kerb','Footpath','Median_Soil','Kerb_Yellow')
def one(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); o=20+n+8; R=[]; M=[m.get('name') for m in J.get('materials',[])]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; k={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[a['type']]; return np.frombuffer(b,t,a['count']*k,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    for m in J['meshes']:
        for p in m['primitives']:
            mt=M[p['material']] if 'material' in p else '?'
            if mt not in FLAT: continue
            q=acc(p['attributes']['POSITION']); P=np.c_[q[:,0],-q[:,2],q[:,1]].astype(float); F=acc(p['indices']).reshape(-1,3).astype(int); T=P[F]; dz=np.ptp(T[:,:,2],1); h=np.maximum(np.ptp(T[:,:,0],1),np.ptp(T[:,:,1],1)); k=(dz>1.2)&(dz>.7*h)
            if k.any(): c=T[k].mean(1); R+= [(m['name'],mt,*c_.round(1).tolist(),round(float(d),1)) for c_,d in zip(c,dz[k])]
    return R
if __name__=='__main__':
    with ProcessPoolExecutor(6) as X: A=sum(X.map(one,sorted(glob.glob(OUT+'glb/roads_*.glb')+glob.glob(OUT+'glb/fly_*.glb'))),[])
    P=np.array([a[2:5] for a in A]) if A else np.zeros((0,3)); print('spiky triangles',len(A)); left=np.ones(len(A),bool); G=[]
    while left.any():
        i=np.flatnonzero(left)[0]; g={i}; q=[i]; left[i]=False
        while q: j=q.pop(); m=np.flatnonzero(left&(np.hypot(P[:,0]-P[j,0],P[:,1]-P[j,1])<60)); left[m]=False; g|=set(m); q+=m.tolist()
        G.append(sorted(g))
    for g in sorted(G,key=lambda g:-len(g)): c=P[g]; print(len(g),'triangles at',c.mean(0).round(0).tolist(),'spread',np.ptp(c[:,:2],0).round(0).tolist(),'highest step',max(A[i][5] for i in g),sorted({A[i][0] for i in g})[:3],sorted({A[i][1] for i in g}))
    json.dump([[*P[g].mean(0).round(1).tolist(),float(np.ptp(P[g][:,0])),float(np.ptp(P[g][:,1])),len(g)] for g in G],open(OUT+'spikes.json','w'))
