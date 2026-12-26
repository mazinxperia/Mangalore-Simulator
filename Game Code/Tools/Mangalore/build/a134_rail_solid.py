"""The railway tracks as a few hidden solid strips (one per 400 m square) instead of 19,967 single bodies: gravel, sleepers and both rails keep their real height, so walking over them feels the same. -> glb/rail_solid.glb, tiles.json RailCol. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import collections
J=json.load(open(OUT+'inst/index.json')); e=next(k for k in J['Rails'] if k['file']=='track2'); a=np.fromfile(OUT+'inst/track2.bin','<f4').reshape(-1,10+e['cd']).astype(float)
C=np.array([(-2.35,-.60),(-1.65,-.02),(-1.30,.07),(-.88,.08),(-.88,.24),(-.80,.24),(-.80,.08),(.80,.08),(.80,.24),(.88,.24),(.88,.08),(1.30,.07),(1.65,-.02),(2.35,-.60)])*100; n=len(C)      # across and up (cm), measured on SM_Track
v=np.concatenate([np.c_[C[:,0],np.full(n,-256.),C[:,1]],np.c_[C[:,0],np.full(n,256.),C[:,1]]]); F=np.array([q for i in range(n-1) for q in((i,i+1,n+i+1),(i,n+i+1,n+i))])
q,s,p=a[:,3:7],a[:,7:10],a[:,:3]; w=v[None]*s[:,None]; u=np.repeat(q[:,None,:3],len(v),1); t=2*np.cross(u,w); w=w+q[:,None,3:]*t+np.cross(u,t)+p[:,None]; w=w/100*np.array([1,-1,1]); key=((a[:,0]/100+5200)//400).astype(int)*1000+((-a[:,1]/100+5200)//400).astype(int); G=GLB(); names=[]; tri=0
# which way the faces look: up, else a trace from above goes through
A=w[0]; f=F[6]; up=np.cross(A[f[1]]-A[f[0]],A[f[2]]-A[f[0]])[2]>0; F=F if up else F[:,[0,2,1]]
for k in np.unique(key):
    m=w[key==k]; c=len(m); FF=(np.arange(c)[:,None,None]*len(v)+F[None]).reshape(-1,3); tri+=len(FF); nm=f'SM_RailCol_{k//1000:02d}_{k%1000:02d}'; names.append(nm); P=m.reshape(-1,3).copy(); G.add(nm,[dict(mat='W_Metal',P=P,F=FF,N=np.tile([0,0,1.],(len(P),1)),UV=[np.zeros((len(P),2))])])
G.save(OUT+'glb/rail_solid.glb'); j=json.load(open(OUT+'tiles.json')); j['RailCol']=names; j.pop('SolidCol',None); json.dump(j,open(OUT+'tiles.json','w')); say('strips',len(names),'triangles',tri,'up',bool(up),'ALLDONE')
