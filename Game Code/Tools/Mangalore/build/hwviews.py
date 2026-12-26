"""Camera places beside the old highway: standing on the nearest road, looking slantwise to it. args: pylib out n"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.spatial import cKDTree
src=open(__file__.replace('hwviews.py','a2_roads.py')).read().split('\n'); o=[i for i,l in enumerate(src) if l.startswith('OLD=')][0]; h=[i for i,l in enumerate(src) if l.startswith('HW=')][0]; exec('\n'.join(src[o:h+1]),globals())
q0=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:q0[k] for k in('x','y','z','nx','ny','hw','c','br','seg')}
P=HW[np.argsort(HW[:,1])]; ys=np.linspace(-2900,1900,int(sys.argv[3])); T=cKDTree(np.stack([q['x'],q['y']],1)); H=cKDTree(P[:,:2]); V=[]
for y in ys:
    c=P[np.abs(P[:,1]-y)<25]; 
    if not len(c): continue
    m=c[:,:2].mean(0); d,j=T.query(m,k=4000,distance_upper_bound=60); j=j[np.isfinite(d)]; hd,_=H.query(np.stack([q['x'][j],q['y'][j]],1)); g=(hd>4)&(hd<16)&~q['br'][j]&(q['hw'][j]>1.5)
    if not g.any(): print('none at',y); continue
    k=j[g][np.argmin(hd[g])]; tx,ty=q['ny'][k],-q['nx'][k]; dv=m-np.array([q['x'][k],q['y'][k]]); s=1 if k%2 else -1
    dd,hh=H.query([q['x'][k],q['y'][k]]); v=P[hh,:2]-np.array([q['x'][k],q['y'][k]]); v/=np.hypot(*v); t=np.array([tx,ty])*s*1.6+v; V.append('h%02d|%.1f,%.1f,g+1.8|%.1f,%.1f,g+2.2|85'%(len(V),q['x'][k],q['y'][k],q['x'][k]+t[0]*12,q['y'][k]+t[1]*12))
open(sys.argv[2],'w').write('\n'.join(V)); print(len(V)); print('\n'.join(V))
