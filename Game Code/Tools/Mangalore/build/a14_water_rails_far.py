"""Water surfaces (river and sea, streams, ponds), railway track pieces, bridge piers, the land beyond the map, far tree crowns. -> glb/water.glb, glb/rails.glb, glb/far.glb, inst Rails, Piers, Far"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB; from a9_instances import save,index,quat,tilt; from roadfield import Roads; from a2_roads import base; from scipy.ndimage import map_coordinates; from PIL import Image
rg=np.random.default_rng(71); Z=np.load(OUT+'ground.npy'); w0=np.load(OUT+'water.npz'); WA={k:w0[k] for k in w0.files}; WL=float(WA['WL'])
def zat(x,y): r,c=((E-np.asarray(y,float))/ST).clip(0,N-1.01),((np.asarray(x,float)+E)/ST).clip(0,N-1.01); i,j=r.astype(int),c.astype(int); a,b=r-i,c-j; return (Z[i,j]*(1-b)+Z[i,j+1]*b)*(1-a)+(Z[i+1,j]*(1-b)+Z[i+1,j+1]*b)*a
G=GLB()
def grid(x0,x1,y0,y1,n,m,z): X,Y=np.meshgrid(np.linspace(x0,x1,n+1),np.linspace(y0,y1,m+1)); P=np.stack([X.ravel(),Y.ravel(),np.full(X.size,z)],1); i=np.arange(n)+np.arange(m)[:,None]*(n+1); i=i.ravel(); F=np.concatenate([np.stack([i,i+1,i+n+2],1),np.stack([i,i+n+2,i+n+1],1)]); return P,F
P,F=grid(-9000,7000,-9000,9000,64,72,WL); G.add('SM_Water_River',[dict(mat='Water_River',P=P,F=F,UV=[P[:,:2]])]); P,F=grid(-90000,-9000,-70000,70000,16,24,WL); G.add('SM_Water_Sea',[dict(mat='Water_River',P=P,F=F,UV=[P[:,:2]])])
Ps=[];Fs=[];o=0
for k,w,a,b in zip(WA['kind'],WA['w'],WA['off'][:-1],WA['off'][1:]):
    p=WA['p'][a:b]
    if k=='pond':                                                                  # fan is fine: small and nearly round
        c=p[:,:2].mean(0); q=c+(p[:,:2]-c)*1.03; n=len(q); V=np.concatenate([[[*c,p[0,2]]],np.concatenate([q,p[:,2:]],1)]); ar=((q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum()); f=np.array([(0,1+i,1+(i+1)%n) for i in range(n)]); f=f if ar>0 else f[:,::-1]
    else:
        t=np.gradient(p[:,:2],axis=0); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1); hw=w/2+.55; V=np.concatenate([np.concatenate([p[:,:2]+nn*hw,p[:,2:]],1),np.concatenate([p[:,:2]-nn*hw,p[:,2:]],1)]); n=len(p); i=np.arange(n-1); f=np.concatenate([np.stack([i,i+n,i+n+1],1),np.stack([i,i+n+1,i+1],1)])
    Ps.append(V); Fs.append(f+o); o+=len(V)
P=np.concatenate(Ps); F=np.concatenate(Fs); G.add('SM_Water_Streams',[dict(mat='Water_Stream',P=P,F=F,N=np.tile([0,0,1.],(len(P),1)),UV=[P[:,:2]])]); G.save(OUT+'glb/water.glb'); say('water',len(P))
# ---------------------------------------------------------------- railway: 5 m pieces
from street_shapes import rails_glb                                              # track with real rails and clips, pier, deck, mast
rails_glb(OUT+'glb/rails.glb')
RL=Roads(rails=True,step=5.0); k=(abs(RL.x)<E-4)&(abs(RL.y)<E-4); x,y,z,sl,br,sg,ln=[v[k] for v in(RL.x,RL.y,RL.z,RL.slope,RL.br,RL.seg,RL.half*2)]; yaw=np.arctan2(RL.ty[k],RL.tx[k])-math.pi/2; q=tilt(yaw,sl*np.cos(yaw+math.pi/2),sl*np.sin(yaw+math.pi/2)); one=np.ones(len(x)); LC=Roads(bridges=False,step=2.0); dd_,ii_=LC.T.query(np.stack([x,y],1),k=6); dz_=np.abs(LC.z[ii_]-z[:,None]); dc=np.where((dz_<1.6),dd_-LC.hw[ii_],99.).min(1); zc_=np.where(dc<1.8,-.235,np.where(dc<16,-.235+(.42+.235)*np.clip((dc-1.8)/14.2,0,1),.42)); zc_=np.where(br,.42,zc_); print('level crossings',int((dc<1.8).sum())); L=[save('track','Props/SM_Track',x,y,z+zc_,q,np.stack([one,ln/5.,one],1),coll=1,shadow=1,far=1500)]; obr=(x>-1362)&(x<-1262)&(y<-2275)&(y>-3065); b=np.flatnonzero(br&~obr); L.append(save('rail_deck','Props/SM_Rail_Deck',x[b],y[b],z[b]+.40,q[b],np.stack([one[b],ln[b]/5.,one[b]],1),coll=1,shadow=1,df=1)); m=np.flatnonzero((np.arange(len(x))%11==0)&~br); L.append(save('mast','Props/SM_Mast',x[m],y[m],z[m]+.4,quat(yaw[m]),1.,coll=1,shadow=1,far=900)); index('Rails',L); say('track pieces',len(x))
RD=Roads(step=22.); k=np.flatnonzero(RD.br&(abs(RD.x)<E-9)&(abs(RD.y)<E-9)); g=np.maximum(zat(RD.x[k],RD.y[k]),WL-6); h=RD.z[k]-g; s=h>4.2; k=k[s]; DRr=Roads(rails=True,bridges=False); dd,_=DRr.T.query(np.stack([RD.x[k],RD.y[k]],1)); LR=Roads(bridges=False); d2,i2=LR.T.query(np.stack([RD.x[k],RD.y[k]],1)); low=RD.z[k]-LR.z[i2]>3.; ok=(dd>4.5)&~((d2<LR.hw[i2]+1.)&low); k=k[ok]; yw=np.arctan2(RD.ty[k],RD.tx[k])-math.pi/2; index('Piers',[save('pier','Props/SM_Pier',RD.x[k],RD.y[k],RD.z[k],quat(yw),np.stack([np.maximum(RD.hw[k]/2.2,1.),one[:len(k)]*0+1,one[:len(k)]*0+1],1),coll=1,shadow=1,df=1)]); say('piers',len(k))
k=np.flatnonzero(br&~obr); p=k[::4]; gz=np.maximum(zat(x[p],y[p]),WL-6); p=p[(z[p]-gz)>4.]; J=json.load(open(OUT+'inst/index.json')); J['Piers'].append(save('pier_rail','Props/SM_Pier',x[p],y[p],z[p]+.4,quat(yaw[p]),np.stack([one[p]*1.1,one[p],one[p]],1),coll=1,shadow=1)); json.dump(J,open(OUT+'inst/index.json','w'),indent=0)
# ---------------------------------------------------------------- land beyond the map and far crowns
og,om,of=__import__('mlib').old_ground(); G=GLB(); R=[5078,5150,5300,5600,6000,6600,7400,8600,10500,13500,18000,26000,38000,52000,65000]; n=360
def sq(t): 
    t=t*4; s=np.floor(t).astype(int)%4; f=(t%1)*2-1; return np.where(s==0,f,np.where(s==1,1,np.where(s==2,-f,-1))),np.where(s==0,-1,np.where(s==1,f,np.where(s==2,1,-f)))
ux,uy=sq(np.arange(n)/n); V=[]
for r in R:
    x,y=ux*r,uy*r; z=np.where(np.maximum(abs(x),abs(y))<6900,om.at(np.clip(x,-6990,6990),np.clip(y,-6990,6990)),of.at(np.clip(x,-65900,65900),np.clip(y,-65900,65900))); 
    if r<5200: z=zat(x.clip(-5078,5078),y.clip(-5078,5078))-.4
    elif r<6900: w=min(1,(r-5150)/800); z=(z-1.6)
    z=np.where(z<-13.2,WL-3.,z); V.append(np.stack([x,y,z],1))
V=np.concatenate(V); F=[]
for a in range(len(R)-1): i=np.arange(n); j=(i+1)%n; F+=[np.stack([a*n+i,(a+1)*n+i,(a+1)*n+j],1),np.stack([a*n+i,(a+1)*n+j,a*n+j],1)]
F=np.concatenate(F); a,b,c=V[F[0]]; F=F if np.cross(b-a,c-a)[2]>0 else F[:,::-1]; G.add('SM_Far_Land',[dict(mat='Far_Land',P=V,F=F,UV=[V[:,:2]])])
for t in range(4):                                                               # crowns: lumpy clumps, unit size 11 m wide, 1 m high steps
    m=MB(90+t); r=m.r
    for q_ in range(int(r.integers(4,7))):
        a=r.uniform(0,6.28); d=r.uniform(0,3.6); cx,cy=d*math.cos(a),d*math.sin(a); rr=r.uniform(2.,3.4); cz=r.uniform(.52,.74); nu,nv=9,5; U,Vv=np.meshgrid(np.linspace(0,2*np.pi,nu+1),np.linspace(-.35*np.pi,.5*np.pi,nv+1)); jt=1+r.normal(0,.13,U.shape); jt[:,-1]=jt[:,0]; X=cx+rr*np.cos(Vv)*np.cos(U)*jt; Y=cy+rr*np.cos(Vv)*np.sin(U)*jt; H=cz+.30*np.sin(Vv)*jt; W_=np.stack([X,Y,H],-1).reshape(-1,3); i=(np.arange(nu)+np.arange(nv)[:,None]*(nu+1)).ravel(); f=np.concatenate([np.stack([i,i+1,i+nu+2],1),np.stack([i,i+nu+2,i+nu+1],1)]); m.add('Far_Leaf',W_,f,W_[:,:2],None,[float(r.random()),0,0,1])
    G.add(f'SM_Crown_{t}',m.merged())
G.save(OUT+'glb/far.glb'); f0=np.load(OUT+'far_crowns.npz'); x,y,z,h,w=[f0[k] for k in('x','y','z','h','w')]; t=rg.integers(4,size=len(x)); s=np.clip(w,.45,1.)*rg.uniform(.9,1.25,len(x)); index('Far',[save(f'crown_{i}',f'Far/SM_Crown_{i}',x[t==i],y[t==i],z[t==i]-.3,quat(rg.uniform(0,6.28,(t==i).sum())),np.stack([s,s,np.clip(h,3.5,30)*1.02],1)[t==i],np.stack([x*100,-y*100],1)[t==i].astype(np.float32),coll=0,shadow=0,wind=520) for i in range(4)]); say('ALLDONE')
