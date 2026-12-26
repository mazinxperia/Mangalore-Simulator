"""Lamps, second round: neighbours of one shop front become one stronger lamp, the highway and the Pumpwell flyover get double lamps on the median and shielded lamps under the deck, the far light map is made again with them.
-> inst/nl_*.bin (scale = strength), inst group FlyLamps, glb/fly_lamps.glb, tex/T_MG_Night_M.png. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a9_instances import index,save,quat; from kit import MB; from scipy.spatial import cKDTree; from scipy.signal import fftconvolve; from PIL import Image; import shutil,os,collections
K=('led','sod','flick','shop','porch','area'); NL=lambda k:OUT+f'inst/nl_{k}.bin'; OLD=lambda k:OUT+f'inst/nl0_{k}.bin'
for k in K:
    if not os.path.exists(OLD(k)): shutil.copy(NL(k),OLD(k))      # the lists of a48_night_lights.py stay as nl0_*
PT={k:np.fromfile(OLD(k),'<f4').reshape(-1,10) for k in K}; q=json.load(open(OUT+'inst/index.json'))
def merge(A,r):
    P=A[:,:3].astype(float); t=cKDTree(P*[1,1,1.5]); free=np.ones(len(P),bool); o=[]
    for i in np.lexsort((P[:,1],P[:,0])):
        if not free[i]: continue
        g=[j for j in t.query_ball_point(P[i]*[1,1,1.5],r) if free[j]]; free[g]=False; c=P[g].mean(0); o.append([*c,0,0,0,1,*[min(1+.28*(len(g)-1),1.9)]*3])
    return np.array(o,'<f4')
n0={k:len(v) for k,v in PT.items()}
for k,r in(('shop',290.),('porch',220.),('area',420.),('led',160.),('sod',160.)): PT[k]=merge(PT[k],r)
# ---- highway: double lamps on the median every 30 m
H=glb_load(OUT+'glb/oldhw.glb'); C=[]
for s in('S0','S1','S2'):
    P=np.concatenate([p for _,p,_ in H['SM_HW_NH66_Median_grass_'+s]]); P=np.stack([P[:,0],-P[:,2],P[:,1]],1).astype(float); a=P[:len(P)//2*2].reshape(-1,2,3); w=np.linalg.norm(a[:,0,:2]-a[:,1,:2],axis=1)
    if w.max()>12: t=cKDTree(P[:,:2]); a=np.stack([P,P[t.query(P[:,:2],2)[1][:,1]]],1)
    C.append(a.mean(1))
C=np.concatenate(C); C=C[np.argsort(C[:,1])]; keep=[0]
for i in range(1,len(C)):
    if np.linalg.norm(C[i,:2]-C[keep[-1],:2])>4: keep.append(i)
C=C[keep]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; S=np.arange(12,d[-1],30.); L=np.stack([np.interp(S,d,C[:,i]) for i in range(3)],1); T=np.stack([np.interp(S+3,d,C[:,i])-np.interp(S-3,d,C[:,i]) for i in range(2)],1); yaw=np.degrees(np.arctan2(T[:,1],T[:,0])); say('highway lamps',len(L),'y %.0f..%.0f'%(L[:,1].min(),L[:,1].max()))
G=glb_load(OUT+'glb/poles.glb')['SM_Lamp_Double']; hp=[]
for m,p,f in G:
    if m=='P_Light':
        X=np.stack([p[:,0],p[:,2],p[:,1]],1)
        for sgn in(-1,1): s_=X[np.sign(X[:,0 if np.ptp(X[:,0])>np.ptp(X[:,1]) else 1])==sgn]; hp.append(s_.mean(0))
        ax=0 if np.ptp(X[:,0])>np.ptp(X[:,1]) else 1; say('arms along axis',ax,'heads',np.round(hp,2))
face=yaw+(90 if ax==0 else 0); led=L[:,1]>150      # arms point across the road; white LED from Pumpwell on, orange towards the river
out=[]
for nm,sel in(('hw_led',led),('hw_sod',~led)):
    out.append(dict(save(nm,'Props/SM_Lamp_Double',L[sel][:,0],L[sel][:,1],L[sel][:,2]-.05,quat(np.radians(face[sel])),1.,coll=1,shadow=1,far=600),slot={'P_Light':'/Game/Mangalore/Materials/P/'+('P_Light_LED' if nm=='hw_led' else 'P_Light_Sod')}))
    R=[]
    for (x,y,z),a in zip(L[sel],np.radians(face[sel])):
        for h in hp: hx,hy=h[0],-h[1]; R.append([(x+hx*np.cos(a)-hy*np.sin(a))*100,-(y+hx*np.sin(a)+hy*np.cos(a))*100,(z+h[2]-.2)*100,0,0,0,1,1.25,1.25,1.25])
    k='led' if nm=='hw_led' else 'sod'; PT[k]=np.concatenate([PT[k],np.array(R,'<f4')])
# ---- main roads that had no lamp yet (service roads at Pumpwell, links, big streets): single lamps, the arm over the road
from roadfield import Roads; RD=Roads(); rg=np.random.default_rng(102); R0=np.load(OUT+'road_samples.npz',allow_pickle=True); RX,RY,NX_,NY_,HW_,FL_,FR2=[R0[c] for c in('x','y','nx','ny','hw','fL','fR')]; CLN=np.array([str(c) for c in R0['CL']])[R0['c']]; ZG=np.load(OUT+'ground.npy',mmap_mode='r'); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); CM=np.load(OUT+'compound.npy')
grz=lambda x,y:np.asarray(ZG[np.clip(((E-y)/ST).round().astype(int),0,8128),np.clip(((x+E)/ST).round().astype(int),0,8128)],float); have=[np.c_[L[:,:2],L[:,2]*4.]]; obs=[]
for g_ in('Poles','Trees','Vehicles','Life','Gates','Street','YardTrees'):
    for f_ in q.get(g_,[]):
        if 'glass' in f_['file'] or 'leaves' in f_['file'].lower(): continue
        A_=np.fromfile(OUT+f"inst/{f_['file']}.bin",'<f4').reshape(-1,10+f_['cd']); obs.append(np.c_[A_[:,0]/100,-A_[:,1]/100])
        if 'Lamp' in f_['mesh']: have.append(np.c_[A_[:,0]/100,-A_[:,1]/100,A_[:,2]/100*4.])
have=np.concatenate(have); TO=cKDTree(np.concatenate(obs)); TL=cKDTree(have); RT=cKDTree(np.c_[RX,RY]); near_p=np.hypot(RX+504,RY-695)<900; SP=np.select([np.isin(CLN,['trunk','primary']),CLN=='secondary',CLN=='tertiary',(CLN=='unclassified')&near_p],[31.,33.,37.,38.],0.); X1=[p for m_,p,f_ in glb_load(OUT+'glb/poles.glb')['SM_Lamp_Single'] if m_=='P_Light'][0]; X1=np.stack([X1[:,0],-X1[:,2],X1[:,1]],1).mean(0); arm=math.atan2(X1[1],X1[0]); print('single lamp head at',X1.round(2)); new=[]; cand=np.flatnonzero((SP>0)&(np.hypot(RX,RY)<4950)&~R0['br'].astype(bool)); TLd=TL.query(np.c_[RX,RY,R0['z']*4.][cand])[0]      # height counts four times: lamps up on the flyover do not light the road below
cand=cand[TLd>24]; grid={}
for j in cand:
    k_=(int(RX[j]//40),int(RY[j]//40)); sp=SP[j]
    if any(math.hypot(RX[j]-a_,RY[j]-b_)<sp for u in(-1,0,1) for w in(-1,0,1) for a_,b_ in grid.get((k_[0]+u,k_[1]+w),[])): continue
    for sd in((1,-1) if FL_[j]>=FR2[j] else (-1,1)):
        fw=float(FL_[j] if sd>0 else FR2[j]); o=HW_[j]+(min(fw,2.2)-.25 if fw>.6 else .45); x,y=RX[j]+sd*NX_[j]*o,RY[j]+sd*NY_[j]*o
        if BR[int(np.clip((y+E)*2,0,BR.shape[0]-1)),int(np.clip((x+E)*2,0,BR.shape[1]-1))] or CM[int((E-y)/ST+.5),int((x+E)/ST+.5)] or TO.query((x,y))[0]<.9: continue
        nb=RT.query_ball_point((x,y),9.)
        if any(math.hypot(RX[i]-x,RY[i]-y)<HW_[i]+.12 for i in nb): continue      # not on another road
        a0=RD.near(np.array([x]),np.array([y]),16); zr=float(RD.height(a0[0],a0[2],a0[3],a0[4],a0[1],.018,np.array([x]),np.array([y]))[0]); zg=float(grz(np.array([x]),np.array([y]))[0]); z=zr if fw>.6 and abs(zr-zg)<1. else zg
        if abs(zr-zg)>1.3: continue
        new.append((x,y,z,math.atan2(-sd*NY_[j],-sd*NX_[j])-arm,CLN[j])); grid.setdefault(k_,[]).append((RX[j],RY[j])); break
new_=np.array([n_[:4] for n_ in new]); cl_=np.array([n_[4] for n_ in new]); u=rg.random(len(new_)); kind=np.where(u<.05,'off',np.where((u<.22)&(cl_!='trunk'),'sod','led')); print('new street lamps',len(new_),collections.Counter(cl_),'within 350 m of Pumpwell',int((np.hypot(new_[:,0]+504,new_[:,1]-695)<350).sum()))
for k_,mt in(('led','P_Light_LED'),('sod','P_Light_Sod'),('off','P_Light_Off')):
    A_=new_[kind==k_]
    if not len(A_): continue
    out.append(dict(save('st_'+k_,'Props/SM_Lamp_Single',A_[:,0],A_[:,1],A_[:,2]-.05,quat(A_[:,3]),1.,coll=1,shadow=1,far=450),slot={'P_Light':'/Game/Mangalore/Materials/P/'+mt}))
    if k_!='off': c_,s_=np.cos(A_[:,3]),np.sin(A_[:,3]); hx=A_[:,0]+X1[0]*c_-X1[1]*s_; hy=A_[:,1]+X1[0]*s_+X1[1]*c_; o_=np.ones(len(A_)); PT[k_]=np.concatenate([PT[k_],np.c_[hx*100,-hy*100,(A_[:,2]+X1[2]-.2)*100,0*o_,0*o_,0*o_,o_,1.1*o_,1.1*o_,1.1*o_].astype('<f4')])
# ---- under the deck of the flyover: long shielded lamps between the beams
F=[p for n,V in H.items() if n.startswith('SM_HW_Flyover_Spans') for m,p,f in V]; F=np.concatenate(F); F=np.stack([F[:,0],-F[:,2],F[:,1]],1); m=MB(3); m.boxes('P_Galv',[(-.70,-.09,-.05,.70,.09,.045)]); m.boxes('P_Light',[(-.64,-.055,-.075,.64,.055,-.051)]); m.boxes('P_Paint',[(-.72,-.12,.045,.72,.12,.06),(-.72,-.125,-.095,.72,-.105,.05),(-.72,.105,-.095,.72,.125,.05)],col=(.22,.22,.21,1.)); m.boxes('P_Galv',[(-.5,-.02,.06,-.46,.02,.30),(.46,-.02,.06,.50,.02,.30)])
g=GLB(); g.add('SM_Deck_Light',m.merged()); g.save(OUT+'glb/fly_lamps.glb'); U=[]
for y in np.arange(578,656,13.):
    i=np.argmin(np.abs(C[:,1]-y)); cx=C[i,0]; near=F[(np.abs(F[:,1]-y)<9)&(F[:,2]>.5)]; zb=float(np.percentile(near[:,2],4)) if len(near) else 2.
    for dx in(-9.5,-3.2,3.2,9.5): U.append([cx+dx,y,min(zb,2.6)-.30])
U=np.array(U); out.append(dict(save('hw_deck','Props/SM_Deck_Light',U[:,0],U[:,1],U[:,2],quat(np.full(len(U),np.pi/2)),1.,coll=0,shadow=0,far=300),slot={'P_Light':'/Game/Mangalore/Materials/P/P_Light_LED'})); PT['area']=np.concatenate([PT['area'],np.array([[x*100,-y*100,(z-.12)*100,0,0,0,1,.75,.75,.75] for x,y,z in U],'<f4')]); say('under the deck',len(U),'z',np.round(np.unique(U[:,2]),2)[:6])
index('FlyLamps',out)
for k,v in PT.items(): v.astype('<f4').tofile(NL(k))
print({k:(n0[k],len(v)) for k,v in PT.items()})
N=4096; Cc=2*E/N; Z=np.load(OUT+'ground.npy',mmap_mode='r'); M=np.zeros((2,N,N),np.float32)
for k,I,rc,ch in(('led',440,24,1),('sod',400,24,0),('flick',160,22,1),('shop',13,8,1),('porch',7,7,0),('area',120,14,1)):
    v=PT[k]; u=(v[:,0]/100+E)/Cc-.5; w=(v[:,1]/100+E)/Cc-.5; i0,j0=np.floor(w).astype(int),np.floor(u).astype(int); fi,fj=w-i0,u-j0; D=np.zeros((N,N),np.float32)
    for a,b,wt in((0,0,(1-fi)*(1-fj)),(0,1,(1-fi)*fj),(1,0,fi*(1-fj)),(1,1,fi*fj)): np.add.at(D,(np.clip(i0+a,0,N-1),np.clip(j0+b,0,N-1)),wt*v[:,7])
    gz=np.asarray(Z)[np.clip(((E+v[:,1]/100)/ST).astype(int),0,8128),np.clip(((v[:,0]/100+E)/ST).astype(int),0,8128)]; h=float(np.clip(np.median(v[:,2]/100-gz),1.5,9.)); n=int(rc/Cc)+1; y,x=np.mgrid[-n:n+1,-n:n+1]*Cc; r=np.hypot(x,y); Q=I*h/(r*r+h*h)**1.5*np.clip(1.15-(r/rc)**2,0,1); M[ch]+=np.maximum(fftconvolve(D,Q.astype(np.float32),'same'),0)
M=5*(1-np.exp(-M/5)); e=np.sqrt(np.clip(M/12,0,1)); im=np.zeros((N,N,3),np.uint8); im[...,0]=e[0]*255; im[...,1]=e[1]*255; Image.fromarray(im).save(OUT+'tex/T_MG_Night_M.png'); say('light map done, lit part',round(float((M.sum(0)>.3).mean()),3))
