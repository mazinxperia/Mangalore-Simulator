"""One road surface for everybody: distance to the road edge and height at any point. Used by the ground, the road meshes and all things beside the road."""
from mlib import *; from scipy.spatial import cKDTree
_u=np.random.default_rng(77).standard_normal((256,256)).astype(np.float32)
from scipy.ndimage import gaussian_filter as _g
_u=_g(_u,.8,mode='wrap'); _u/=_u.std()
def undul(x,y,cell=3.2):
    from scipy.ndimage import map_coordinates
    return map_coordinates(_u,[np.mod(np.asarray(y)/cell,256),np.mod(np.asarray(x)/cell,256)],order=1,mode='grid-wrap')
class Roads:
    def __init__(s,rails=False,step=1.0,bridges=True,ground=None):
        R=np.load(OUT+'roads.npz',allow_pickle=True); s.R=R; X,Y,Z,I,off,SG,B,C,hw,sh,NX,NY,fix,gL,gR,CL,ow,nm,su,deg=[R[k] for k in('X','Y','Z','I','off','SG','B','C','hw','sh','NX','NY','fix','gL','gR','CL','ow','nm','su','deg')]; s.CL=list(CL); s.C=C; s.ow=ow; s.nm=nm; s.su=su
        last=np.zeros(len(I),bool); last[off[1:]-1]=True; e=np.flatnonzero(~last); rail=C[SG[e]]==s.CL.index('rail'); old=fix[I[e]]&fix[I[e+1]]; s.eold=old
        tun=(B[e]==2)&(B[e+1]==2)&rail; e=e[(rail if rails else ~rail)&~old&~tun]; e=e if bridges else e[~((B[e]==1)&(B[e+1]==1)&(True if ground is None else ((Z[I[e]]>ground[I[e]]+1.1)|(Z[I[e+1]]>ground[I[e+1]]+1.1))))]; CX,CY=X[I]+NX*sh,Y[I]+NY*sh; L=np.hypot(CX[e+1]-CX[e],CY[e+1]-CY[e]); s0=np.zeros(len(I)); 
        d=np.zeros(len(I)); d[1:]=np.hypot(np.diff(CX),np.diff(CY)); d[off[:-1]]=0; cs=np.cumsum(d); s0=cs-np.repeat(cs[off[:-1]],np.diff(off))
        n=np.maximum(1,np.ceil(L/step).astype(int)); r=np.repeat(np.arange(len(e)),n); k=np.concatenate([np.arange(m) for m in n]); t=(k+.5)/n[r]; a=e[r]; b=a+1; W=lambda v:v[a]*(1-t)+v[b]*t
        s.x,s.y,s.z=W(CX),W(CY),W(Z[I]); s.hw=W(hw) if not rails else np.full(len(a),2.6); s.s=W(s0); tx,ty=(CX[b]-CX[a]),(CY[b]-CY[a]); l=np.maximum(np.hypot(tx,ty),1e-6); nx,ny=W(NX),W(NY); q=np.hypot(nx,ny); nx/=np.maximum(q,1e-6); ny/=np.maximum(q,1e-6); s.tx,s.ty=ny,-nx; s.nx,s.ny=nx,ny
        s.seg=SG[a]; s.br=(B[a]==1)&(B[b]==1); s.gL=np.minimum(gL[a],gL[b])-W(sh); s.gR=np.minimum(gR[a],gR[b])+W(sh); s.half=L[r]/n[r]/2; s.slope=(Z[I[b]]-Z[I[a]])/l
        # free ends: only there the distance goes round the tip
        end=np.zeros(len(a),bool); m0=(k==0)&(deg[I[a]]<=1); m1=(k==n[r]-1)&(deg[I[b]]<=1); s.tip=np.where(m0,-1,np.where(m1,1,0)); s.T=cKDTree(np.stack([s.x,s.y],1)); s.c=C[s.seg]; s.rough=np.where(np.isin(s.c,[0]),.004,np.where(np.isin(s.c,[1,2]),.009,.021)) if not rails else np.zeros(len(a))
    def near(s,x,y,k=16,r=22.):
        """for each point: nearest samples, signed side offset t, distance to road edge de"""
        x,y=np.asarray(x,float),np.asarray(y,float); dd,ii=s.T.query(np.stack([x,y],1),k=k,workers=-1,distance_upper_bound=r); ok=np.isfinite(dd); ii=np.where(ok,ii,0); px,py=x[:,None]-s.x[ii],y[:,None]-s.y[ii]; t=px*s.nx[ii]+py*s.ny[ii]; l=px*s.tx[ii]+py*s.ty[ii]; h=s.half[ii]+.35; tip=s.tip[ii]; over=np.where(tip!=0,np.maximum(l*tip-s.half[ii],0),np.maximum(np.abs(l)-h-.6,0)); d=np.hypot(t,over); de=np.where(ok,d-s.hw[ii],99.); return ii,ok,t,l,de
    def height(s,ii,t,l,de,ok,crown=.018,x=None,y=None):
        zk=s.z[ii]+s.slope[ii]*np.clip(l,-1.5,1.5)+crown*np.clip(s.hw[ii]-np.abs(t),0,4.); w=np.where(ok,np.where(de<.3,(.3-de)**2+1e-3,1e-3*np.exp(-np.clip(de-.3,0,60)/.45)),0); w*=np.exp(-np.maximum(np.abs(l)-1.,0)*2.); W=np.maximum(w.sum(1),1e-30); return (w*zk).sum(1)/W+((w*s.rough[ii]).sum(1)/W*undul(x,y) if x is not None else 0.)
