"""Electric poles, wires with sag, service lines to the houses, street lamps, transformers. -> glb/poles.glb, glb/wires_XX.glb, inst Poles, poles.npz"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB; from a9_instances import save,index,quat; from roadfield import Roads; from scipy.ndimage import map_coordinates; from scipy.spatial import cKDTree; import glob,os
rg=np.random.default_rng(51); q=np.load(OUT+'road_samples.npz',allow_pickle=True); X,Y,NX,NY,HW,C,SG,S_,BRI,OPP,fL,fR=[q[k] for k in('x','y','nx','ny','hw','c','seg','s','br','opp','fL','fR')]; Z=np.load(OUT+'ground.npy'); DR=np.load(OUT+'droad.npy').astype(np.float32); CM=np.load(OUT+'compound.npy'); WETM=np.unpackbits(np.load(OUT+'wetmask.npy'),count=N*N).reshape(N,N).astype(bool); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool)
zat=lambda x,y:map_coordinates(Z,[(E-y)/ST,(x+E)/ST],order=1,mode='nearest'); ij=lambda x,y:(((E-y)/ST).round().astype(int).clip(0,N-1),((x+E)/ST).round().astype(int).clip(0,N-1)); bld=lambda x,y:BR[((y+E)*2).astype(int).clip(0,20319),((x+E)*2).astype(int).clip(0,20319)]
inb=(abs(X)<E-15)&(abs(Y)<E-15); RD=Roads(); PT=json.load(open(OUT+'potholes_shape.json')) if False else None
def free(x,y): i,j=ij(x,y); return ~bld(x,y)&~CM[i,j]&~WETM[i,j]&(RD.near(x,y,6,16.)[4].min(1)>.12)
nseg=int(SG.max())+1; st=np.concatenate([[0],np.flatnonzero(np.diff(SG))+1]); Ls=np.diff(np.concatenate([st,[len(SG)]])); step=rg.uniform(30,38,nseg); side=np.where(rg.random(nseg)<.5,1,-1); I=[]
for a,l in zip(st,Ls):
    g=SG[a]
    if C[a] in(10,11,12,13,14) or l<16: continue
    I.append(np.arange(a+int(rg.uniform(3,min(l*.5,18))),a+l-2,int(step[g])))
I=np.concatenate(I); I=I[inb[I]&~BRI[I]]; sd=side[SG[I]]; px,py=np.zeros(len(I)),np.zeros(len(I)); ok=np.zeros(len(I),bool)
for sg_,ds in((1,0),(1,4),(1,-4),(-1,0),(-1,4),(1,8)):
    m=np.flatnonzero(~ok)
    if not len(m): break
    J=np.clip(I[m]+ds,0,len(X)-1); J=np.where(SG[J]==SG[I[m]],J,I[m]); s=sd[m]*sg_; o=HW[J]+.42; x,y=X[J]+s*NX[J]*o,Y[J]+s*NY[J]*o; f=free(x,y); px[m[f]],py[m[f]]=x[f],y[f]; ok[m[f]]=True; I[m[f]]=J[f]
I,px,py=I[ok],px[ok],py[ok]; T=cKDTree(np.stack([px,py],1)); dro=np.zeros(len(I),bool)
for a,b in sorted(T.query_pairs(13.)): 
    if not dro[a] and not dro[b]: dro[b if C[I[b]]>=C[I[a]] else a]=True
I,px,py=I[~dro],px[~dro],py[~dro]; n=len(I); c=C[I]; tx,ty=NY[I],-NX[I]; yaw=np.arctan2(ty,tx)-math.pi/2; pz=zat(px,py); main=np.isin(c,[0,1,2,3]); u=rg.random(n); typ=np.where(main,np.where(u<.45,1,np.where(u<.75,2,0)),np.where(u<.62,0,np.where(u<.80,3,2))); say('poles',n)
# ---------------------------------------------------------------- shapes
from street_shapes import LT,HT,poles_glb                                        # poles, lamps, transformer with all their iron
CB=[(-.13,6.2),(-.12,5.85),(.14,5.6)]; poles_glb(OUT+'glb/poles.glb')
lm=(rg.random(n)<np.where(main,.35,.42)).astype(int); L=[save(f'pole_{k}_{l}',f'Props/SM_Pole_{k}_{l}',px[w],py[w],pz[w],quat(yaw[w]+np.where(sd_[w]<0,math.pi,0)),1.,coll=1,shadow=1,far=420) for sd_ in[np.sign((px-X[I])*NX[I]+(py-Y[I])*NY[I])] for k in range(4) for l in(0,1) for w in[np.flatnonzero((typ==k)&(lm==l))] if len(w)]; sd=np.sign((px-X[I])*NX[I]+(py-Y[I])*NY[I]); yaw=yaw+np.where(sd<0,math.pi,0)
# lamps in medians and along big roads
J=np.flatnonzero(OPP&inb&~BRI&(np.mod(S_,31.)<1.)); g=.9; ii,ok_,t,l,de=RD.near(X[J]-NX[J]*(HW[J]+g),Y[J]-NY[J]*(HW[J]+g),14,14.); o=(RD.tx[ii]*RD.tx[J][:,None]+RD.ty[ii]*RD.ty[J][:,None])<-.8; de=np.where(ok_&o,de,9.).min(1); k=(de<6)&(de>-.2); J=J[k]; w=HW[J]+(g+de[k])/2; lx,ly=X[J]-NX[J]*w,Y[J]-NY[J]*w; T2=cKDTree(np.stack([lx,ly],1)); d=np.zeros(len(J),bool)
for a,b in T2.query_pairs(16.): d[b]|=not d[a]
J,lx,ly=J[~d],lx[~d],ly[~d]; L.append(save('lamp_double','Props/SM_Lamp_Double',lx,ly,zat(lx,ly)+.12,quat(np.arctan2(NY[J],NX[J])),1.,coll=1,shadow=1,far=700)); say('median lamps',len(J))
J=np.flatnonzero(np.isin(C,[0,1,2])&~OPP&inb&~BRI&(np.mod(S_,33.)<1.)); s=-side[SG[J]]; o=HW[J]+.45; lx,ly=X[J]+s*NX[J]*o,Y[J]+s*NY[J]*o; f=free(lx,ly)&(T.query(np.stack([lx,ly],1))[0]>5); J,lx,ly,s=J[f],lx[f],ly[f],s[f]; L.append(save('lamp_single','Props/SM_Lamp_Single',lx,ly,zat(lx,ly),quat(np.arctan2(-s*NY[J],-s*NX[J])),1.,coll=1,shadow=1,far=600))
w=np.flatnonzero((rg.random(n)<.045)&~np.isin(c,[0])); tx_,ty_=px[w]+(px[w]-X[I[w]])*0,py[w]; o=np.array([0.,1.9]); ax,ay=px[w]+tx[w]*2.6+NX[I[w]]*sd[w]*.55,py[w]+ty[w]*2.6+NY[I[w]]*sd[w]*.55; f=free(ax,ay)&~bld(ax+tx[w]*1.5,ay+ty[w]*1.5); L.append(save('transformer','Props/SM_Transformer',ax[f],ay[f],zat(ax[f],ay[f]),quat(np.arctan2(ty[w],tx[w])[f]),1.,coll=1,shadow=1,far=420)); index('Poles',L); np.savez_compressed(OUT+'poles.npz',x=px,y=py,z=pz,yaw=yaw,typ=typ)
# ---------------------------------------------------------------- wires
W=[]; order=np.lexsort((S_[I],SG[I])); a,b=order[:-1],order[1:]; k=(SG[I[a]]==SG[I[b]])&(np.hypot(px[a]-px[b],py[a]-py[b])<58); A,B_=list(a[k]),list(b[k]); has=np.zeros(n,int); np.add.at(has,A,1); np.add.at(has,B_,1); T=cKDTree(np.stack([px,py],1)); dd,jj=T.query(np.stack([px,py],1),k=6)
for i in np.flatnonzero(has<2):
    for d_,j in zip(dd[i,1:],jj[i,1:]):
        if d_<46 and SG[I[i]]!=SG[I[j]]: A.append(i); B_.append(j); has[i]+=1; break
A,B_=np.array(A),np.array(B_)
def at(i,x,z): return np.stack([px[i]+np.cos(yaw[i])*x,py[i]+np.sin(yaw[i])*x,pz[i]+z],1)
def nearer(i,j,x,z):      # keep the wire on the same side of both poles
    p=at(i,x,z); q1,q2=at(j,x,z),at(j,-x,z); same=np.cos(yaw[i])*np.cos(yaw[j])+np.sin(yaw[i])*np.sin(yaw[j])>=0; return p,np.where(same[:,None],q1,q2)
Lw=[]
for x,z in LT: Lw.append((*nearer(A,B_,x,z),.0075,.018))
for q_,(x,z) in enumerate(CB): k=rg.random(len(A))<(.92,.75,.5)[q_]; Lw.append((*nearer(A[k],B_[k],x,z+rg.uniform(-.1,.1)),(.019,.026,.014)[q_],.026))
k=(typ[A]==1)&(typ[B_]==1)
for x,z in HT: Lw.append((*nearer(A[k],B_[k],x,z+.13),.008,.014))
P=np.load(OUT+'plan.npz'); ho=np.flatnonzero((P['arch']>=0)&(P['kind']!='shed')); d,j=T.query(np.stack([P['x'][ho],P['y'][ho]],1)); k=(d<30)&(d>5); ho,j=ho[k],j[k]; f=(P['yaw'][ho]-math.pi/2); hx,hy=P['x'][ho]+np.cos(f)*P['b'][ho]*.5+np.cos(P['yaw'][ho])*P['a'][ho]*rg.uniform(-.4,.4,len(ho)),P['y'][ho]+np.sin(f)*P['b'][ho]*.5+np.sin(P['yaw'][ho])*P['a'][ho]*rg.uniform(-.4,.4,len(ho)); hz=P['z'][ho]+np.minimum(5.6,.45+2.75*np.maximum(P['nf'][ho],1)); Lw.append((at(j,.15,7.0)+rg.normal(0,.1,(len(ho),3)),np.stack([hx,hy,hz],1),.007,.03)); print('pole spans',len(A),'house lines',len(ho))
SEG=6; [os.remove(f_) for f_ in glob.glob(OUT+'glb/wires_*.glb')]; Ps=[];Tl=[]
for p,q_,r,sag in Lw:
    m=len(p); 
    if not m: continue
    L_=np.linalg.norm(q_-p,axis=1); t=np.linspace(0,1,SEG+1); c_=p[:,None]+(q_-p)[:,None]*t[None,:,None]; c_[:,:,2]-=(4*t*(1-t))[None]*(L_*sag*rg.uniform(.7,1.4,m))[:,None]; e=(q_-p)/np.maximum(L_,1e-6)[:,None]; sidev=np.stack([-e[:,1],e[:,0],0*e[:,0]],1); sidev/=np.maximum(np.linalg.norm(sidev,axis=1),1e-6)[:,None]; up=np.cross(sidev,e)*-1; up=np.where(up[:,2:]<0,-up,up); ring=[sidev*math.cos(v)+up*math.sin(v) for v in(math.pi/2,math.pi*7/6,math.pi*11/6)]; V=np.stack([c_+r*k_[:,None] for k_ in ring],2); Ps.append((V,np.stack(ring,1))); Tl.append(((p[:,0]+q_[:,0])/2//400+13).astype(int)*100+((p[:,1]+q_[:,1])/2//400+13).astype(int))
idx=[]
for s_ in range(SEG):
    for k_ in range(3): a_,b_=s_*3+k_,s_*3+(k_+1)%3; idx+=[(a_,b_,b_+3),(a_,b_+3,a_+3)]
idx=np.array(idx); tiles=np.unique(np.concatenate(Tl)); tot=0
for g0 in range(0,len(tiles),90):
    G=GLB()
    for t_ in tiles[g0:g0+90]:
        PP=[];NN=[]
        for (V,R_),tl in zip(Ps,Tl): k=tl==t_; PP.append(V[k].reshape(-1,(SEG+1)*3,3)); NN.append(np.tile(R_[k],(1,SEG+1,1)))
        PP=np.concatenate(PP); NN=np.concatenate(NN); m=len(PP); F=(np.arange(m)[:,None,None]*((SEG+1)*3)+idx[None]).reshape(-1,3); v=PP.reshape(-1,3); a_,b_,c_=v[F[0]]; F=F if np.cross(b_-a_,c_-a_)@NN.reshape(-1,3)[F[0][0]]>0 else F[:,::-1]; tot+=len(F); G.add(f'SM_Wire_{t_//100:02d}_{t_%100:02d}',[dict(mat='P_Cable',P=v,N=NN.reshape(-1,3),F=F,UV=[v[:,:2]])])
    G.save(OUT+f'glb/wires_{g0//90:02d}.glb')
say('wire triangles',tot,'ALLDONE')
