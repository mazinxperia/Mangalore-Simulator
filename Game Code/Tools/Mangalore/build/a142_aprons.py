"""Paved way from the road or footpath to the front of every real building (they stood behind grass). -> glb/aprons.glb (SM_Apron_<n>, groups of 400 m), grass picture without grass there. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from PIL import Image,ImageDraw; from scipy.ndimage import map_coordinates; from collections import defaultdict; import os,shutil
G=np.load(OUT+'ground.npy',mmap_mode='r'); zg=lambda x,y:map_coordinates(G,[(E-y)/ST,(x+E)/ST],order=1); RD=Roads(); _z=np.load(OUT+'road_samples.npz',allow_pickle=True); assert len(_z['fL'])==len(RD.x); RD.fL,RD.fR=_z['fL'],_z['fR']; PL=json.load(open(OUT+'real/placed.json'))['placed']; MD=json.load(open(OUT+'real/models.json'))['models']; FP=OUT+'tex/T_MG_GrassField.png'; os.path.exists(OUT+'tex/T_MG_GrassField_before_aprons.png') or shutil.copy(FP,OUT+'tex/T_MG_GrassField_before_aprons.png'); Image.MAX_IMAGE_PIXELS=None; im=Image.open(OUT+'tex/T_MG_GrassField_before_aprons.png'); dr=ImageDraw.Draw(im); px=lambda p:((p[0]+E)/(2*E)*8192-.5,(E-p[1])/(2*E)*8192-.5); S=defaultdict(list); n=0; area=0; why=defaultdict(int); rg=np.random.default_rng(5)
B=[(p['x'],p['y'],p['th'],MD[p['model']]['x0']*p['sx'],MD[p['model']]['x1']*p['sx'],MD[p['model']]['y0']*p['sy'],MD[p['model']]['y1']*p['sy']) for p in PL]; BX=np.array([b[:2] for b in B])
def inside(x,y,me):      # points in another real building
    k=np.zeros(len(x),bool)
    for i in np.flatnonzero(np.hypot(*(BX-BX[me]).T)<90):
        if i==me: continue
        cx,cy,th,x0,x1,y0,y1=B[i]; dx,dy=x-cx,y-cy; u,v=dx*np.cos(th)+dy*np.sin(th),-dx*np.sin(th)+dy*np.cos(th); k|=(u>x0)&(u<x1)&(v>y0)&(v<y1)
    return k
for i,p in enumerate(PL):
    cx,cy,th,x0,x1,y0,y1=B[i]; a=np.array([np.cos(th),np.sin(th)]); f=np.array([np.sin(th),-np.cos(th)]); y0=y0 if p['mode']!='front' else min(y0,-.2); w=(x1-x0)*.92; U=np.linspace(-w/2,w/2,max(3,int(w/1.)+1))+(x0+x1)/2; V=np.arange(-.3,34.,.5); P=np.array([cx,cy])+U[:,None,None]*a+(V[None,:,None]-y0)*f; q=P.reshape(-1,2); ii,ok,t,l,de=RD.near(q[:,0],q[:,1],10); r=np.arange(len(q)); b=de.argmin(1); j=ii[r,b]; fw=np.where(t[r,b]>0,RD.fL[j] if hasattr(RD,'fL') else 0,RD.fR[j] if hasattr(RD,'fR') else 0); e=(de[r,b]-fw).reshape(len(U),len(V)); blk=inside(q[:,0],q[:,1],i).reshape(e.shape)
    L=np.array([next((V[k] for k in range(len(V)) if e[u,k]<.15),99.) for u in range(len(U))]); X=np.array([next((V[k] for k in range(1,len(V)) if blk[u,k]),99.) for u in range(len(U))]); L=np.where(X<L,99.,L)
    if (L<99).mean()<.35: why['no road in front']+=1; continue
    m=np.median(L[L<99])
    if m<.7: why['stands at the road']+=1; continue
    g=L<min(m*1.6+3,33)
    if m>14:      # far back: only a way as wide as a car and a half in the middle
        c=U[g][abs(U[g]-(x0+x1)/2).argmin()]; g&=abs(U-c)<3.4
    U,L=U[g],L[g]
    if len(U)<2 or np.diff(U).max()>4: why['odd']+=1; continue
    nv=max(3,int(m)+2); s=np.linspace(0,1,nv); Q=np.array([cx,cy])+U[:,None,None]*a+((-.3+s[None,:]*(L[:,None]+.45))[...,None]-y0)*f; z=zg(Q[...,0].ravel(),Q[...,1].ravel()).reshape(len(U),nv)+.055; z[:,-1]-=.03; T=np.concatenate([Q,z[...,None]],2); id_=np.arange(len(U)*nv).reshape(len(U),nv); A_,B_,C_,D_=id_[:-1,:-1].ravel(),id_[1:,:-1].ravel(),id_[1:,1:].ravel(),id_[:-1,1:].ravel(); F=np.concatenate([np.stack([A_,B_,C_],1),np.stack([A_,C_,D_],1)]); Pn=T.reshape(-1,3); cr=np.cross(Pn[F[:,1]]-Pn[F[:,0]],Pn[F[:,2]]-Pn[F[:,0]]); F[cr[:,2]<0]=F[cr[:,2]<0][:,[0,2,1]]
    lo=rg.uniform(.86,1.1); col=np.sqrt(np.array([[.30,.285,.262],[.33,.20,.155],[.27,.27,.265]][rg.integers(3)])*lo); uv=np.stack([U[:,None]+0*s[None,:],s[None,:]*(L[:,None]+.45)],-1).reshape(-1,2); S[int((cx+5200)//400),int((cy+5200)//400)].append((Pn,F,uv,np.tile([*col,.45],(len(Pn),1)))); e_=.45; c0,c1=U.min()-e_,U.max()+e_; dr.polygon([px(np.array([cx,cy])+u*a+(v-y0)*f) for u,v in((c0,-.5),(c1,-.5),(c1,L[-1]+.4),(c0,L[0]+.4))],fill=0); n+=1; area+=(U.max()-U.min())*m
g=GLB(); nm=[]
for (ix,iy),L in sorted(S.items()):
    o=np.r_[0,np.cumsum([len(q[0]) for q in L])]; P=np.concatenate([q[0] for q in L]); nm.append(f'SM_Apron_{ix:02d}_{iy:02d}'); g.add(nm[-1],[dict(mat='R_interlocking_concrete_pavers',P=P,F=np.concatenate([q[1]+o[k] for k,q in enumerate(L)]),N=np.tile([0,0,1.],(len(P),1)),UV=[np.concatenate([q[2] for q in L]),np.tile([1.2,5.],(len(P),1))],C=np.concatenate([q[3] for q in L]))])
g.save(OUT+'glb/aprons.glb'); json.dump(nm,open(OUT+'real/aprons.json','w')); im.save(FP,compress_level=2); say('ways made',n,'of',len(PL),'square metres',round(area),dict(why),'pieces',len(nm),'ALLDONE')
