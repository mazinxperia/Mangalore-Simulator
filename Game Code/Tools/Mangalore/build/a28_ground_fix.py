"""Small repair of the ground: everywhere the ground may not stand higher than the road that lies on it (this happened where the old ground of the first map was kept). args: <pylib> [write]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads
Z=np.load(OUT+'ground.npy'); CM=np.load(OUT+'compound.npy')>0; RD=Roads(bridges=False); JO=json.load(open(OUT+'drop_segs.json')) if os.path.exists(OUT+'drop_segs.json') else []; k=~np.isin(RD.seg,JO)
q=np.load(OUT+'road_samples.npz',allow_pickle=True)
r,c=np.nonzero(CM); print('cells of the old ground',len(r)); x,y=c*ST-E,E-r*ST; from scipy.spatial import cKDTree; T=cKDTree(np.stack([RD.x[k],RD.y[k]],1)); d,i=T.query(np.stack([x,y],1),distance_upper_bound=9.); m=np.isfinite(d); r,c,x,y=r[m],c[m],x[m],y[m]; i=np.flatnonzero(k)[i[m]]
t=(x-RD.x[i])*RD.nx[i]+(y-RD.y[i])*RD.ny[i]; de=np.abs(t)-RD.hw[i]; h=RD.z[i]; z=Z[r,c]; on=de<.9; print('cells near a new road',len(r),'on it',on.sum()); print('ground minus road there p5 p50 p95',np.percentile((z-h)[on],[5,50,95]).round(2))
# which roads lie in the old ground at all?
for s in np.unique(RD.seg[i[on]]): a=on&(RD.seg[i]==s); print('  road',s,RD.CL[RD.C[s]],'cells',a.sum(),'ground higher by p50',np.median((z-h)[a]).round(2),'at',x[a].mean().round(),y[a].mean().round())
if 'write' in sys.argv:
    big=np.isin(RD.C[RD.seg[i]],[RD.CL.index(v) for v in('tertiary','secondary','primary','trunk')]); w=np.clip((3.2-de)/2.3,0,1)*big; new=np.minimum(z,(h-.16)*w+z*(1-w)); print('lowered cells',(new<z-.01).sum(),'most',(z-new).max().round(2)); Z[r,c]=new; np.save(OUT+'ground.npy',Z)
