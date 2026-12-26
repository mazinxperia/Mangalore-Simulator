"""The end of the NorthernSky entrance road: cut exactly at the service road and sloped down to it like a driveway. -> glb/entrance.glb, entrance_old.json (names of the old pieces that go)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from scipy.spatial import cKDTree
src=open(__file__.replace('a26_entrance.py','a25_old_highway.py')).read(); a=src.index('def load(fn):'); b=src.index("NEW={"); exec(src[a:b],globals())
RD=Roads(); D=load(MOD+'Gate.glb'); JO=json.load(open(OUT+'drop_segs.json')); BIG=np.isin(RD.c,[RD.CL.index(q) for q in('tertiary',)])
k=BIG&(np.hypot(RD.x+236,RD.y-70)<60); X,Y,Z_,NX,NY,HW=[v[k] for v in(RD.x,RD.y,RD.z,RD.nx,RD.ny,RD.hw)]; T=cKDTree(np.stack([X,Y],1))
def side(x,y):      # distance from the edge of the service road (minus = on the asphalt) and the height of the asphalt
    d,i=T.query(np.stack([x,y],1)); t=(x-X[i])*NX[i]+(y-Y[i])*NY[i]; return np.abs(t)-HW[i],Z_[i]
def fine(P,N,U,F,m=.45):
    V=np.concatenate([P,N,U],1)[F]
    for _ in range(9):
        l=np.stack([np.linalg.norm(V[:,(q+1)%3,:3]-V[:,q,:3],axis=1) for q in range(3)],1); big=l.max(1)>m
        if not big.any(): break
        W=V[big]; q=l[big].argmax(1); r=np.arange(len(W)); A,B,C=W[r,q],W[r,(q+1)%3],W[r,(q+2)%3]; M=(A+B)/2; V=np.concatenate([V[~big],np.stack([A,M,C],1),np.stack([M,B,C],1)])
    return V
def clip(V,s,c):    # keep the part with s>c, new corners exactly on the line
    o=[V[(s>c).all(1)]]; 
    for n in(1,2):
        m=np.flatnonzero((s>c).sum(1)==n)
        if not len(m): continue
        W,sw=V[m],s[m]; h=sw>c; q=(h if n==1 else ~h).argmax(1); r=np.arange(len(m)); A,B,C=W[r,q],W[r,(q+1)%3],W[r,(q+2)%3]; a,b_,c_=sw[r,q],sw[r,(q+1)%3],sw[r,(q+2)%3]; P=A+(B-A)*((c-a)/(b_-a))[:,None]; Q=A+(C-A)*((c-a)/(c_-a))[:,None]
        o+=[np.stack([A,P,Q],1)] if n==1 else [np.stack([P,B,C],1),np.stack([P,C,Q],1)]
    return np.concatenate(o)
G=GLB(); old=[]; CUT={'Road_cream':-.55,'Centre_Line':1.2,'Footpath':.10,'Kerb_Left':.12,'Kerb_Right':.12}; J={}
for nm,pr in D.items():
    if 'Entrance_' not in nm: continue
    c=next((v for q,v in CUT.items() if q in nm),None)
    if c is None or min(p[1][:,0].min() for p in pr)>-226: continue
    old.append(nm)
    for m,P,N,U,F in pr:
        V=fine(P,N,U,F); s,zr=side(V[:,:,0].ravel(),V[:,:,1].ravel()); V=clip(V,s.reshape(-1,3),c); 
        if not len(V): continue
        s,zr=side(V[:,:,0].ravel(),V[:,:,1].ravel()); s=s.reshape(-1,3); zr=zr.reshape(-1,3); z=V[:,:,2]; low=np.abs(V[:,:,5])<.5     # low = side faces
        lift=.03*np.clip((6-s)/3,0,1); w=np.clip((s+.55)/1.15,0,1); w=w*w*(3-2*w); top=np.maximum(z+lift,zr+.20*np.clip((s+.2)/.5,0,1)); V[:,:,2]=np.where(s<8,(zr+.012)*(1-w)+top*w,z) if 'Road_cream' in nm else z+lift
        J.setdefault(m,[]).append(V)
for m,L in J.items():
    V=np.concatenate(L); P=V[:,:,:3].reshape(-1,3); F=np.arange(len(P)).reshape(-1,3); fn=np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-9)[:,None]; N=V[:,:,3:6].reshape(-1,3); up=np.abs(fn[:,2])>.5; N[np.repeat(up,3)]=np.repeat(fn[up]*np.sign(fn[up][:,2:3]),3,0); J[m]=dict(mat=m,P=P,F=F,N=N,UV=[V[:,:,6:8].reshape(-1,2)])
G.add('SM_Entrance_End',list(J.values())); print('bytes',G.save(OUT+'glb/entrance.glb')); json.dump(old,open(OUT+'entrance_old.json','w')); P=J['MI_Entrance_Pavers']['P']; s,zr=side(P[:,0],P[:,1]); e=np.abs(s+.55)<.02; print('old pieces',len(old),old[:4],'end over the road',(P[e,2]-zr[e]).min().round(3),(P[e,2]-zr[e]).max().round(3),'lowest side',s.min().round(2)); say('ALLDONE')
