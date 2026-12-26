"""Plots: compound walls that follow the ground, pillars, gates. -> glb/walls_XX.glb, glb/gates.glb, inst Gates, plots.npz"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB; from a9_instances import save,index,quat; from scipy.ndimage import map_coordinates; import glob,os
P=np.load(OUT+'plan.npz'); M=json.load(open(OUT+'archetypes_meta.json')); rg=np.random.default_rng(31); k0=P['arch']>=0; x,y,z,yaw,a,b,kind,sx,sy,arch=[P[k][k0] for k in('x','y','z','yaw','a','b','kind','sx','sy','arch')]; n=len(x); c,s=np.cos(yaw),np.sin(yaw)
BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); DR=np.load(OUT+'droad.npy').astype(np.float32); CM=np.load(OUT+'compound.npy'); WET=np.unpackbits(np.load(OUT+'wetmask.npy'),count=N*N).reshape(N,N).astype(bool); Z=np.load(OUT+'ground.npy',mmap_mode='r'); Zf=np.asarray(Z)
def ij(X,Y): return ((E-Y)/ST).round().astype(int).clip(0,N-1),((X+E)/ST).round().astype(int).clip(0,N-1)
def bld(X,Y): return BR[((Y+E)*2).astype(int).clip(0,20319),((X+E)*2).astype(int).clip(0,20319)]
zat=lambda X,Y:map_coordinates(Zf,[(E-Y)/ST,(X+E)/ST],order=1,mode='nearest',prefilter=False); drat=lambda X,Y:map_coordinates(DR,[(E-Y)/ST,(X+E)/ST],order=1,mode='nearest',prefilter=False)
q=np.load(OUT+'road_samples.npz',allow_pickle=True); fw=np.maximum(q['fL'],q['fR'])[P['road'][k0]]
def reach(dx,dy,lat,start,mx,road):
    """free way from the house side outwards; dx,dy local direction, lat = offsets along the side"""
    o=np.full(n,mx); hit=np.zeros(n,int)
    for l in lat.T:
        ox=start[:,0]+l*np.abs(dy); oy=start[:,1]+l*np.abs(dx); f=np.full(n,mx); h=np.zeros(n,int)
        for t in np.arange(mx,.55,-.5):
            u,v=ox+dx*t,oy+dy*t; X,Y=x+u*c-v*s,y+u*s+v*c; i,j=ij(X,Y); r=drat(X,Y)<road; g=bld(X,Y); w=CM[i,j]|WET[i,j]; m=r|g|w; f=np.where(m,t,f); h=np.where(r,1,np.where(g,2,np.where(w,3,h)))
        o=np.where(f<o,f,o); hit=np.where(f<=o,h,hit)
    return o,hit
road_need=.65+fw; zero=np.zeros(n); la=np.stack([-a*.42,zero,a*.42],1); lb=np.stack([-b*.42,zero,b*.42],1)
F,hF=reach(0,-1,la,np.stack([zero,-b/2],1),14.,road_need); K,hK=reach(0,1,la,np.stack([zero,b/2],1),6.,.5); R,hR=reach(1,0,lb,np.stack([a/2,zero],1),5.,.5); L,hL=reach(-1,0,lb,np.stack([-a/2,zero],1),5.,.5)
F=np.where(hF==1,F-.35,np.where(hF==2,F*.5,np.minimum(F-.4,rg.uniform(3,6,n)))); f2=lambda D,h,m:np.where(h==2,D*.5-.12,np.where(h==1,D-.3,np.minimum(D-.3,rg.uniform(1.4,m,n)))); FD=F.copy(); K,R,L=f2(K,hK,4.5),f2(R,hR,3.6),f2(L,hL,3.6); say('plots',np.percentile(F,[10,50,90]).round(1),np.percentile(R,[10,50,90]).round(1))
u=rg.random(n); home=np.isin(kind,['tile','flat','villa']); big=np.isin(kind,['flats','inst','church','temple','mosque','factory']); has=(home&(u<.80)&(F>1.0))|(big&(u<.92)&(F>1.5)); x0,x1,y0,y1=-a/2-np.maximum(L,.35),a/2+np.maximum(R,.35),-b/2-F,b/2+np.maximum(K,.35)
# the front line must not cut the corner of a bent road
for _ in range(3):
    w=np.full(n,9.)
    for t in np.linspace(0,1,7): U=x0+(x1-x0)*t; X,Y=x+U*c-y0*s,y+U*s+y0*c; w=np.minimum(w,drat(X,Y)-road_need+.25)
    y0=np.where(w<0,np.minimum(y0-w*1.05,-b/2-.3),y0)
has&=(-b/2-y0)>.7; vt=rg.random(n); wt=np.where(big,np.where(vt<.75,0,2),np.where(vt<.56,0,np.where(vt<.82,1,np.where(vt<.92,2,3))))      # 0 plaster, 1 laterite, 2 block, 3 low wall with grill
H=np.where(big,rg.uniform(1.5,2.1,n),rg.uniform(1.15,1.65,n)); door=np.array([(M[str(i)]['door'] or [0,0])[0] for i in arch])*sx; wide=(x1-x0>6.2)&(big|(rg.random(n)<np.where(kind=='tile',.35,.72))); gw=np.where(big,4.4,np.where(wide,3.2,1.15)); gx=np.clip(door+np.where(wide,rg.choice([-1,1],n)*rg.uniform(.5,2.5,n),0),x0+gw/2+.5,np.maximum(x1-gw/2-.5,x0+gw/2+.5))
CW=lambda v:np.array([((q/255+.055)/1.055)**2.4 for q in v]); PAL=np.array([CW(v) for v in((232,224,204),(238,236,230),(222,204,160),(206,210,206),(214,176,140),(188,196,200),(226,214,140),(168,104,84))]); col=PAL[rg.choice(8,n,p=[.28,.26,.13,.11,.08,.06,.04,.04])]*rg.uniform(.82,1.05,(n,1)); age=np.clip(rg.beta(2.4,1.8,n),.1,1)
# ---------------------------------------------------------------- wall pieces: (house, p, q) lines
LN=[]; idx=np.flatnonzero(has)
def line(I,xa,ya,xb,yb,front): LN.append(np.stack([I,xa,ya,xb,yb,np.full(len(I),front)],1))
I=idx; line(I,x0[I],y0[I],(gx-gw/2)[I],y0[I],1); line(I,(gx+gw/2)[I],y0[I],x1[I],y0[I],1); p=lambda h:rg.random(n)<np.where(h==2,.62,np.where(h==1,.95,.80))
for h,f in((hR,(x1,y0,x1,y1)),(hL,(x0,y1,x0,y0)),(hK,(x1,y1,x0,y1))): I=np.flatnonzero(has&p(h)); line(I,f[0][I],f[1][I],f[2][I],f[3][I],0)
LN=np.concatenate(LN); hI=LN[:,0].astype(int); w2=lambda U,V,i:(x[i]+U*c[i]-V*s[i],y[i]+U*s[i]+V*c[i]); X0,Y0=w2(LN[:,1],LN[:,2],hI); X1,Y1=w2(LN[:,3],LN[:,4],hI); D=np.hypot(X1-X0,Y1-Y0); k=D>.25; LN,hI,X0,Y0,X1,Y1,D=LN[k],hI[k],X0[k],Y0[k],X1[k],Y1[k],D[k]; ns=np.maximum(1,np.ceil(D/2.7).astype(int)); r=np.repeat(np.arange(len(D)),ns); t=np.concatenate([np.arange(m) for m in ns]); t0,t1=t/ns[r],(t+1)/ns[r]; px,py=X0[r]+(X1-X0)[r]*t0,Y0[r]+(Y1-Y0)[r]*t0; qx,qy=X0[r]+(X1-X0)[r]*t1,Y0[r]+(Y1-Y0)[r]*t1; say('wall km',D.sum()/1000,'pieces',len(r))
mx_,my_=(px+qx)/2,(py+qy)/2; i,j=ij(mx_,my_); ok=~(CM[i,j]|WET[i,j])&(drat(mx_,my_)>.32)&~bld(mx_,my_); front=LN[r,5]>0; hh=hI[r]; r_=np.flatnonzero(ok); r,t,px,py,qx,qy,front,hh,ns_,t0,t1=[v[r_] for v in(r,t,px,py,qx,qy,front,hh,ns[r],t0,t1)]
za,zb=np.maximum(zat(px,py),z[hh]-.9),np.maximum(zat(qx,qy),z[hh]-.9); za,zb=np.minimum(za,z[hh]+1.6),np.minimum(zb,z[hh]+1.6); ga,gb=zat(px,py),zat(qx,qy); HH=H[hh]*np.where(front,1.,1.08); ta,tb=za+HH,zb+HH; ta=np.round(ta/.02)*.02; lo_a,lo_b=np.minimum(ga,za)-.55,np.minimum(gb,zb)-.55; W=wt[hh]; low=(W==3)&front; ta=np.where(low,za+.62,ta); tb=np.where(low,zb+.62,tb); dst=D[r]
np.savez_compressed(OUT+'wall_pieces.npz',px=px,py=py,qx=qx,qy=qy,za=lo_a+.3,zb=lo_b+.3,ta=np.where(low,za+H[hh],ta)+.05,tb=np.where(low,zb+H[hh],tb)+.05); np.savez_compressed(OUT+'front_pieces.npz',px=px[front],py=py[front],qx=qx[front],qy=qy[front],za=za[front],zb=zb[front],ta=ta[front],tb=tb[front],W=W[front],low=low[front],th=np.where(W==1,.24,np.where(W==2,.17,.15))[front])
def prism(px,py,qx,qy,za,zb,ta,tb,th,u0,cols,caps):
    """sheared boxes; returns soup arrays"""
    l=np.maximum(np.hypot(qx-px,qy-py),1e-6); ex,ey=(qx-px)/l,(qy-py)/l; nx,ny=ey*th/2,-ex*th/2; A=lambda X,Y,Z_,sg:np.stack([X+sg*nx,Y+sg*ny,Z_],1); a0,a1,b0,b1=A(px,py,za,1),A(px,py,ta,1),A(qx,qy,zb,1),A(qx,qy,tb,1); c0,c1,d0,d1=A(px,py,za,-1),A(px,py,ta,-1),A(qx,qy,zb,-1),A(qx,qy,tb,-1); u1=u0+l; Q=[(a0,b0,b1,a1,(u0,u1)),(d0,c0,c1,d1,(u1,u0))]; Ps=[];UV=[];U1=[];Cs=[];Ns=[]; m=len(px)
    for p0,p1,p2,p3,(ua,ub) in Q: Ps.append(np.stack([p0,p1,p2,p3],1)); H0=(ta-za) if p0 is a0 else (tb-zb); H1=(tb-zb) if p0 is a0 else (ta-za); UV.append(np.stack([np.stack([ua,p0[:,2]],1),np.stack([ub,p1[:,2]],1),np.stack([ub,p2[:,2]],1),np.stack([ua,p3[:,2]],1)],1)); e0,e1=H0,H1; U1.append(np.stack([np.stack([0*e0-.55,e0],1),np.stack([0*e1-.55,e1],1),np.stack([e1-.55,0*e1],1),np.stack([e0-.55,0*e0],1)],1)); Cs.append(np.repeat(cols[:,None],4,1)); nn=np.stack([ex*0+ey,-ex,0*ex],1)*(1 if p0 is a0 else -1); Ns.append(np.repeat(nn[:,None],4,1))
    Ps.append(np.stack([a1,b1,d1,c1],1)); UV.append(np.stack([np.stack([u0,0*u0],1),np.stack([u1,0*u0],1),np.stack([u1,0*u0+th],1),np.stack([u0,0*u0+th],1)],1)); U1.append(np.stack([np.stack([ta-za-.55,0*ta],1)]*4,1)); Cs.append(np.repeat(cols[:,None],4,1)); sl=(tb-ta)/l; nn=np.stack([-ex*sl,-ey*sl,1+0*sl],1); nn/=np.linalg.norm(nn,axis=1)[:,None]; Ns.append(np.repeat(nn[:,None],4,1))
    if caps: 
        for p0,p1,p2,p3,sg in((c0,a0,a1,c1,-1),(b0,d0,d1,b1,1)): Ps.append(np.stack([p0,p1,p2,p3],1)); UV.append(np.stack([np.stack([0*l,p0[:,2]],1),np.stack([0*l+th,p1[:,2]],1),np.stack([0*l+th,p2[:,2]],1),np.stack([0*l,p3[:,2]],1)],1)); h_=ta-za; U1.append(np.stack([np.stack([0*h_-.55,h_],1),np.stack([0*h_-.55,h_],1),np.stack([h_-.55,0*h_],1),np.stack([h_-.55,0*h_],1)],1)); Cs.append(np.repeat(cols[:,None],4,1)); Ns.append(np.repeat((np.stack([ex,ey,0*ex],1)*sg)[:,None],4,1))
    cat=lambda L_:np.concatenate(L_).reshape(-1,L_[0].shape[-1]); m=sum(len(p) for p in Ps); F=(np.arange(m)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); own=np.concatenate([np.arange(len(px))]*len(Ps)); return dict(P=cat(Ps),N=cat(Ns),UV=[cat(UV),cat(U1)],C=cat(Cs),F=F,own=own)
CA=np.concatenate([col,age[:,None]],1)[hh]; tile=((px+5200)//400).astype(int)*100+((py+5200)//400).astype(int); first=t0==0; lastp=t1==1; TH=np.where(W==1,.24,np.where(W==2,.17,.15)); u0=t0*dst; parts=[]
parts.append((tile,np.where(W==1,1,np.where(W==2,2,0)),prism(px,py,qx,qy,lo_a,lo_b,ta,tb,TH,u0,CA,True)))
m=np.flatnonzero((W==0)|low|((W==2)&front)); parts.append((tile[m],np.full(len(m),0),prism(px[m],py[m],qx[m],qy[m],ta[m],tb[m],ta[m]+.065,tb[m]+.065,TH[m]+.10,u0[m],np.concatenate([CA[m,:3]*np.where(rg.random(n)[hh[m]]<.4,.45,.98)[:,None],CA[m,3:]],1),True)))
# pillars: corners, gates and every second joint
m=np.flatnonzero(front|first); pw=np.where(W[m]==1,.34,.30); parts.append((tile[m],np.where(W[m]==1,1,0),prism(px[m]-.5*pw*(qx-px)[m]/np.maximum(np.hypot(qx-px,qy-py)[m],.1),py[m]-.5*pw*(qy-py)[m]/np.maximum(np.hypot(qx-px,qy-py)[m],.1),px[m]+.5*pw*(qx-px)[m]/np.maximum(np.hypot(qx-px,qy-py)[m],.1),py[m]+.5*pw*(qy-py)[m]/np.maximum(np.hypot(qx-px,qy-py)[m],.1),lo_a[m],lo_a[m],(np.where(low,za+H[hh],ta)+.12)[m],(np.where(low,za+H[hh],ta)+.12)[m],pw,0*pw,CA[m],True)))
# gate pillars with caps
g=np.flatnonzero(has); GP=[]
for sg in(-1,1): U=(gx+sg*(gw/2+.02))[g]; GP.append(np.stack([*w2(U,y0[g],g)],1))
GX=np.concatenate(GP); gh=np.tile(g,2); ex,ey=c[gh],s[gh]; pw=np.where(big[gh],.46,np.where(wide[gh],.38,.32)); zg=zat(*GX.T); zg=np.maximum(np.minimum(zg,z[gh]+1.2),z[gh]-1.2); top=zg+np.where(wide[gh],1.95,1.75)+rg.uniform(-.1,.25,n)[gh]; X,Y=GX.T; tg=((X+5200)//400).astype(int)*100+((Y+5200)//400).astype(int); cg=np.concatenate([col,age[:,None]],1)[gh]; wl=np.where(wt[gh]==1,1,0)
parts.append((tg,wl,prism(X-ex*pw/2,Y-ey*pw/2,X+ex*pw/2,Y+ey*pw/2,zg-.6,zg-.6,top,top,pw,0*pw,cg,True))); parts.append((tg,0*wl,prism(X-ex*(pw/2+.05),Y-ey*(pw/2+.05),X+ex*(pw/2+.05),Y+ey*(pw/2+.05),top,top,top+.09,top+.09,pw+.10,0*pw,cg,True)))
# grill on low walls
m=np.flatnonzero(low); 
if len(m):
    l=np.hypot(qx-px,qy-py)[m]; nb=np.maximum(2,(l/.13).astype(int)); rr=np.repeat(m,nb); tt=np.concatenate([np.arange(v) for v in nb])/np.repeat(nb,nb); X,Y=px[rr]+(qx-px)[rr]*tt,py[rr]+(qy-py)[rr]*tt; Zb=ta[rr]+(tb-ta)[rr]*tt+.06; e_=.008; d=np.hypot(qx-px,qy-py)[rr]; dx,dy=(qx-px)[rr]/d*e_,(qy-py)[rr]/d*e_; hg=(H[hh]-.62)[rr]; blk=np.tile([.03,.03,.03,.5],(len(rr),1)); parts.append((tile[rr],np.full(len(rr),3),prism(X-dx,Y-dy,X+dx,Y+dy,Zb,Zb,Zb+hg,Zb+hg,.016,0*Zb,blk,False)))
    for f_ in(.12,.95): parts.append((tile[m],np.full(len(m),3),prism(px[m],py[m],qx[m],qy[m],ta[m]+.06+(H[hh[m]]-.62)*f_,tb[m]+.06+(H[hh[m]]-.62)*f_,ta[m]+.09+(H[hh[m]]-.62)*f_,tb[m]+.09+(H[hh[m]]-.62)*f_,.03,0*l,np.tile([.03,.03,.03,.5],(len(m),1)),False)))
# ---------------------------------------------------------------- write tiles
MN=['W_Plaster','W_Laterite','W_Block','W_Metal']; [os.remove(f) for f in glob.glob(OUT+'glb/walls_*.glb')]; TT=np.unique(np.concatenate([np.unique(p[0]) for p in parts])); tot=0
srt=[]
for tl,mt,G in parts:
    key=tl[G['own']]*10+mt[G['own']]; o=np.argsort(key,kind='stable'); srt.append((key[o],o,G))
for b_ in range(0,len(TT),70):
    G_=GLB()
    for tl in TT[b_:b_+70]:
        pr=[]
        for mt in range(4):
            A=dict(P=[],N=[],C=[],U=[],V=[])
            for key,o,G in srt:
                l_,h_=np.searchsorted(key,[tl*10+mt,tl*10+mt+1]); q_=o[l_:h_]
                if len(q_): vi=(q_[:,None]*4+np.arange(4)).ravel(); A['P'].append(G['P'][vi]); A['N'].append(G['N'][vi]); A['C'].append(G['C'][vi]); A['U'].append(G['UV'][0][vi]); A['V'].append(G['UV'][1][vi])
            if A['P']: Pp=np.concatenate(A['P']); m_=len(Pp)//4; F=(np.arange(m_)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); tot+=len(F); pr.append(dict(mat=MN[mt],P=Pp,N=np.concatenate(A['N']),C=np.concatenate(A['C']),UV=[np.concatenate(A['U']),np.concatenate(A['V'])],F=F))
        G_.add(f'SM_Wall_{tl//100:02d}_{tl%100:02d}',pr)
    G_.save(OUT+f'glb/walls_{b_//70:02d}.glb')
say('wall tiles',len(TT),'triangles',tot); from a91_round_tiles import walls; print('round tops and pillars',walls(OUT+'glb/',OUT+'glb/'))
# ---------------------------------------------------------------- gates: designs, painted per copy
from street_shapes import GATES,gates_glb                                        # the shapes (frames, hinges, bolts, ornaments) are there
GN=list(GATES); gates_glb(OUT+'glb/gates.glb'); L_=[]; GC=np.array([CW(v) for v in((28,28,30),(240,240,236),(60,64,70),(110,36,28),(34,60,96),(70,48,34),(40,80,60),(150,150,150))]); gc=GC[rg.choice(8,n,p=[.34,.14,.14,.10,.08,.10,.05,.05])]; ac=GC[rg.choice(8,n)]*.6+np.array([.35,.22,.06])*.4; X,Y=w2(gx,y0,np.arange(n)); gz=np.maximum(np.minimum(zat(X,Y),z+1.2),z-1.2); pick=np.full(n,-1)
for w in(1.15,3.2,4.4):
    ids=[i for i,q_ in enumerate(GN) if q_[0]==w]; pr=np.array([1. if GN[i][2]==0 else .45 for i in ids]); m=has&(abs(gw-w)<.01); pick[m]=rg.choice(ids,m.sum(),p=pr/pr.sum())
for i in range(len(GN)):
    k=np.flatnonzero(pick==i)
    if len(k): L_.append(save(f'gate_{i:02d}',f'Walls/SM_Gate_{i:02d}',X[k],Y[k],gz[k]+.03,quat(yaw[k]),1.,np.concatenate([gc[k],ac[k],age[k,None],rg.random((len(k),1))],1).astype(np.float32),coll=1,shadow=1,df=0,far=260))
index('Gates',L_); np.savez_compressed(OUT+'plots.npz',x0=x0,x1=x1,y0=y0,y1=y1,has=has,gx=gx,gw=gw,wt=wt,X=x,Y=y,Z=z,yaw=yaw,F=FD,hF=hF); say('gates',has.sum(),'ALLDONE')
