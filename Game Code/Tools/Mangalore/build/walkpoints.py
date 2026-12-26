"""standing points on roads near a place, view along the road, spread out. args: x,y radius n seed mood -> lines for tour.py"""
import sys; sys.path[:0]=[r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\scripts\photos\work\pylib',r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity\Tools\Mangalore\build']
from mlib import *
q=np.load(OUT+'road_samples.npz',allow_pickle=True); print('#',q.files,{k:q[k].shape for k in q.files}) if '-k' in sys.argv else None
x0,y0=map(float,sys.argv[1].split(',')); r,n,seed=float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); moods=[int(v) for v in sys.argv[5].split(',')]; X,Y,Z=q['x'],q['y'],q['z']; rg=np.random.default_rng(seed)
BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); free=~BR[np.clip(((Y+E)*2).astype(int),0,BR.shape[0]-1),np.clip(((X+E)*2).astype(int),0,BR.shape[1]-1)]
I=np.flatnonzero((np.hypot(X-x0,Y-y0)<r)&~q['br'].astype(bool)&free); rg.shuffle(I); S=[]
from scipy.spatial import cKDTree; T=cKDTree(np.c_[X,Y])
for i in I:
    if all(np.hypot(X[i]-X[j],Y[i]-Y[j])>r*.36 for j,_ in S):
        near=[k for k in T.query_ball_point((X[i],Y[i]),14) if k!=i]
        if len(near)<3: continue
        d=np.c_[X[near]-X[i],Y[near]-Y[i]]; c=np.cov(d.T); w,v=np.linalg.eigh(c); a=v[:,1]; yaw=np.degrees(np.arctan2(a[1],a[0]))+rg.choice([0,180])+rg.uniform(-22,22); S.append((i,yaw))
    if len(S)==n: break
for k,(i,yaw) in enumerate(S): print(f'w{k:02d} | {X[i]:.1f},{Y[i]:.1f},{Z[i]+.1:.2f},{(yaw+180)%360-180:.0f},-4 | {moods[k%len(moods)]} | 11')
