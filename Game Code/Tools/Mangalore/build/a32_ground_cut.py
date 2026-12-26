"""Ground that stands clearly higher than a road lying on it goes down to the road (narrow cuts under the railway). args: <pylib> [write]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.spatial import cKDTree
Z=np.load(OUT+'ground.npy'); CM=np.load(OUT+'compound.npy',mmap_mode='r'); DR=np.load(OUT+'droad.npy',mmap_mode='r'); q0=np.load(OUT+'road_samples.npz',allow_pickle=True); x,y,z,nx,ny,hw,seg,br=[q0[k] for k in('x','y','z','nx','ny','hw','seg','br')]; k=np.flatnonzero(~br&(seg!=7591)&(np.hypot(x,y)<5050)); T=cKDTree(np.stack([x[k],y[k]],1))
r,c=np.nonzero(np.asarray(DR)<1.6); X,Y=c*ST-E,E-r*ST; d,i=T.query(np.stack([X,Y],1),distance_upper_bound=12.,workers=-1); m=np.isfinite(d); r,c,X,Y=r[m],c[m],X[m],Y[m]; j=k[i[m]]; t=np.abs((X-x[j])*nx[j]+(Y-y[j])*ny[j]); de=t-hw[j]; g=Z[r,c]; h=z[j]; cm=np.asarray(CM[r,c])>0; bad=(de<1.35)&(g>h+.35)&~cm
print('cells near roads',len(r),'too high',bad.sum()); G=[]
for u in np.flatnonzero(bad):
    for a in G:
        if abs(X[u]-a[0])<40 and abs(Y[u]-a[1])<40: a[2]+=1; a[3]=max(a[3],g[u]-h[u]); break
    else: G.append([X[u],Y[u],1,g[u]-h[u]])
G.sort(key=lambda a:-a[2]); print('places',len(G),[(round(float(a[0])),round(float(a[1])),a[2],round(float(a[3]),1)) for a in G[:16]])
for px,py in((1805,246),(-1348,-1981),(-1102,-1294),(3248,1154)): R_=int(round((E-py)/ST)); C_=int(round((px+E)/ST)); print((px,py),Z[R_,C_-5:C_+6].round(1).tolist())
if 'write' in sys.argv: Z[r[bad],c[bad]]=(h-.16)[bad]; np.save(OUT+'ground.npy',Z); print('written')
