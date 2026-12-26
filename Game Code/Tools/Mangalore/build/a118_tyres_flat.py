"""Old tyres and rims lie flat, one on the other (the free models stand on their edge; stacked like that they looked like an 8). Works once on inst/st2_tyre_*.bin and st2_wheel_rim_a.bin (first ones kept as *.standing.bak). args: <pylib>"""
import sys,os,shutil; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *
D=OUT+'inst/'; J=json.load(open(D+'index.json')); M=json.load(open(OUT+'free/models.json')); M=M['models'] if isinstance(M,dict) else M; SZ={m['name']:m['size'] for m in M}; rg=np.random.default_rng(118)
def mul(a,b): x1,y1,z1,w1=a.T; x2,y2,z2,w2=b.T; return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],1)
def rot(q,v): u=q[:,:3]; w=q[:,3:4]; t=2*np.cross(u,v); return v+w*t+np.cross(u,t)
for f in J['Street']:
    n=f['mesh'].split('/')[-1]
    if n not in('tyre_old','tyre_truck','wheel_rim_a','wood_planks_a'): continue      # boards lie on the ground too
    p=D+f['file']+'.bin'; k=p+'.standing.bak'
    if not os.path.exists(k): shutil.copy(p,k)
    A=np.fromfile(k,'<f4').reshape(-1,10+f['cd']).astype(float); d,t,_=SZ[n]; key=np.round(A[:,:2]/2).astype(int); _,g=np.unique(key,axis=0,return_inverse=True); g=g.ravel(); o=np.lexsort((A[:,2],g)); base=np.full(g.max()+1,1e18); np.minimum.at(base,g,A[:,2]); idx=np.zeros(len(A),int); last=-1; c=0
    for i in o:
        c=c+1 if g[i]==last else 0; last=g[i]; idx[i]=c
    s=A[:,7]; side=np.where(rg.random(len(A))<.5,1,-1); qx=np.c_[side*np.sin(np.pi/4),0*s,0*s,0*s+np.cos(np.pi/4)]; q=mul(A[:,3:7],qx); cen=rot(q,np.c_[0*s,0*s,SZ[n][2]/2*100*s]); want=np.c_[A[:,0]+rg.normal(0,2.2,len(A))*(idx>0),A[:,1]+rg.normal(0,2.2,len(A))*(idx>0),base[g]+t*100*(.5+idx*.96)*s-.5]; A[:,:3]=want-cen; A[:,3:7]=q; A.astype('<f4').tofile(p); print(n,len(A),'stacks up to',idx.max()+1)
