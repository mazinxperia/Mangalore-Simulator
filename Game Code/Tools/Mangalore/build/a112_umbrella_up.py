"""The free umbrella model stands tilted in its file: turned upright, the origin goes to the place where the hand holds it (11 cm above the lower end). glb/v2_umbrella_c.glb is written new; the first one is kept as v2_umbrella_c_tilted.glb.bak. args: <pylib>"""
import sys,os,shutil; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; import struct
f=OUT+'glb/v2_umbrella_c.glb'; k=f+'.tilted.bak'
if not os.path.exists(k): shutil.copy(f,k)
b=open(k,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); B=b[28+l:]; pr=[]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; r=np.frombuffer(B,t,a['count']*c,o).reshape(-1,c); return r/255. if t=='u1' else r
z=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1).astype(float)
for m in j['meshes']:
    name=m['name']
    for p in m['primitives']:
        A=p['attributes']; pr.append(dict(mat=j['materials'][p['material']]['name'],P=z(acc(A['POSITION'])),N=z(acc(A['NORMAL'])),F=acc(p['indices']).reshape(-1,3).astype(int),UV=[acc(A[q]).astype(float) for q in sorted(A) if q.startswith('TEXCOORD')],C=acc(A['COLOR_0']).astype(float) if 'COLOR_0' in A else None))
P=np.concatenate([q['P'] for q in pr]); T=np.concatenate([q['P'][q['F']] for q in pr]); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; c=T.mean(1); w=ar/ar.sum(); mu=(c*w[:,None]).sum(0); C_=((c-mu)*w[:,None]).T@(c-mu); e,V=np.linalg.eigh(C_); ax=V[:,0]; h=(P-mu)@ax; ax=ax*(1 if h.max()<-h.min() else -1)      # the long thin side (stick) points down
h=(P-mu)@ax; print('axis',ax.round(3),'along',h.min().round(3),h.max().round(3)); u=np.array([0,0,1.]); v=np.cross(ax,u); s=np.linalg.norm(v); co=ax@u; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); R=np.eye(3)+K+K@K*((1-co)/max(s*s,1e-9)); X=(P-mu)@R.T
st=X[(X[:,2]>X[:,2].min()+.18)&(X[:,2]<X[:,2].min()+.35)]; cx,cy=np.median(st[:,0]),np.median(st[:,1]); z0=X[:,2].min()+.11; G=GLB()
for q in pr: q['P']=(q['P']-mu)@R.T-[cx,cy,z0]; q['N']=q['N']@R.T
G.add(name,pr); G.save(f); X=np.concatenate([q['P'] for q in pr]); print(name,'low',X.min(0).round(2),'high',X.max(0).round(2),'stick at',st[:,:2].std(0).round(3))
