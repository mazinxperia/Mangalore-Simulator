"""The missing compound wall of NorthernSky City: north side (gate frame to the stream wall, plaza edge to the sheet fence) and south side (name wall to the west wall, outside the ramp). Grey concrete, pillars, top edge as in the user's photo 5; bushes in front. -> glb/home_wall.glb, group Home in inst/index.json. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.ndimage import map_coordinates; from scipy.spatial import cKDTree
G=np.load(OUT+'ground.npy',mmap_mode='r'); zg=lambda x,y: map_coordinates(G,[(E-np.atleast_1d(y))/ST,(np.atleast_1d(x)+E)/ST],order=1); rg=np.random.default_rng(3)
LINES=dict(End=[(125.7,-161.7),(68.6,-193.6)],North=[(-96.6,77.4),(-88,86.8),(-87.2,95),(-91.5,112.6),(-78,114.8),(-70,116.3),(-60,117.3),(-52,119.3),(-41,123),(-28.05,122)],South=[(-63.35,70.6),(-64.2,68.5),(-61.6,62),(-51.6,37),(-46.2,30.2),(-46.9,21),(-38.2,9),(-33.8,1.9)]); Q=[]; GR=np.array([.40,.39,.365])
def quad(P,n,u,h,c): Q.append((np.array(P,float),np.tile(n,(4,1)),np.array(u,float),np.array(h,float),np.tile(c,(4,1))))
def block(o,a,b,x0,x1,y0,y1,z0,z1,g,top,c,s0=0.):      # o = foot, a = along, b = outwards
    p=lambda x,y,z:(o[0]+a[0]*x+b[0]*y,o[1]+a[1]*x+b[1]*y,z); H=lambda z:(z-g,max(top-z,0.)); A,B=np.array([*a,0]),np.array([*b,0])
    for (q,n,u0,u1) in (((x0,y0,x1,y0),-B,s0+x0,s0+x1),((x1,y1,x0,y1),B,s0+x1,s0+x0),((x1,y0,x1,y1),A,y0,y1),((x0,y1,x0,y0),-A,y1,y0)): quad([p(q[0],q[1],z0),p(q[2],q[3],z0),p(q[2],q[3],z1),p(q[0],q[1],z1)],n,[(u0,z0-g),(u1,z0-g),(u1,z1-g),(u0,z1-g)],[H(z0),H(z0),H(z1),H(z1)],c)
    quad([p(x0,y0,z1),p(x1,y0,z1),p(x1,y1,z1),p(x0,y1,z1)],np.array([0,0,1.]),[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[H(z1)]*4,c)
bush=[]
for nm,L in LINES.items():
    s=0.
    for (p,q) in zip(np.array(L[:-1],float),np.array(L[1:],float)):
        l=np.hypot(*(q-p)); a=(q-p)/l; b=np.array([a[1],-a[0]]); n=max(1,round(l/3.)); d=l/n
        for i in range(n):
            o=p+a*d*i; w=o+np.outer([0,.5,1],a*d); g=float(zg(*w.T).max()); lo=float(zg(*w.T).min())-1.2; t=g+2.3; c=np.r_[GR*rg.uniform(.92,1.06),rg.uniform(.42,.6)]
            block(o,a,b,0,d,-.09,.09,lo,t,g,t+.08,c,s); block(o,a,b,-.05,d+.05,-.15,.15,t,t+.08,g,t+.08,np.r_[GR*1.05,.6]); block(o,a,b,-.17,.17,-.17,.17,lo,t+.16,g,t+.16,np.r_[GR*.97,.5]); s+=d
        if i==n-1 and (q==np.array(L[-1])).all(): block(q,a,b,-.17,.17,-.17,.17,lo,t+.16,g,t+.16,np.r_[GR*.97,.5])
        if nm=='North' and p[0]<-53 and p[1]>86:      # bushes on the side of the plaza
            for x in np.arange(.7,l-.4,1.15): e=p+a*x+b*rg.uniform(.65,.95); (abs(e[0]+74)>4.6 or e[1]<112) and bush.append((*e,float(zg(*e)[0])-.03,rg.uniform(0,6.28),rg.uniform(.62,1.0)))
P=np.concatenate([q[0] for q in Q]); m=len(Q); F=(np.arange(m)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); N=np.concatenate([q[1] for q in Q]); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=(fn*N[F[:,0]]).sum(1)<0; F[bad]=F[bad][:,[0,2,1]]
g=GLB(); g.add('SM_HomeWall',[dict(mat='W_Plaster',P=P,F=F,N=N,UV=[np.concatenate([q[2] for q in Q]),np.concatenate([q[3] for q in Q])],C=np.concatenate([q[4] for q in Q]))]); g.save(OUT+'glb/home_wall.glb')
J=json.load(open(OUT+'inst/index.json')); K={k['mesh']:k for k in J['Extras']}; J['Home']=[]; bush=np.array(bush); t=rg.integers(0,3,len(bush))
for i,mm in enumerate(('Free/bush_leafy_a','Free/bush_leafy_b','Free/bush_leafy_d')):
    k=K[mm]; r=bush[t==i]; cd=k['cd']; a=np.zeros((len(r),10+cd),'<f4'); a[:,0],a[:,1],a[:,2]=r[:,0]*100,-r[:,1]*100,r[:,2]*100; a[:,5],a[:,6]=np.sin(-r[:,3]/2),np.cos(-r[:,3]/2); a[:,7:10]=r[:,4:5]; cd and a.__setitem__((slice(None),slice(10,None)),np.fromfile(OUT+f"inst/{k['file']}.bin",'<f4').reshape(-1,10+cd)[:len(r),10:]); a.tofile(OUT+f'inst/home_bush_{i}.bin'); J['Home'].append(dict({x:y for x,y in k.items() if x not in('coll','n')},file=f'home_bush_{i}',n=len(r),coll=0))
s=json.dumps(J); open(OUT+'inst/index.json','w').write(s); say('wall triangles',len(F),'bushes',len(bush),'kinds',[(k['mesh'],k['n'],k.get('far')) for k in J['Home']],'ALLDONE')
