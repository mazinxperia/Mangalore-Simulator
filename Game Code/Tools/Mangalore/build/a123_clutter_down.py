"""Clutter in front of the shops that stood beside the hanging snack strips had taken their height (1.52 m above the floor). Whole stacks come down to the floor. Lists are changed once (first ones kept as *.bin.hang). args: <pylib>"""
import sys,os,shutil; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; from scipy.spatial import cKDTree
D=OUT+'inst/'; J=json.load(open(D+'index.json')); raw=lambda f:np.fromfile(D+f['file']+('.bin.hang' if os.path.exists(D+f['file']+'.bin.hang') else '.bin'),'<f4').reshape(-1,10+f.get('cd',0))
sn=np.concatenate([raw(f)[:,:3] for f in J['Details'] if 'Snacks' in f['mesh']])/100; fl=np.concatenate([raw(f)[:,:3] for f in J['Details'] if f['file'].startswith(('dt_Fridge','dt_Crates','dt_Stool','dt_Sacks','dt_Chair','dt_FruitCrate'))])/100; TS,TF=cKDTree(sn[:,:2]),cKDTree(fl[:,:2])
F=J['Clutter']; A=[raw(f) for f in F]; X=np.concatenate([a[:,:3] for a in A])/100; key=np.round(X[:,:2]*50).astype(np.int64); _,g=np.unique(key,axis=0,return_inverse=True); g=g.ravel(); base=np.full(g.max()+1,1e9); np.minimum.at(base,g,X[:,2]); bz=base[g]
d,i=TS.query(X[:,:2],k=6,distance_upper_bound=3.4); hit=np.isfinite(d)&(np.abs(np.where(np.isfinite(d),sn[np.minimum(i,len(sn)-1),2],1e9)-bz[:,None])<.03); up=hit.any(1); dz=np.full(len(X),1.52); d2,i2=TF.query(X[:,:2],k=4,distance_upper_bound=3.6); q=np.where(np.isfinite(d2),bz[:,None]-fl[np.minimum(i2,len(fl)-1),2],0.); ok=(q>1.36)&(q<1.70); j=ok.argmax(1); f_=ok.any(1); dz[f_]=q[np.arange(len(q)),j][f_]
o=0; n=0
for f,a in zip(F,A):
    m=up[o:o+len(a)]; p=D+f['file']+'.bin'
    if m.any():
        if not os.path.exists(p+'.hang'): shutil.copy(p,p+'.hang')
        a=a.copy(); a[m,2]-=(dz[o:o+len(a)][m]*100); a.astype('<f4').tofile(p); n+=int(m.sum())
    o+=len(f and A[F.index(f)])
print('pieces',len(X),'brought down',n,'by',np.percentile(dz[up],[5,50,95]).round(2))
