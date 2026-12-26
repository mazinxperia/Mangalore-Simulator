"""The handmade highway of the first map (flyover, circle, river bridges), as its own copy for Mangalore: all walls look outwards, walls reach into the new ground. -> glb/oldhw.glb"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.spatial import cKDTree; import re
def load(fn):
    f=open(fn,'rb'); f.read(12); n,_=struct.unpack('<II',f.read(8)); j=json.loads(f.read(n)); n,_=struct.unpack('<II',f.read(8)); b=f.read(n)
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(b,CT[a['componentType']],a['count']*k,o).reshape(-1,k)
    T=lambda A:np.stack([A[:,0],-A[:,2],A[:,1]],1).astype(float)
    return {m['name']:[(j['materials'][p['material']]['name'],T(acc(p['attributes']['POSITION'])),T(acc(p['attributes']['NORMAL'])),acc(p['attributes']['TEXCOORD_0']).astype(float),acc(p['indices']).reshape(-1,3).astype(np.int64)) for p in m['primitives']] for m in j['meshes']}
NEW={'MI_Road_Highway':'Road_Highway','MI_Flyover_Purple_Paint':'Fly_Paint','MI_Flyover_Purple_Wall':'Fly_Paint','MI_Embankment_Grass':'Median_Soil','MI_Old_Concrete':'Bridge_Concrete','MI_Concrete_Plain':'Bridge_Concrete'}
FL=re.compile(r'(_Wall_|Parapet_.*(inside|outside)|Barrier_.*(inside|outside)|Crash_Barrier|Grass_Bank|Bridge_Side|Overbridge_Side)'); Z=np.load(OUT+'ground.npy',mmap_mode='r')
def gr(x,y): return np.asarray(Z[np.clip(((E-y)/ST).round().astype(int),0,Z.shape[0]-1),np.clip(((x+E)/ST).round().astype(int),0,Z.shape[1]-1)],float)
# the underpass beside the entrance of NorthernSky (open map: the highway is a bridge there for 22 m): banks and walls are cut out, abutments, beams and lamps are new
UC=np.array([-262.9,108.4]); UU=np.array([-.149,.9888]); UV_=np.array([.9888,.149]); UL=11.; bE,bW,tE,tW,zD=9.95,-10.6,15.4,-16.,3.80
def clip(V,s,c):
    o=[V[(s>c).all(1)]]
    for k in(1,2):
        m=np.flatnonzero((s>c).sum(1)==k)
        if not len(m): continue
        W,sw=V[m],s[m]; h=sw>c; q=(h if k==1 else ~h).argmax(1); r=np.arange(len(m)); A,B,C=W[r,q],W[r,(q+1)%3],W[r,(q+2)%3]; a,b_,c_=sw[r,q],sw[r,(q+1)%3],sw[r,(q+2)%3]; P=A+(B-A)*((c-a)/(b_-a))[:,None]; Q=A+(C-A)*((c-a)/(c_-a))[:,None]; o+=[np.stack([A,P,Q],1)] if k==1 else [np.stack([P,B,C],1),np.stack([P,C,Q],1)]
    return np.concatenate(o)
def opened(P,N,U,F):
    V=np.concatenate([P,N,U],1)[F]; a=((V[:,:,:2]-UC)@UU); near=np.abs(((V[:,:,:2]-UC)@UV_)).min(1)<40; far=V[~near]; V,a=V[near],a[near]; V=np.concatenate([far,clip(V,a,UL),clip(V,-a,UL)]); k=len(V); return V[:,:,:3].reshape(-1,3),V[:,:,3:6].reshape(-1,3),V[:,:,6:8].reshape(-1,2),np.arange(3*k).reshape(-1,3)
def underpass():
    w=lambda a,b,z:np.array([*(UC+UU*a+UV_*b),z]); Q=[]; L=[]
    def quad(A,B,C,D_,to,mat=Q):      # looks towards the direction 'to'
        f=np.cross(B-A,C-A); mat.append((A,B,C,D_) if f@to>0 else (A,D_,C,B))
    u3=np.array([*UU,0.]); v3=np.array([*UV_,0.]); up=np.array([0,0,1.])
    for sg in(-1,1):
        a=sg*UL; prof=[(tW,-1.05),(bW,zD),(bE,zD),(tE,-1.15)]
        for (b0,z0),(b1,z1) in zip(prof,prof[1:]):
            for t in np.arange(0,1,.25): p0,p1=t,t+.25; quad(w(a,b0+(b1-b0)*p0,-3.3),w(a,b0+(b1-b0)*p1,-3.3),w(a,b0+(b1-b0)*p1,z0+(z1-z0)*p1),w(a,b0+(b1-b0)*p0,z0+(z1-z0)*p0),-sg*u3)
    zs=zD-.55
    for a0 in np.arange(-UL,UL-.1,5.5): quad(w(a0,bW,zs),w(a0+5.5,bW,zs),w(a0+5.5,bE,zs),w(a0,bE,zs),-up); quad(w(a0,bE,zs),w(a0+5.5,bE,zs),w(a0+5.5,bE,zD+.02),w(a0,bE,zD+.02),v3); quad(w(a0,bW,zs),w(a0+5.5,bW,zs),w(a0+5.5,bW,zD+.02),w(a0,bW,zD+.02),-v3)
    for i in range(8):      # beams
        b=bW+.75+i*(bE-bW-1.5)/7; z1=zs-1.15
        for sd in(-1,1): quad(w(-UL,b+sd*.28,z1),w(UL,b+sd*.28,z1),w(UL,b+sd*.28,zs),w(-UL,b+sd*.28,zs),sd*v3)
        quad(w(-UL,b-.28,z1),w(UL,b-.28,z1),w(UL,b+.28,z1),w(-UL,b+.28,z1),-up)
    for a in(-6.,6.):
        for b in(-7.3,-.3,6.7):
            z=zs-.02; quad(w(a-.6,b-.12,z-.08),w(a+.6,b-.12,z-.08),w(a+.6,b+.12,z-.08),w(a-.6,b+.12,z-.08),-up,L)
    o=[]
    for q,mat in((Q,'Bridge_Concrete'),(L,'P_Light')):
        X=np.array(q).reshape(-1,3); F=np.concatenate([np.array([(0,1,2),(0,2,3)])+4*i for i in range(len(q))]); nn=np.repeat(np.array([(lambda f:f/np.linalg.norm(f))(np.cross(k[1]-k[0],k[2]-k[0])) for k in q]),4,0); a_=(X[:,:2]-UC)@UU; b_=(X[:,:2]-UC)@UV_; fl=np.abs(nn[:,2])>.5; along=np.abs(nn[:,:2]@UU)>.7; uv=np.where(fl[:,None],np.stack([a_,b_],1),np.stack([np.where(along,b_,a_),X[:,2]],1)); o.append(dict(mat=mat,P=X,F=F,N=nn,UV=[uv,np.full((len(X),2),4.)],C=np.tile([.5,0.,0.,.4],(len(X),1))))
    return o
def under(P,F,dn=.95):      # what hangs in the air gets a bottom and closed edges
    q=P[F]; c=q.mean(1); f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); up=f[:,2]>.7*np.linalg.norm(f,axis=1); k=up&(c[:,2]-gr(c[:,0],c[:,1])>1.6); q=q[k]
    if not len(q): return None
    d=np.array([0,0,dn]); T=[q[:,::-1]-d]; key=np.round(q.reshape(-1,3)*100).astype(np.int64); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1,3); E_=np.concatenate([iv[:,[0,1]],iv[:,[1,2]],iv[:,[2,0]]]); X=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]); S_=np.sort(E_,1); _,a,ct=np.unique(S_,axis=0,return_inverse=True,return_counts=True); X=X[ct[a.ravel()]==1]; A,B=X[:,0],X[:,1]; T+=[np.stack([A,A-d,B-d],1),np.stack([A,B-d,B],1)]; V=np.concatenate(T).reshape(-1,3); t=V.reshape(-1,3,3); nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]; N=np.repeat(nn,3,0); uv=np.where(abs(N[:,2:])>.5,V[:,:2],np.stack([V[:,0]+V[:,1],V[:,2]],1)); return dict(mat='Bridge_Concrete',P=V,F=np.arange(len(V)).reshape(-1,3),N=N,UV=[uv,np.full((len(V),2),4.)],C=np.tile([.5,0.,0.,.4],(len(V),1)))
OUTW=dict(Striped_Parapet=.025,Bridge_Barrier=.025,Flyover_Side_Wall=.012)      # walls that lay exactly on each other (blinking): one of the two goes out a little
D=load(MOD+'City_Highway.glb'); G=GLB(); n=low=0
for nm,pr in D.items():
    if nm.startswith(('SM_Rails','SM_Track_Bed','SM_Warli_Circle','SM_Mahaveera')): continue
    L=[]
    for m,P,N,U,F in pr:
        P,N,F=P.copy(),N.copy(),F.copy()
        if FL.search(nm): F=F[:,::-1]; N=-N
        if re.search(r'(Bank_Wall|_Side_Wall_)',nm):      # foot of the wall goes 0.5 m into the new ground
            foot=np.zeros(len(P),bool); a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]
            T=cKDTree(P[:,:2]); 
            for i,nb in enumerate(T.query_ball_point(P[:,:2],.25)): foot[i]=P[i,2]<P[nb,2].max()-.02 or len(nb)==1
            g=gr(P[:,0],P[:,1])-.5; d=foot&(P[:,2]>g); low+=int(d.sum()); U=U.copy(); U[d,1]-=(P[d,2]-g[d]); P[d,2]=g[d]
        if nm in('SM_NH66_Bank_Wall_East_North_part_S1','SM_NH66_Bank_Wall_West_North_part_S1','SM_NH66_Grass_Bank_East_North_part_S1','SM_NH66_Grass_Bank_West_North_part_S1'): k0=len(F); P,N,U,F=opened(P,N,U,F); print('cut open',nm,k0,'->',len(F))
        for w_,o_ in OUTW.items():
            if w_ in nm and ('outside' in nm or w_=='Flyover_Side_Wall'): P=P+N*np.array([1,1,0.])*o_; break
        q=dict(mat=NEW.get(m,m),P=P,F=F,N=N,UV=[U])
        if q['mat']=='Bridge_Concrete': q['UV'].append(np.full((len(P),2),4.)); q['C']=np.tile([.5,0.,0.,.4],(len(P),1))
        L.append(q); n+=len(F)
    if re.search(r'NH66_(Deck|East_Side|West_Side|Median)',nm): L+=[u for u in(under(z['P'],z['F']) for z in list(L)) if u]
    G.add(nm.replace('SM_','SM_HW_'),L)
G.add('SM_HW_Underpass',underpass())
# are the texture sizes in metres?
for k in('SM_NH66_Bank_Wall_East_South_part_S','SM_NH66_Deck_S0','SM_NH66_East_Side_to_Kerala_S0','SM_Flyover_Side_Wall_East_South_part_S'):
    m,P,N,U,F=D[k][0]; a,b=P[F[:,0]],P[F[:,1]]; l=np.linalg.norm(b-a,axis=1); u=np.linalg.norm(U[F[:,1]]-U[F[:,0]],axis=1); print(k,'texture per metre',np.median(u/np.maximum(l,1e-6)).round(3),'uv range',U.min(0).round(1),U.max(0).round(1))
print('bytes',G.save(OUT+'glb/oldhw.glb')); say('triangles',n,'foot points lowered',low,'meshes',len(G.j['meshes']),[m['name'] for m in G.j['materials']],'ALLDONE')
