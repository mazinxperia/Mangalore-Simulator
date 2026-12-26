"""Railway stations: platforms on the mapped outlines, roofs and furniture, name boards, parked trains, steel bridges where tracks cross roads.
-> glb/stations.glb, inst/st_*.bin + inst/pending_Stations.json, stations_lamps.json, signs/T_MG_Sign_Station_D.png (by draw_station_signs.ps1)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB; from a9_instances import save,quat,tilt; from street_shapes import rotz,rotx,roty,T4,grid,hsv,crate_box,skirt; from scipy.spatial import cKDTree; from scipy.ndimage import median_filter,uniform_filter1d; import subprocess
rg=np.random.default_rng(4040); Z=np.load(OUT+'ground.npy'); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool)
_q=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:_q[k] for k in('x','y','z','nx','ny','hw','c','br')}
def cell(x,y): return np.clip(np.rint((E-np.asarray(y))/ST).astype(int),0,N-1),np.clip(np.rint((np.asarray(x)+E)/ST).astype(int),0,N-1)
zg=lambda x,y:Z[cell(x,y)]
RT=cKDTree(np.c_[q['x'],q['y']])
# ---------------------------------------------------------------- tracks: dense points of the 5 m pieces, z = rail top
A=np.fromfile(OUT+'inst/track.bin','<f4').reshape(-1,10); px,py,pz=A[:,0]/100,-A[:,1]/100,A[:,2]/100+.238
# heading from the turn part of the lean+turn quaternion (z,w), mirrored back
pyaw=-2*np.arctan2(A[:,5],A[:,6]); ptx,pty=-np.sin(pyaw),np.cos(pyaw); o=np.arange(-2.5,2.51,.25)*1.0
TX=(px[:,None]+ptx[:,None]*o*A[:,8,None]).ravel(); TY=(py[:,None]+pty[:,None]*o*A[:,8,None]).ravel(); TZ=np.repeat(pz,len(o)); TDX=np.repeat(ptx,len(o)); TDY=np.repeat(pty,len(o)); TT=cKDTree(np.c_[TX,TY])
CLR=1.68
# ---------------------------------------------------------------- road crossings under the line
d_,i_=TT.query(np.c_[q['x'],q['y']],distance_upper_bound=3.); ok=np.isfinite(d_); j=np.flatnonzero(ok); j=j[(~q['br'][j])&(TZ[i_[j]]-.238-q['z'][j]>2.5)]
def clusters(P,r):
    from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
    pr=cKDTree(P).query_pairs(r,output_type='ndarray'); return connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(len(P),len(P))),directed=False)
nc,lab=clusters(np.c_[q['x'][j],q['y'][j]],14.)
CROSS=[j[lab==c] for c in range(nc)]
underZ=lambda x,y,top:any(q['z'][k]<top-2 and not q['br'][k] and math.hypot(x-q['x'][k],y-q['y'][k])<q['hw'][k]+1.5 for k in RT.query_ball_point((x,y),9.))
# ---------------------------------------------------------------- mesh helpers
def strip(m,mat,L,R,up,uv=None,col=None,uv1z=None,nl=None,nr=None):
    """quads between two lines of points; faces look towards 'up' (vector or (n,3))"""
    L=np.asarray(L,float); R=np.asarray(R,float); n=len(L); P=np.concatenate([L,R]); i=np.arange(n-1); F=np.concatenate([np.stack([i,i+n,i+n+1],1),np.stack([i,i+n+1,i+1],1)])
    a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; k=np.cross(b-a,c-a); U=np.broadcast_to(np.asarray(up,float),(n,3)); U=np.concatenate([U,U]); flip=(k*U[F[:,0]]).sum(1)<0; F[flip]=F[flip][:,::-1]
    if uv is None:
        s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); w=np.linalg.norm(R-L,axis=1); uv=np.concatenate([np.stack([s,0*s],1),np.stack([s,w],1)])
    z=P[:,2]; u1=np.stack([np.full(2*n,2.) if uv1z is None else uv1z,np.full(2*n,9.)],1)
    C=None
    if col is not None: C=np.broadcast_to(np.asarray(col,float),(2*n,4))
    N=None
    if nl is not None: N=np.concatenate([np.broadcast_to(np.asarray(v,float),(n,3)) for v in(nl,nr)]); N=N/np.linalg.norm(N,axis=1)[:,None]
    m.add(mat,P,F,uv,u1,C,N)
def V(p,z): return np.c_[p,z]
GL=GLB(); TRIS={}
def emit(name,m):
    L=m.merged(); GL.add(name,L); TRIS[name]=m.tris()
# ---------------------------------------------------------------- platforms
R_=pq('infrastructure',"select geometry,names.primary from $T where class='platform'"); polys=[]
for g,nm in R_:
    k,v=wkb(g)
    if k!='P': continue
    p=ll2xy(v[0][0]); c=p.mean(0); e=np.ptp(p,axis=0).max()
    if e<60: continue
    if np.hypot(*(c-[-2730,-230]))<220: polys.append(('central',p))
    elif np.hypot(*(c-[1265,295]))<150: polys.append(('junction',p))
# Padil: no outline, make one beside the track
def walk(start,d,length,step=1.,straight=.95):
    p=np.array(start,float); d=np.array(d,float); d/=np.linalg.norm(d); out=[]; zz=[]
    for _ in range(int(length/step)+1):
        g=p+d*step if out else p; I=np.array(TT.query_ball_point(g,1.3),int)
        if len(I)==0: break
        I=I[np.abs(TDX[I]*d[0]+TDY[I]*d[1])>straight]
        if len(I)==0: break
        n=np.array([d[1],-d[0]]); lat=(TX[I]-g[0])*n[0]+(TY[I]-g[1])*n[1]; lon=(TX[I]-g[0])*d[0]+(TY[I]-g[1])*d[1]; k=np.argmin(np.abs(lat)+.3*np.abs(lon)); i=I[k]
        new=g+n*lat[k]
        if out:
            nd=new-p; nd/=np.linalg.norm(nd); d=.6*d+.4*nd; d/=np.linalg.norm(d)
        p=new; out.append(p.copy()); zz.append(TZ[i])
    return np.array(out).reshape(-1,2),np.array(zz)
def both(seed,half):
    i=TT.query(seed)[1]; d=np.array([TDX[i],TDY[i]]); s=(TX[i],TY[i]); a,za=walk(s,d,half); b,zb=walk(s,-d,half); return np.concatenate([b[::-1],a[1:]]),np.concatenate([zb[::-1],za[1:]])
pl,_=both((2792,1281),75.)
t=np.gradient(pl,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[t[:,1],-t[:,0]]
best=None
for s in(1,-1):
    crowd=sum(len(TT.query_ball_point(p+s*n*5.,2.)) for p,n in zip(pl[::5],nn[::5]))
    if best is None or crowd<best[0]: best=(crowd,s)
s=best[1]; polys.append(('padil',np.concatenate([pl+s*nn*1.0,(pl+s*nn*7.5)[::-1]])))
def scan(poly):
    c=poly.mean(0); w,v=np.linalg.eigh(np.cov((poly-c).T)); d=v[:,1]; d=d if d[1]+d[0]*.01>0 else -d; n=np.array([d[1],-d[0]])
    U=(poly-c)@d; Vv=(poly-c)@n; us=np.arange(U.min()+.3,U.max()-.3,2.); rows=[]; prev=None
    U2,V2=np.roll(U,-1),np.roll(Vv,-1)
    for u in us:
        k=(U<=u)!=(U2<=u); xs=np.sort(Vv[k]+(u-U[k])/(U2[k]-U[k])*(V2[k]-Vv[k]))
        best=None
        for a,b in zip(xs[::2],xs[1::2]):
            vv=np.arange(a,b,.05)
            if len(vv)<8: continue
            P=c+u*d+vv[:,None]*n; dd,_=TT.query(P); good=(dd>CLR)&~BR[cell(P[:,0],P[:,1])]
            e=np.flatnonzero(np.diff(np.r_[False,good,False].astype(int)))
            for s0,s1 in zip(e[::2],e[1::2]):
                iv=(vv[s0],vv[s1-1]); wd=iv[1]-iv[0]
                if wd<1.6: continue
                score=wd+(5 if prev is not None and min(iv[1],prev[1])-max(iv[0],prev[0])>1. else 0)
                if best is None or score>best[0]: best=(score,iv)
        prev=None if best is None else best[1]; rows.append(prev)
    runs=[];cur=[]
    for u,r in zip(us,rows):
        if r is None or(cur and min(r[1],cur[-1][2])-max(r[0],cur[-1][1])<1.):
            if cur: runs.append(cur)
            cur=[]
        if r is not None: cur.append((u,r[0],r[1]))
    if cur: runs.append(cur)
    return c,d,n,[np.array(r) for r in runs if len(r)>=9]
def narrow(x,lo):
    """smooth an edge only inwards, so it never comes nearer a track"""
    f=uniform_filter1d(median_filter(x,7,mode='nearest'),5,mode='nearest'); return np.maximum(x,f) if lo else np.minimum(x,f)
RUNS=[]; stats=dict(buried=0,stations=0)
NOISEp=lambda P,s:.5+.5*np.sin(P[:,0]*s+np.sin(P[:,1]*s*.7)*2)*np.cos(P[:,1]*s*1.3+P[:,0]*.11)
pc={}
for st,poly in polys:
    c,d,n,runs=scan(poly); pc[st]=pc.get(st,0)+1
    for ri,r in enumerate(runs):
        u,a,b=r.T; a=narrow(a,True); b=narrow(b,False); m_=len(u)
        P0=c+u[:,None]*d+a[:,None]*n; P1=c+u[:,None]*d+b[:,None]*n
        zr=[];has=[]
        for P,sg in((P0,-1),(P1,1)):
            dd,ii=TT.query(P); h=dd<3.2; zz=np.full(m_,np.nan); ddd,iii=TT.query(P,distance_upper_bound=12.); f=np.isfinite(ddd); zz[f]=TZ[iii[f]]; zr.append(zz); has.append(h.mean()>.4)
        both_=np.where(np.isnan(zr[0]),zr[1],zr[0]); zr[0]=both_; zr[1]=np.where(np.isnan(zr[1]),zr[0],zr[1])
        for k in(0,1):
            bad=np.isnan(zr[k]); zr[k][bad]=np.interp(u[bad],u[~bad],zr[k][~bad]); zr[k]=uniform_filter1d(median_filter(zr[k],9,mode='nearest'),9,mode='nearest')
        # which side the trains are on: a face without a near track copies the height of the other
        if has[0] and not has[1]: zr[1]=zr[0].copy()
        if has[1] and not has[0]: zr[0]=zr[1].copy()
        L=u[-1]-u[0]; rl=12. if L>60 else 6.; dist=np.minimum(u-u[0],u[-1]-u); ramp=np.clip(1-dist/rl,0,1)
        z0,z1=zr[0]+.76-.84*ramp,zr[1]+.76-.84*ramp
        zb=[]
        for P,zt,zrr in((P0,z0,zr[0]),(P1,z1,zr[1])):
            g=np.minimum(zg(P[:,0],P[:,1]),zrr-.6)-.15; cr=np.array([underZ(p[0],p[1],t_) for p,t_ in zip(P,zt)]); zb.append(np.where(cr,zt-.9,g))
        mid=(P0+P1)/2; zm=(z0+z1)/2; W=b-a
        gm=zg(mid[:,0],mid[:,1]); stats['buried']+=int((gm>zm).sum()); stats['stations']+=m_
        R=dict(st=st,pi=pc[st],u=u,a=a,b=b,c=c,d=d,n=n,mid=mid,z=zm,zrail=(zr[0]+zr[1])/2,W=W,has=has,ramp=ramp,L=L,z0=z0,z1=z1); RUNS.append(R)
        dirn=np.r_[n,0]
        for ch,s0 in enumerate(range(0,m_-1,100)):
            s=slice(s0,min(s0+101,m_)); m=MB(1); k=np.arange(m_)[s]
            def pt(off,side,dz=0.,sl=s):
                """point 'off' metres in from edge 'side'"""
                base=P0 if side==0 else P1; sgn=1 if side==0 else -1; w=W[sl]; o=np.minimum(off,w/2) if np.ndim(off)==0 else off; t_=o/w; zz=z0[sl]*(1-t_)+z1[sl]*t_ if side==0 else z1[sl]*(1-t_)+z0[sl]*t_
                return np.c_[base[sl]+np.broadcast_to(sgn*o,w.shape)[:,None]*n,zz+dz]
            for side in(0,1):
                out=-dirn if side==0 else dirn; E0=(P0 if side==0 else P1)[s]; zt=(z0 if side==0 else z1)[s]; zz=zb[side][s]; inn=-out
                ins=lambda o_:E0+inn[:2]*o_
                # face wall under the coping, dark stain low down
                strip(m,'Bridge_Concrete',V(ins(.07),zz),V(ins(.07),zt-.13),out,col=(.45,0,0,1))
                strip(m,'P_Concrete',V(ins(.07),zt-.13),V(ins(0),zt-.13),(0,0,-1),col=(.25,0,0,1))
                strip(m,'P_Concrete',pt(0,side,-.035),pt(.6,side,-.035),(0,0,1),col=(.08,0,0,1))       # dark bed seen in the joints
                train=has[side]
                # coping stones 1 m long with chamfers and 12 mm joints
                zf=lambda P_:P_
                for i in range(len(k)-1):
                    for h in(0,1):
                        t0=h*.5+.003; t1=(h+1)*.5-.003
                        def lp(off,dz,t):
                            p0=pt(off,side,dz)[i]; p1=pt(off,side,dz)[i+1]; return p0*(1-t)+p1*t
                        tone=float(rg.uniform(.45,.85)); col=(tone,0,0,1)
                        T0_,T1_=lp(.015,0,t0),lp(.015,0,t1); I0,I1=lp(.59,0,t0),lp(.59,0,t1); F0,F1=lp(0,-.015,t0),lp(0,-.015,t1); B0,B1=lp(0,-.13,t0),lp(0,-.13,t1)
                        strip(m,'P_Concrete',[T0_,T1_],[I0,I1],(0,0,1),col=col); strip(m,'P_Concrete',[F0,F1],[T0_,T1_],out+[0,0,1],col=col,nl=out,nr=(0,0,1)); strip(m,'P_Concrete',[B0,B1],[F0,F1],out,col=col)
                        strip(m,'P_Concrete',[B0,F0],[B0+inn*.03,T0_-[0,0,.035]],-np.r_[d,0],col=col); strip(m,'P_Concrete',[B1,F1],[B1+inn*.03,T1_-[0,0,.035]],np.r_[d,0],col=col)
                wm=W[s].min()
                if train and(side==0 or wm>3.2 or not has[0]):
                    wc=.62+.14*NOISEp(E0,.9); col=np.tile(np.c_[wc,wc,wc*.95,0*wc+1],(2,1))
                    strip(m,'P_Paint',pt(.03,side,.004),pt(.13,side,.004),(0,0,1),col=col)
                    yc=.75+.3*NOISEp(E0,1.7); col=np.tile(np.c_[.66*yc,.43*yc,.02*yc,0*yc+1],(2,1))
                    if wm>2.4:
                        strip(m,'P_Paint',pt(.74,side,.004),pt(1.06,side,.004),(0,0,1),col=col)
                        for bx in(.765,.84,.915,.99):
                            l0,l1=pt(bx,side,.004),pt(bx+.012,side,.010); l2,l3=pt(bx+.033,side,.010),pt(bx+.045,side,.004)
                            for x0,x1 in((l0,l1),(l1,l2),(l2,l3)): strip(m,'P_Paint',x0,x1,(0,0,1),col=col)
            # paved top in four bands, worn in the middle
            w=W[s]; inner=np.minimum(.6,w*.4)
            off=[inner,inner+(w-2*inner)*.22,w*.5,w-inner-(w-2*inner)*.22,w-inner]
            def top(o_):
                t_=o_/w; return np.c_[P0[s]+o_[:,None]*n,z0[s]*(1-t_)+z1[s]*t_]
            for bi in range(4):
                L0,L1=top(off[bi]),top(off[bi+1]); P2=np.concatenate([L0,L1]); wear=np.clip(.15+.75*NOISEp(P2,.23+bi*.07)*NOISEp(P2,.05)+(.15 if bi in(1,2) else 0),0,1); col=np.c_[np.full(len(P2),.72),0*wear,0*wear,wear]
                uu=np.tile(u[s],2); vv=np.r_[off[bi],off[bi+1]]; strip(m,'Footpath',L0,L1,(0,0,1),uv=np.c_[uu,vv],col=col)
            # end walls
            for end,i in((-1,0),(1,m_-1)):
                if i<s.start or i>=s.stop: continue
                strip(m,'Bridge_Concrete',[[*P0[i],zb[0][i]],[*P1[i],zb[1][i]]],[[*P0[i],z0[i]-.035],[*P1[i],z1[i]-.035]],np.r_[d*end,0],col=(.4,0,0,1))
            emit(f'SM_Station_Platform_{st}_{pc[st]}{chr(97+ri)}{ch:02d}',m)
print('platforms: runs',len(RUNS),[(r['st'],int(r['L']),round(float(np.median(r['W'])),1),r['has']) for r in RUNS],'ground above top %d of %d'%(stats['buried'],stats['stations']))
# ---------------------------------------------------------------- bridges over roads
def beam(m,mat,p0,p1,x0,x1,z0,z1,col=None):
    """box running from p0 to p1 (xyz of its reference line); x to the right, z relative"""
    m.beam(mat,p0,p1,(-x1,-x0),z0,z1,col=col); q_=m.d[mat][-1]; m.d[mat][-1]=(*q_[:3],np.tile((2.,9.),(len(q_[0]),1)),*q_[4:])
BD=np.fromfile(OUT+'inst/rail_deck.bin','<f4').reshape(-1,10); BDT=cKDTree(np.c_[BD[:,0]/100,-BD[:,1]/100]); XINFO=[];
steel=(.09,.12,.13,1); rust=(.13,.07,.045,1)
for ci,k in enumerate(sorted(CROSS,key=lambda k:q['x'][k].mean())):
    cx,cy=q['x'][k].mean(),q['y'][k].mean(); hw=float(np.median(q['hw'][k])); foot=hw<1.2
    I=np.array(TT.query_ball_point((cx,cy),34.),int)
    dd,ir=RT.query(np.c_[TX[I],TY[I]],distance_upper_bound=12.)
    # track points that are over this road
    on=np.zeros(len(I),bool)
    near=cKDTree(np.c_[q['x'][k],q['y'][k]]); dn,ni=near.query(np.c_[TX[I],TY[I]]); on=(dn<max(hw,1.1)+.3)&(TZ[I]-q['z'][k][ni]>2.4)
    I=I[on]
    if len(I)<3: continue
    # one group per track = same side offset from the common direction
    g0=np.array([TDX[I[0]],TDY[I[0]]]); tt=np.c_[TDX[I],TDY[I]]; tt*=np.sign(tt@g0)[:,None]; g0=tt.mean(0); g0/=np.linalg.norm(g0)
    off=(TX[I]-cx)*g0[1]-(TY[I]-cy)*g0[0]; so=np.argsort(off); lb=np.zeros(len(I),int); lb[so]=np.cumsum(np.r_[0,np.diff(off[so])>1.2]); nt=lb.max()+1; TR=[]
    for c_ in range(nt):
        J=I[lb==c_]
        if len(J)<3: continue
        P=np.c_[TX[J],TY[J]]; c0=P.mean(0); w,v=np.linalg.eigh(np.cov((P-c0).T)); t=v[:,1]
        if TR and t@TR[0]['t']<0: t=-t
        s=(P-c0)@t; zz=np.polyfit(s,TZ[J],1) if np.ptp(s)>1 else (0,TZ[J].mean())
        TR.append(dict(t=t,c=c0,s0=s.min(),s1=s.max(),zf=zz))
    if not TR: continue
    t=TR[0]['t']; nx=np.array([t[1],-t[0]]); C=np.array([cx,cy])
    for T in TR:
        L=max(T['s1']-T['s0'],2*hw)+4.; mid=T['c']+T['t']*(T['s0']+T['s1'])/2; T['L']=L; T['mid']=mid
        T['u0']=(mid-C)@t-L/2; T['u1']=(mid-C)@t+L/2; T['v']=(mid-C)@nx
        T['z']=lambda u,T=T:float(np.polyval(T['zf'],(C+t*u+nx*T['v']-T['c'])@T['t']))
        T['conc']=bool(BDT.query_ball_point(mid,4.))
    TR.sort(key=lambda T:T['v']); m=MB(2)
    for T in TR:
        for end,key in((-1,'u0'),(1,'u1')):
            top=T['z'](T[key])-2.
            def onroad(u):
                for du in(-.7,0,.7):
                    for dv in(-2.3,-1.,0,1.,2.3):
                        p=C+t*(u+end*.1+du)+nx*(T['v']+dv)
                        if any(q['z'][r_]<top and not q['br'][r_] and math.hypot(p[0]-q['x'][r_],p[1]-q['y'][r_])<q['hw'][r_] for r_ in RT.query_ball_point(p,7.)): return True
                return False
            for sh in np.arange(0,10.1,.5):
                if not onroad(T[key]+end*sh): T[key]+=end*sh; break
        T['L']=T['u1']-T['u0']
    for ti,T in enumerate(TR):
        u0,u1=T['u0'],T['u1']; v=T['v']; drop=1.10 if T['conc'] else .80
        p=lambda u:np.r_[C+t*u+nx*v,T['z'](u)-drop]
        a,b=p(u0),p(u1); T['gb']=min(a[2],b[2])-.93
        for gx in(-1.25,1.25):
            beam(m,'P_Paint',a,b,gx-.012,gx+.012,-.88,0,steel)
            beam(m,'P_Paint',a,b,gx-.16,gx+.16,-.035,0,steel); beam(m,'P_Paint',a,b,gx-.16,gx+.16,-.915,-.88,rust)
            out=1 if gx>0 else -1
            for u in np.linspace(u0+.15,u1-.15,int((u1-u0)/1.2)+2):
                beam(m,'P_Paint',p(u-.008),p(u+.008),min(gx,gx+out*.13),max(gx,gx+out*.13),-.88,-.035,steel)
                for zz in(-.12,-.34,-.56,-.78): beam(m,'P_Rust',p(u-.04),p(u+.04),gx+out*.012,gx+out*.028,zz-.014,zz+.014) if False else None
        for u in np.linspace(u0+.3,u1-.3,int((u1-u0)/1.5)+2): beam(m,'P_Paint',p(u-.07),p(u+.07),-1.24,1.24,-.62,-.30,steel)
        beam(m,'P_Paint',a,b,-.9,-.86,-.62,-.55,rust); beam(m,'P_Paint',a,b,.86,.9,-.62,-.55,rust)
        if not T['conc']:
            beam(m,'P_Paint',a,b,-2.0,2.0,.0,.02,rust)                                                   # deck plate under the ballast
            for sd,nb in((-1,TR[ti-1] if ti>0 else None),(1,TR[ti+1] if ti+1<len(TR) else None)):
                if nb is not None and abs(nb['v']-v)<6.6: continue
                w0,w1=sorted([sd*2.40,sd*3.25]); beam(m,'P_Galv',a,b,w0,w1,.02,.05,(.5,0,0,1))
                for u in np.linspace(u0+.1,u1-.1,int((u1-u0)/1.5)+2):
                    beam(m,'P_Paint',p(u-.04),p(u+.04),min(sd*1.25,sd*3.25),max(sd*1.25,sd*3.25),-.09,.02,steel)
                    beam(m,'P_Galv',p(u-.025),p(u+.025),sd*3.2-.025,sd*3.2+.025,.05,1.12,(.5,0,0,1))
                for zz in(.60,1.09): beam(m,'P_Galv',a,b,sd*3.2-.022,sd*3.2+.022,zz,zz+.045,(.5,0,0,1))
    # abutments: one skewed wall at each end under all tracks
    blocked=0
    for end,key in((-1,'u0'),(1,'u1')):
        vs=[T['v'] for T in TR]; us=[T[key] for T in TR]
        if len(TR)>1 and np.ptp(vs)>2:
            sk=np.polyfit(vs,us,1)[0]
        else: sk=0.
        nodes=[(vs[0]-2.2,us[0]-2.2*sk,TR[0])]+[(T['v'],T[key],T) for T in TR]+[(vs[-1]+2.2,us[-1]+2.2*sk,TR[-1])]
        for (v0,a0,T0),(v1,a1,T1) in zip(nodes,nodes[1:]):
            if v1-v0<.05: continue
            top=min(T0['gb'],T1['gb'])
            e0=C+t*(a0+end*.1)+nx*v0; e1=C+t*(a1+end*.1)+nx*v1
            samp=[e0+(e1-e0)*f for f in np.linspace(0,1,5)]
            zr=min(float(q['z'][k].min()),min(float(zg(s_[0],s_[1])) for s_ in samp))
            hit=any((math.hypot(s_[0]-q['x'][r_],s_[1]-q['y'][r_])<q['hw'][r_]-.2 and q['z'][r_]<top-1.5) for s_ in samp for r_ in RT.query_ball_point(s_,7.))
            blocked+=hit
            a3=np.r_[e0,0]; b3=np.r_[e1,0]
            beam(m,'Bridge_Concrete',a3,b3,-.6,.6,zr-.8,top-.28,(.45,0,0,1))
            beam(m,'P_Concrete',a3,b3,-.72,.72,top-.28,top,(.55,0,0,1))
        for T in TR:
            drop=1.10 if T['conc'] else .80; u=T[key]+end*.1
            for gx in(-1.25,1.25):
                zt=T['z'](T[key])-drop-.915; base=T['gb']; p0=C+t*(u-.2)+nx*(T['v']+gx); p1=C+t*(u+.2)+nx*(T['v']+gx)
                if zt-base>.02: beam(m,'P_Concrete',np.r_[p0,0],np.r_[p1,0],-.25,.25,base-.05,zt,(.5,0,0,1))
                beam(m,'P_Rust',np.r_[p0,0],np.r_[p1,0],-.19,.19,zt-.004,zt+.004)
    nm=f'SM_Rail_Bridge_{ci:02d}'; emit(nm,m); XINFO.append(dict(n=nm,x=round(float(cx)),y=round(float(cy)),tracks=len(TR),span=[round(float(T['L']),1) for T in TR],concrete=sum(T['conc'] for T in TR),abutment_on_road=int(blocked),road_z=round(float(q['z'][k].mean()),2),rail_z=round(float(np.mean([T['z'](0) for T in TR])),2)))
for x_ in XINFO: print('bridge',x_)
pz_=np.fromfile(OUT+'inst/pier_rail.bin','<f4').reshape(-1,10)
for r in pz_:
    p=(r[0]/100,-r[1]/100); hit=[r_ for r_ in RT.query_ball_point(p,8.) if math.hypot(p[0]-q['x'][r_],p[1]-q['y'][r_])<q['hw'][r_]+.7 and q['z'][r_]<r[2]/100-3]
    if hit: print('pier_rail on road at',np.round(p,1))
GL.save(OUT+'glb/stations.glb')
# ---------------------------------------------------------------- copies: the parts
G2=GL; PARTS={}
def part(name,m):
    L=m.merged(); GL.add(name,L); PARTS[name]=m.tris()
def P_(m,c,B,mat='P_Paint',**k): m.boxes(mat,B,col=c,**k)
PI=math.pi
green=(.035,.13,.09,1); cream=(.62,.55,.38,1); dark=(.05,.055,.06,1); stee=(.40,.42,.43,1); wood=(.20,.09,.035,1); red=(.35,.03,.02,1); blue=(.015,.055,.22,1); yel=(.75,.48,.02,1); white=(.7,.7,.66,1)
def chbox(m,mat,x0,x1,y0,y1,z0,z1,col,c=.008,**k):
    """box with rounded edges"""
    m.boxes(mat,[(x0,x1,y0,y1,z0,z1)],col=col,r=c,**k)
def foot(m,x,y,z,w=.15,h=.012,mat='P_Paint',col=None,bolt=.009,bm='P_Galv',bc=None):
    """foot plate with four nuts on their bolts"""
    m.boxes(mat,[(x-w,x+w,y-w,y+w,z,z+h)],col=col,r=.003)
    for sx in(-1,1):
        for sy in(-1,1): m.lathe(bm,(x+sx*(w-.035),y+sy*(w-.035),z+h),[(bolt*1.7,0),(bolt*1.7,.003),(0,.003)],12,bc); m.lathe(bm,(x+sx*(w-.035),y+sy*(w-.035),z+h+.003),[(bolt*1.5,0),(bolt*1.5,.012),(bolt*.8,.013),(bolt*.8,.026),(0,.027)],6,bc,soft=1)
# roof bay: 7 m wide, 6 m long along local y, central columns
m=MB(11); gal=(.33,.34,.34,1); chbox(m,'P_Paint',-.09,.09,-.09,.09,.17,3.65,green,.014,flat='tb'); chbox(m,'P_Concrete',-.24,.24,-.24,.24,-.05,.16,(.5,0,0,1),.025,flat='b'); foot(m,0,0,.16,.19,.014,'P_Paint',green,.010,'P_Paint',gal); chbox(m,'P_Paint',-.095,.095,-.095,.095,.176,.55,cream,.014,flat='tb')
for cx,cy in((1,0),(-1,0),(0,1),(0,-1)): m.hexa('P_Paint',[[[(cx*(.088+f*.085)-cy*q_,cy*(.088+f*.085)+cx*q_,.174+k_*(.15 if f==0 else .015)) for k_ in(0,1)] for q_ in(-.004,.004)] for f in(0,1)],.0015,col=green)
m.tube('P_Paint',[(0,.13,3.60),(0,.13,3.2),(0,.115,3.0),(0,.115,.30),(0,.16,.22),(0,.26,.17)],.032,14,gal,bend=.08); [m.boxes('P_Paint',[(-.045,.045,.088,.120,z,z+.025)],col=gal,r=.002) for z in(.8,1.9,2.8)]
for sx in(-1,1):
    def arm(z0,z1,x0,x1,r=.045): m.cyl('P_Paint',(sx*x0,0,z0),(sx*x1,0,z1),r,8,col=green)
    arm(3.62,4.02,0.,3.35,.06); arm(2.75,3.82,.08,1.75,.04); arm(3.25,3.82,.9,1.75,.025); arm(3.55,3.62,0,3.3,.035)
    for xx in(.8,1.7,2.55,3.3): m.cyl('P_Paint',(sx*xx,0,3.56+xx*.018),(sx*xx,0,3.62+xx*.12),.02,6,col=green)
    m.boxes('P_Paint',[(*sorted((sx*.088,sx*.100)),-.075,.075,2.62,2.90)],col=green,r=.003); [m.bolt((sx*.100,y,z),(sx,0,0),.008,'P_Paint',green) for y in(-.05,.05) for z in(2.66,2.86)]; m.boxes('P_Paint',[(*sorted((sx*1.66,sx*1.84)),-.006,.006,3.74,3.86)],col=green,r=.002)
    for xx in(.35,1.4,2.45,3.3):                                                    # purlins as channels, held by small angles
        x=sx*xx; z=3.64+xx*.12; m.boxes('P_Paint',[(x-.035,x-.030,-3,3,z,z+.08),(x-.030,x+.035,-3,3,z+.075,z+.08),(x-.030,x+.035,-3,3,z,z+.005)],col=green,r=.0012); m.boxes('P_Paint',[(x-.045,x-.036,-.07,.07,z-.03,z+.06)],col=green,r=.002); [m.bolt((x-.045,y,z+.035),(-1,0,0),.006,'P_Paint',green) for y in(-.04,.04)]
    # corrugated sheet, both faces, in three sheets that lie over one another, screws with washers
    for q_,(ya,yb) in enumerate(((-3,-.98),(-1.0,1.02),(.98,3))):
        ys=np.linspace(ya,yb,int(round((yb-ya)/.2))*8+1); xs=np.linspace(0,3.5,5); gx,gy=np.meshgrid(xs,ys); gz=3.73+gx*.12+.022*np.sin(gy*2*np.pi/.2)+.0025*(q_%2); Vv=np.stack([sx*gx,gy,gz+.006],-1); grid(m,'H_Sheet',Vv if sx>0 else Vv[:, ::-1],(.5,0,0,1),back=.0035)
    [m.lathe('P_Paint',(sx*xx,y,3.735+xx*.12+.026),[(.013,0),(.011,.003),(.006,.004),(.006,.009),(0,.010)],8,gal) for xx in(.35,1.4,2.45,3.3) for y in np.arange(-2.75,2.9,.6)]
    P_(m,cream,[tuple(sorted([sx*3.47,sx*3.52]))+(-3,3,4.02,4.16)]); m.beam('P_Paint',(sx*3.56,-3,4.02),(sx*3.56,3,4.05),.055,-.004,.0,col=gal); [m.beam('P_Paint',(sx*3.56+d_*.055,-3,4.02),(sx*3.56+d_*.055,3,4.05),.0032,.0,.075,col=gal) for d_ in(-1,1)]
    for yy in(-1.5,1.5):
        m.boxes('P_Paint',[(sx*1.1-.06,sx*1.1+.06,yy-.62,yy+.62,3.70,3.735)],col=white,r=.005); m.boxes('P_Paint',[(sx*1.1-.018,sx*1.1+.018,yy+e_*.60-.012,yy+e_*.60+.012,3.655,3.70) for e_ in(-1,1)],col=white); m.cyl('P_Light',(sx*1.1,yy-.58,3.68),(sx*1.1,yy+.58,3.68),.0165,12,col=(.75,.8,.72,1)); [m.cyl('P_Paint',(sx*1.1,yy+e_*.4,3.735),(sx*1.1,yy+e_*.4,3.735+.03+1.1*.12),.004,6,col=gal) for e_ in(-1,1)]
P_(m,green,[(-.06,.06,-3,3,3.56,3.66)]); m.boxes('P_Paint',[(-.075,.075,-3,3,3.722,3.727)],col=gal,r=.001); part('SM_Station_Roof',m)
# bench (seat faces -y)
m=MB(12)
for x in(-.82,0,.82):
    P_(m,dark,[(x-.025,x+.025,-.20,-.15,.012,.375),(x-.025,x+.025,.17,.22,.012,.375)],flat='tb'); m.hexa('P_Paint',[[[(x+u*.025,yy+(.0 if k_==0 else .045),.415 if k_==0 else .90) for k_ in(0,1)] for yy in(.172,.212)] for u in(-1,1)],.004,flat='b',col=dark); P_(m,dark,[(x-.025,x+.025,-.225,.222,.375,.415),(x-.018,x+.018,-.15,.17,.10,.13)]); P_(m,dark,[(x-.012,x+.012,-.15,.17,.345,.375)])
    for y in(-.175,.195): foot(m,x,y,0,.062,.010,'P_Paint',stee,.006)
    for y in(-.1775,-.0775,.0225,.1225): [m.lathe('P_Galv',(x+q_,y,.4555),[(.0085,0),(.0075,.002),(0,.0032)],8) for q_ in((0,) if x==0 else (-.012,))]
    for z,y in((.607,.2105),(.737,.2215),(.867,.233)): m.lathe('P_Galv',(x,y-.0235,z),[(.0085,0),(.0075,.002),(0,.0032)],8,ax=(0,-1,0))
for k_,y in enumerate((-.22,-.12,-.02,.08)): chbox(m,'P_Wood',-.9,.9,y,y+.085,.42,.455,(.45+.1*k_%1,0,0,1),.008)
for z,y in((.56,.188),(.69,.199),(.82,.211)): m.hexa('P_Wood',[[[(xx,y+yy+k_*.0088,z+k_*.095) for k_ in(0,1)] for yy in(0,.027)] for xx in(-.9,.9)],.007,col=(.5,0,0,1))
for x in(-.88,.88): m.tube('P_Paint',[(x,-.195,.415),(x,-.195,.60),(x,-.17,.632),(x,.12,.632),(x,.205,.625)],.0165,12,dark,bend=.05)
part('SM_Station_Bench',m)
# lamp post with two arms (arms along x)
m=MB(13); chbox(m,'P_Concrete',-.18,.18,-.18,.18,-.05,.12,(.5,0,0,1),.022,flat='b'); foot(m,0,0,.12,.145,.012,'P_Galv',None,.008); m.lathe('P_Galv',(0,0,.13),[(.092,0),(.088,.02),(.078,.05),(.075,.055),(.062,2.27),(.070,2.275),(.070,2.35),(.060,2.36),(.045,4.57),(.055,4.58),(.055,4.66),(.040,4.69),(.018,4.70),(.018,4.73),(.030,4.75),(.022,4.785),(0,4.79)],18)
P_(m,dark,[(-.045,.045,-.088,-.066,.55,.85)],r=.004); m.cyl('P_Galv',(.028,-.091,.70),(.028,-.086,.70),.008,10); m.lathe('P_Paint',(0,0,1.30),[(.0705,0),(.0725,.002),(.0725,.16),(.0705,.162)],18,(.55,.42,.05,1))
for sx in(-1,1):
    m.tube('P_Galv',[(sx*.04,0,4.55),(sx*.30,0,4.87),(sx*.60,0,4.985),(sx*.95,0,5.0)],.026,14,bend=.25); m.tube('P_Galv',[(sx*.045,0,4.33),(sx*.26,0,4.60),(sx*.34,0,4.86)],.009,8,bend=.12); m.ring('P_Galv',(sx*.33,0,4.885),.030,.006,(.8,0,.5),14,5)
    a_,b_=sorted((sx*.9,sx*1.35)); G=[]                                               # flat housing, rounder on top, light below
    for f,hw,zt in((0.,.045,5.022),(.05,.085,5.036),(.2,.115,5.042),(.45,.12,5.038),(.8,.115,5.026),(.96,.095,5.012),(1.,.075,5.0)): G.append([(sx*(.9+.45*f),yy*hw,zz) for yy,zz in((-1.,4.952),(-1.,zt-.03),(-.8,zt-.008),(0,zt),(.8,zt-.008),(1.,zt-.03),(1.,4.952))])
    grid(m,'P_Paint',G if sx<0 else [g_[::-1] for g_ in G],dark); Pp=np.array([g_[0] for g_ in G]+[g_[-1] for g_ in G[::-1]]); m.put('P_Paint',Pp,[(0,i,i+1) for i in range(1,len(Pp)-1)],(0,0,-1),dark); [m.put('P_Paint',np.array(q_),[(0,i,i+1) for i in range(1,6)],(d_,0,0),dark) for q_,d_ in((G[0],-sx),(G[-1],sx))]
    P_(m,(1.,.82,.55,1),[(min(sx*.96,sx*1.3),max(sx*.96,sx*1.3),-.085,.085,4.925,4.952)],mat='P_Light',r=.006); P_(m,dark,[(min(sx*.945,sx*1.315),max(sx*.945,sx*1.315),*yy,4.93,4.956) for yy in((-.097,-.086),(.086,.097))])
part('SM_Station_Lamp',m)
# water tap stand
m=MB(14); chbox(m,'P_Concrete',-.75,.75,-.40,.40,-.05,.09,(.45,0,0,1),.018,flat='b'); chbox(m,'P_Concrete',-.62,.62,-.12,.12,.09,1.35,(.6,0,0,1),.015,flat='tb'); chbox(m,'P_Concrete',-.66,.66,-.17,.17,1.35,1.42,(.7,0,0,1),.018)
for sy in(-1,1):
    Y=lambda a,b:tuple(sorted((sy*a,sy*b)))
    for i in range(9): m.boxes('P_Paint',[(-.612+i*.136+.0015,-.612+(i+1)*.136-.0015,*Y(.12,.1265),z+.0015,z+.1345) for z in(.62,.7565)],col=(.62,.64,.62,1),r=.0014)              # glazed tiles behind the taps
    P_(m,blue,[(-.64,.64,*Y(.119,.135),1.0,1.33)],r=.004); m.boxes('P_Paint',[(x-.14,x+.14,*Y(.135,.142),1.07,1.26) for x in(-.3,.3)],col=white,r=.002); [m.lathe('P_Galv',(x,sy*.135,z),[(.009,0),(.007,.004),(0,.005)],8,ax=(0,sy,0)) for x in(-.60,.60) for z in(1.04,1.29)]
    # basin with a rim and a sloping bottom, drain pipe
    chbox(m,'P_Concrete',-.62,.62,*Y(.12,.38),.50,.535,(.55,0,0,1),.010); m.boxes('P_Concrete',[(-.62,.62,*Y(.335,.38),.535,.625),(-.62,-.575,*Y(.12,.335),.535,.625),(.575,.62,*Y(.12,.335),.535,.625)],col=(.6,0,0,1),r=.010,flat='b'); m.boxes('P_Galv',[(-.62,.62,*Y(.378,.386),.60,.625)],r=.002); m.lathe('P_Galv',(-.45,sy*.24,.535),[(.035,0),(.035,.003),(.028,.0035),(.012,.0015),(0,.0015)],16); m.tube('P_Galv',[(-.45,sy*.24,.50),(-.45,sy*.24,.34),(-.45,sy*.15,.24),(-.45,sy*.15,.09)],.021,12,bend=.06); m.boxes('P_Concrete',[(x-.03,x+.03,*Y(.12,.30),.36,.50) for x in(-.25,.35)],col=(.5,0,0,1),r=.008,flat='t')
    m.cyl('P_Galv',(-.60,sy*.139,.93),(.60,sy*.139,.93),.0125,12)
    for x in(-.4,0,.4):                                                              # brass bib taps
        m.lathe('P_Galv',(x,sy*.127,.92),[(.026,0),(.024,.006),(.014,.010),(.014,.055),(.019,.058),(.019,.078),(.013,.082),(.013,.10),(0,.10)],14,ax=(0,sy,0)); m.tube('P_Galv',[(x,sy*.215,.92),(x,sy*.245,.918),(x,sy*.252,.895),(x,sy*.252,.868)],[.0125,.0125,.011,.0125],12); m.lathe('P_Galv',(x,sy*.195,.930),[(.013,0),(.013,.012),(.0065,.016),(.0065,.034),(0,.035)],12); m.boxes('P_Paint',[(x-.034,x+.034,*Y(.189,.201),.960,.968)],col=red,r=.0025); m.lathe('P_Paint',(x,sy*.195,.956),[(.011,0),(.011,.014),(0,.015)],10,red)
    m.cyl('P_Galv',(-.60,sy*.139,.93),(-.60,sy*.139,.09),.0125,12)
part('SM_Station_Tap',m)
# dustbins (green and blue on a frame)
m=MB(15)
for x,c in((-.26,(.02,.2,.06,1)),(.26,blue)):
    m.lathe('P_Plastic',(x,0,.16),[(0,0),(.155,0),(.168,.010),(.176,.10),(.182,.105),(.182,.125),(.178,.13),(.199,.60),(.213,.605),(.213,.655),(.203,.66),(.195,.655),(.170,.03),(0,.028)],26,c); t=MB(1); dk=tuple(v*.75 for v in c[:3])+(1,)
    t.lathe('P_Plastic',(0,0,0),[(.216,0),(.219,.004),(.219,.026),(.205,.045),(.16,.078),(.09,.102),(.0,.110)],26,c); t.tube('P_Plastic',[(-.05,-.06,.092),(-.045,-.07,.125),(.045,-.07,.125),(.05,-.06,.092)],.009,8,dk,bend=.02); m.turned(t,R=rotx(-.0),o=(x,0,.818)); m.boxes('P_Plastic',[(x-.045,x+.045,.195,.235,.79,.835)],col=dk,r=.006); m.cyl('P_Galv',(x-.06,.222,.822),(x+.06,.222,.822),.007,10)
    m.boxes('P_Paint',[(x-.07,x+.07,-.2115,-.199,.60,.70)],col=(.62,.62,.58,1),r=.002); m.boxes('P_Paint',[(x-.05,x+.05,-.2130,-.2110,.655,.675),(x-.05,x+.02,-.2130,-.2110,.625,.638)],col=dark,flat='frlktb')
    for s_ in(-1,1): m.cyl('P_Galv',(x+s_*.185,0,.60),(x+s_*.232,0,.60),.011,12); m.lathe('P_Galv',(x+s_*.190,0,.60),[(.028,0),(.026,.006),(0,.006)],12,ax=(s_,0,0))
m.tube('P_Galv',[(-.50,.0,.012),(-.50,.0,.60),(-.50,.0,.66)],.019,14); m.tube('P_Galv',[(.50,.0,.012),(.50,.0,.66)],.019,14); m.cyl('P_Galv',(0,0,.012),(0,0,.66),.019,14); m.tube('P_Galv',[(-.50,.0,.60),(-.50,.20,.585),(.50,.20,.585),(.50,.0,.60)],.016,12,bend=.05); m.cyl('P_Galv',(-.50,0,.09),(.50,0,.09),.013,12); [foot(m,x,0,0,.065,.010,'P_Galv',None,.006) for x in(-.50,0,.50)]; part('SM_Station_Dustbin',m)
# clock on a hanging rod, two faces (+-y), rod reaches the roof
m=MB(16); m.cyl('P_Galv',(0,0,3.12),(0,0,3.66),.017,14); m.lathe('P_Galv',(0,0,3.60),[(.019,0),(.05,.02),(.055,.06),(0,.06)],18); m.lathe('P_Galv',(0,0,3.13),[(.030,0),(.030,.03),(.018,.04)],14); m.lathe('P_Paint',(0,-.095,2.85),[(.272,.012),(.276,.0),(.302,.0),(.312,.012),(.312,.040),(.306,.055),(.306,.135),(.312,.150),(.312,.178),(.302,.19),(.276,.19),(.272,.178)],44,dark,(0,1,0),soft=50)
for sy in(-1,1):
    m.cyl('P_Paint',(0,sy*.075,2.85),(0,sy*.084,2.85),.274,40,col=(.8,.8,.76,1),rim=.0005)
    for i in range(60):
        a=i*math.pi/30; r1=.262; r0=.225 if i%5==0 else .250; w_=.0055 if i%15==0 else .0038 if i%5==0 else .0014; u_=np.array([math.sin(a),0,math.cos(a)]); v_=np.array([math.cos(a),0,-math.sin(a)]); C_=np.array([0,sy*.0845,2.85]); Q_=np.array([C_+u_*r0-v_*w_,C_+u_*r0+v_*w_,C_+u_*r1+v_*w_,C_+u_*r1-v_*w_]); m.put('P_Paint',Q_,[(0,1,2),(0,2,3)],(0,sy,0),dark)
    for a,l,w_,y_ in((-math.pi/3,.14,.0085,.088),(math.pi/3,.21,.0055,.091)):
        u_=np.array([-sy*math.sin(a),0,math.cos(a)]); v_=np.array([u_[2],0,-u_[0]]); C_=np.array([0,sy*y_,2.85]); M_=np.stack([v_,u_,np.cross(v_,u_),C_],1); m.plate('P_Paint',[(-w_,-.045),(w_,-.045),(w_*.55,l),(-w_*.55,l)],-.001,.001,dark,M_)
    m.lathe('P_Paint',(0,sy*.088,2.85),[(.014,0),(.012,.007),(0,.008)],14,dark,(0,sy,0))
part('SM_Station_Clock',m)
# luggage trolley: frame, boards, bent handles, wheels with tyres, two of them turn; cases and a sack
m=MB(17); fc_=(.05,.09,.2,1); m.boxes('P_Paint',[(-.45+i*.15+.003,-.45+(i+1)*.15-.003,-.75,.75,.352,.38) for i in range(6)],col=(.16,.11,.07,1),r=.004); P_(m,fc_,[(x-.02,x+.02,-.75,.75,.29,.352) for x in(-.43,.43)]+[(-.41,.41,y-.02,y+.02,.29,.352) for y in(-.73,-.25,.25,.73)],r=.005,flat='rl')
for y,h_,s_ in((.735,1.02,1),(-.735,.76,-1)): m.tube('P_Galv',[(-.42,y,.30),(-.42,y+s_*.05,h_-.02),(-.42+.02,y+s_*.055,h_),(.42-.02,y+s_*.055,h_),(.42,y+s_*.05,h_-.02),(.42,y,.30)],.0165,12,bend=.09); m.cyl('P_Galv',(-.42,y+s_*.028,(h_+.30)/2+.05),(.42,y+s_*.028,(h_+.30)/2+.05),.011,10); m.cyl('P_Cable',(-.22,y+s_*.055,h_),(.22,y+s_*.055,h_),.0195,14)
for x in(-.43,.43):
    for y in(-.52,.52):
        m.lathe('P_Cable',(x-.035,y,.15),[(.095,0),(.128,.0),(.142,.008),(.150,.020),(.150,.050),(.142,.062),(.128,.070),(.095,.070)],26,ax=(1,0,0)); m.lathe('P_Galv',(x-.030,y,.15),[(.0,.0),(.03,.0),(.035,.018),(.085,.022),(.096,.004),(.096,.056),(.085,.038),(.035,.042),(.03,.060),(0,.060)],22,ax=(1,0,0)); m.boxes('P_Paint',[(x+q_*.048-.003,x+q_*.048+.003,y-.028,y+.028,.12,.285) for q_ in(-1,1)]+[(x-.051,x+.051,y-.04,y+.04,.279,.288)],col=dark,r=.0014); m.cyl('P_Galv',(x-.058,y,.15),(x+.058,y,.15),.008,10)
def case(cx,cy,z,w,d_,h_,col,a):
    t=MB(1); t.boxes('P_Paint',[(-w/2,w/2,-d_/2,d_/2,.02,h_)],col=col,r=.028); t.boxes('P_Paint',[(-w/2-.002,w/2+.002,-d_/2-.002,d_/2+.002,h_*.5-.004,h_*.5+.004)],col=(.03,.03,.03,1),r=.001); t.boxes('P_Paint',[(-w/2+.05+i*.06,-w/2+.062+i*.06,-d_/2-.004,d_/2+.004,.05,h_-.03) for i in range(int((w-.08)/.06))],col=tuple(v*.8 for v in col[:3])+(1,),r=.002); t.tube('P_Paint',[(-.08,-d_/2,h_*.62),(-.07,-d_/2-.035,h_*.62),(.07,-d_/2-.035,h_*.62),(.08,-d_/2,h_*.62)],.010,8,(.02,.02,.02,1),bend=.02); [t.boxes('P_Paint',[(sx*(w/2-.05)-.02,sx*(w/2-.05)+.02,sy*(d_/2-.05)-.02,sy*(d_/2-.05)+.02,0,.03)],col=(.02,.02,.02,1)) for sx in(-1,1) for sy in(-1,1)]; [t.boxes('P_Galv',[(sx*w*.3-.02,sx*w*.3+.02,-d_/2-.006,-d_/2+.002,h_*.5-.02,h_*.5+.03)],r=.002) for sx in(-1,1)]; m.turned(t,R=rotz(a),o=(cx,cy,z))
case(-.02,-.30,.38,.55,.42,.24,(.12,.05,.02,1),.06); case(.0,-.28,.62,.48,.36,.20,(.02,.08,.10,1),-.10); case(.03,.26,.38,.50,.42,.25,(.02,.02,.025,1),1.62)
G=[]
for f,r_,z in((0,0,0),(.0,.13,.0),(.1,.165,.04),(.3,.175,.13),(.6,.16,.25),(.8,.115,.33),(.9,.055,.365),(.94,.05,.385),(1.,.085,.43),(1.,.02,.42)): t_=np.linspace(0,2*np.pi,21); G.append(np.stack([r_*np.cos(t_)*(1+.05*np.sin(3*t_+z*9)),r_*.85*np.sin(t_)*(1+.05*np.cos(4*t_+z*7)),np.full(21,z)+.006*np.sin(5*t_)*(z>.02)],1))
t=MB(1); grid(t,'P_Paint',np.array(G),(.30,.21,.10,1)); m.turned(t,R=rotz(.4),o=(-.24,.44,.38)); part('SM_Station_Trolley',m)
# tea stall (counter faces -y)
m=MB(18); rd_=(.45,.06,.03,1); rk=(.30,.04,.02,1); JC=[tuple(rg.uniform(.05,.55,3))+(1,) for _ in range(22)]                    # (as many dice as before, so the places stay the same)
P_(m,(.05,.05,.05,1),[(-1.16,1.16,-.76,.78,0,.06)],flat='b'); P_(m,rd_,[(-1.2,1.2,-.8,-.72,.06,.98),(-1.2,-1.14,-.72,.8,.06,2.45),(1.14,1.2,-.72,.8,.06,2.45),(-1.14,1.14,.74,.8,.06,2.45)],flat='tb'); P_(m,rd_,[(-1.2+i*.6+.02,-.6+i*.6-.02,-.812,-.800,z0,z0+.03) for i in range(4) for z0 in(.10,.66)]+[(x_,x_+.03,-.812,-.800,.13,.66) for i in range(4) for x_ in(-1.2+i*.6+.02,-.6+i*.6-.05)],r=.003,skip='k')
m.boxes('P_Paint',[(sx*1.2-.0+(.0 if sx>0 else -.006),sx*1.2+(.006 if sx>0 else 0),-.70+i*.30,-.70+i*.30+.012,.10,2.40) for sx in(-1,1) for i in range(6)],col=rk,r=.002)
P_(m,yel,[(-1.2,1.2,-.812,-.80,.72,.86)],r=.003); P_(m,yel,[(-1.25,1.25,-.86,-.8,2.14,2.46)],r=.008); P_(m,(.72,.70,.62,1),[(-1.12,1.12,-.866,-.86,2.20,2.40)],r=.002,skip='k'); P_(m,rk,[(-1.25,1.25,-.868,-.86,z,z+.018) for z in(2.14,2.442)],skip='k'); chbox(m,'P_Paint',-1.3,1.3,-.95,-.66,.98,1.018,stee,.010); m.boxes('P_Galv',[(-1.3,1.3,-.958,-.95,.965,1.018)],r=.002)
ys=np.linspace(-1.05,.9,int(1.95/.075)*4+1); pf=np.array([0,0,.018,.018])[np.arange(len(ys))%4]; grid(m,'P_Paint',[[(x_,y_,2.545+z_-abs(x_)*.02) for x_ in(-1.35,-.5,.5,1.35)] for y_,z_ in zip(ys,pf)],(.07,.08,.09,1),back=.001); P_(m,(.07,.08,.09,1),[(-1.32,1.32,y_,y_+.04,2.46,2.52) for y_ in(-1.0,-.1,.82)]); P_(m,(.07,.08,.09,1),[(-1.355,1.355,-1.058,-1.05,2.47,2.57)],r=.002)
for x in(-1.16,1.16): m.cyl('P_Galv',(x,-.76,1.018),(x,-.76,2.45),.02,14); m.lathe('P_Galv',(x,-.76,1.018),[(.042,0),(.042,.005),(.022,.008)],16)
for q_,z in enumerate((1.25,1.7)):
    P_(m,(.2,.09,.04,1),[(-1.12,1.12,.55,.73,z,z+.03)]); P_(m,(.2,.09,.04,1),[(-1.12,1.12,.545,.555,z+.03,z+.055)]); [m.hexa('P_Paint',[[[(x_+u,yy,z-(.14 if yy>.6 else .02)*(1-k_)) for k_ in(0,1)] for yy in(.56,.735)] for u in(0,.02)],.003,col=(.2,.09,.04,1)) for x_ in(-1.0,0,.98)]
    for i,x in enumerate(np.arange(-1.0,1.01,.2)): c_=JC[q_*11+i]; m.lathe('P_Plastic',(x,.64,z+.03),[(0,0),(.060,0),(.066,.008),(.066,.165),(.060,.185),(.046,.195),(.046,.205)],16,c_); m.lathe('P_Galv',(x,.64,z+.225),[(.052,0),(.054,.004),(.054,.030),(.050,.034),(0,.036)],16)
# stove with two rings and a big kettle, boiler with tap, glasses in a wire stand, jars on the counter, a cup rack
P_(m,(.42,.43,.43,1),[(-1.0,-.42,-.62,-.10,.98+.04,1.09)],r=.010); P_(m,dark,[(-1.0+.03,-.45,-.628,-.62,1.035,1.075)],r=.003); [m.lathe('P_Paint',(x_,-.634,1.055),[(.017,0),(.015,.012),(0,.013)],12,dark,(0,-1,0)) for x_ in(-.86,-.56)]
for x_ in(-.86,-.56): m.lathe('P_Paint',(x_,-.35,1.09),[(.055,0),(.055,.012),(.040,.016),(0,.014)],16,dark); [m.boxes('P_Paint',[(x_+.02,x_+.115,-.354,-.346,1.09,1.112)],col=dark,r=.002) if i==0 else m.hexa('P_Paint',[[[(x_+math.cos(i*PI/2)*f-math.sin(i*PI/2)*w_,-.35+math.sin(i*PI/2)*f+math.cos(i*PI/2)*w_,z_) for z_ in(1.09,1.112)] for w_ in(-.004,.004)] for f in(.02,.115)],.001,col=dark) for i in range(4)]
m.lathe('P_Galv',(-.86,-.35,1.112),[(0,0),(.115,0),(.128,.012),(.130,.05),(.118,.12),(.085,.165),(.060,.180),(.062,.186),(.050,.196),(.015,.206),(.013,.222),(.018,.232),(0,.236)],24); m.tube('P_Galv',[(-.745,-.35,1.16),(-.68,-.35,1.215),(-.655,-.35,1.29)],[.020,.014,.010],12); m.tube('P_Galv',[(-.955,-.35,1.27),(-.95,-.35,1.38),(-.77,-.35,1.38),(-.765,-.35,1.27)],.007,8,bend=.05)
m.lathe('P_Galv',(-.56,-.35,1.112),[(0,0),(.105,0),(.115,.010),(.118,.10),(.124,.104),(.124,.110),(.112,.110),(.108,.016),(0,.014)],24); m.cyl('P_Galv',(-.445,-.35,1.195),(-.28,-.35,1.215),.009,10)
m.lathe('P_Galv',(-.08,-.30,1.018),[(0,0),(.14,0),(.14,.02),(.17,.05),(.17,.36),(.175,.365),(.175,.385),(.15,.41),(.06,.44),(.02,.445),(.018,.46),(.028,.475),(0,.485)],26); m.tube('P_Galv',[(-.08,-.465,1.12),(-.08,-.52,1.12),(-.08,-.535,1.105),(-.08,-.535,1.075)],.0125,12); m.boxes('P_Plastic',[(-.105,-.055,-.508,-.496,1.140,1.147)],col=(.02,.02,.02,1)); [m.tube('P_Galv',[(-.08+s_*.17,-.30,1.24),(-.08+s_*.205,-.30,1.25),(-.08+s_*.205,-.30,1.33),(-.08+s_*.17,-.30,1.34)],.007,8,bend=.02) for s_ in(-1,1)]
for i,x in enumerate(np.arange(-.2,.95,.14)): m.lathe('H_Glass',(x,-.8,1.018),[(0,0),(.024,0),(.026,.004),(.033,.105),(.031,.105),(.024,.012),(0,.010)],14)
m.boxes('P_Galv',[(-.26,.98,-.86,-.852,1.02,1.028),(-.26,.98,-.748,-.740,1.02,1.028),(-.26,.98,-.86,-.856,1.075,1.081),(-.26,.98,-.744,-.740,1.075,1.081)]); [m.cyl('P_Galv',(x_,y_,1.018),(x_,y_,1.078),.0028,6) for x_ in(-.258,.36,.978) for y_ in(-.856,-.744)]
for i,(x_,r_,h_) in enumerate(((.42,.085,.24),(.62,.085,.24),(.82,.075,.20))): m.lathe('P_Plastic',(x_,-.42,1.018),[(0,0),(r_*.93,0),(r_,.010),(r_,h_*.76),(r_*.9,h_*.84),(r_*.72,h_*.88),(r_*.72,h_*.90)],20,JC[5+i]); m.lathe('P_Galv',(x_,-.42,1.018+h_*.90),[(r_*.80,0),(r_*.82,.004),(r_*.82,.030),(r_*.76,.036),(0,.038)],20)
for i in range(7):                                                                  # strings with small packets under the front board
    x_=-1.0+i*.32
    for k_ in range(4): c_=JC[(i*4+k_)%22]; m.boxes('P_Plastic',[(x_-.045,x_+.045,-.785-.006,-.785+.012,2.04-k_*.115,2.13-k_*.115)],col=c_,r=.007); m.boxes('P_Plastic',[(x_-.047,x_+.047,-.784,-.782,2.13-k_*.115,2.141-k_*.115)],col=c_)
P_(m,white,[(-.95,.95,-.31,-.21,2.41,2.45)],r=.005); m.cyl('P_Light',(-.9,-.26,2.392),(.9,-.26,2.392),.0165,12,col=(.9,.75,.5,1)); P_(m,white,[(s_*.915-.012,s_*.915+.012,-.28,-.24,2.37,2.412) for s_ in(-1,1)]); part('SM_Station_TeaStall',m)
# ---------------------------------------------------------------- name boards (two faces, look along the line)
NAMES=dict(central=0,junction=1,padil=2)
for st,row in NAMES.items():
    m=MB(19)
    for x in(-1.55,1.55): chbox(m,'P_Paint',x-.06,x+.06,-.06,.06,.27,2.60,(.55,.55,.52,1),.010,flat='tb'); m.boxes('P_Paint',[(x-.068,x+.068,-.068,.068,2.595,2.62)],col=(.5,.5,.48,1),r=.006); chbox(m,'P_Concrete',x-.16,x+.16,-.16,.16,-.05,.28,(.5,0,0,1),.022,flat='b')
    P_(m,dark,[(-1.82,1.82,-.058,.058,1.25,2.49)],r=.003); P_(m,dark,[(-1.85,1.85,-.066,.066,z,z+.034) for z in(1.22,2.486)]+[(x-.017,x+.017,-.066,.066,1.254,2.486) for x in(-1.833,1.833)],r=.006); [m.bolt((x,sy*.066,z),(0,sy,0),.007,'P_Paint',(.4,.4,.38,1)) for x in(-1.55,1.55) for z in(1.237,2.503) for sy in(-1,1)]
    v1,v0=row/3+1/3-.002,row/3+.002                  # glTF uv: v=0 is the top of the picture
    for sy in(-1,1):
        x0,x1=1.8*sy*1,-1.8*sy*1; y=sy*.069
        P=[(-x1 if False else (-1.8 if sy<0 else 1.8),y,1.27),((1.8 if sy<0 else -1.8),y,1.27),((1.8 if sy<0 else -1.8),y,2.47),((-1.8 if sy<0 else 1.8),y,2.47)]
        m.quad('Sign_Station',*P,uv=[(0,v1),(1,v1),(1,v0),(0,v0)],col=(.55,0,0,1))
    part(f'SM_Station_Board_{st}',m)
# ---------------------------------------------------------------- trains. origin: rail top, between the rails, length along y
def bogie(m,yc):
    blk=(.025,.022,.02,1); g=.838
    for dy in(-1.28,1.28):
        y=yc+dy; m.cyl('P_Rust',(-g-.05,y,.457),(g+.05,y,.457),.075,10)
        for sx in(-1,1):
            m.cyl('P_Rust',(sx*g-.065,y,.457),(sx*g+.065,y,.457),.457,28); m.cyl('P_Rust',(sx*g-sx*.085,y,.457),(sx*g-sx*.055,y,.457),.49,28); m.cyl('P_Paint',(sx*(g+.06),y,.457),(sx*(g+.09),y,.457),.3,20,col=blk)
            P_(m,blk,[tuple(sorted([sx*1.0,sx*1.17]))+(y-.16,y+.16,.33,.62)]); m.cyl('P_Galv',(sx*1.17,y,.457),(sx*1.2,y,.457),.085,12)
    for sx in(-1,1):
        P_(m,blk,[tuple(sorted([sx*.98,sx*1.14]))+(yc-1.75,yc+1.75,.66,.84),tuple(sorted([sx*.99,sx*1.13]))+(yc-.5,yc+.5,.40,.52)])
        for yy in(-.32,.0,.32):
            for i in range(6): m.cyl('P_Paint',(sx*1.06,yc+yy,.52+i*.025),(sx*1.06,yc+yy,.533+i*.025),.1,10,col=(.1,.09,.08,1))
    P_(m,blk,[(-1.0,1.0,yc-.22,yc+.22,.62,.9),(-.3,.3,yc-.4,yc+.4,.9,1.1)])
def ends(m,half,blk=(.03,.028,.025,1)):
    for s in(-1,1):
        y=s*half
        for x in(-.98,.98): m.cyl('P_Paint',(x,y-s*.62,1.1),(x,y-s*.14,1.1),.085,12,col=blk); m.cyl('P_Paint',(x,y-s*.14,1.1),(x,y,1.1),.06,10,col=blk); m.cyl('P_Rust',(x,y-s*.045,1.1),(x,y,1.1),.23,20)
        P_(m,blk,[(-.09,.09)+tuple(sorted([y-s*.7,y-s*.02]))+(.98,1.12)]); P_(m,(.3,.03,.02,1),[(-1.45,1.45)+tuple(sorted([y-s*.78,y-s*.62]))+(.93,1.25)])
def vault(m,mat,hw,z0,rise,y0,y1,col,n=14):
    a=np.linspace(-1,1,n+1); x=a*hw; z=z0+rise*(1-np.abs(a)**2.4)
    strip(m,mat,np.c_[x*0+x,np.full(n+1,y0),z],np.c_[x,np.full(n+1,y1),z],np.c_[a*.7,0*a,0*a+1],col=col)
    for y,s in((y0,-1),(y1,1)):
        P=np.c_[x,np.full(n+1,y),z]; P=np.concatenate([[[0,y,z0]],P]); F=np.array([(0,i,i+1) for i in range(1,n+1)])
        nr=np.cross(P[F[0][1]]-P[0],P[F[0][2]]-P[0])
        if nr[1]*s<0: F=F[:,::-1]
        m.add(mat,P,F,P[:,[0,2]],None,col)
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
def number(m,text,sx,x,yc,z,h,col):
    """raised figures on a side wall (side sx)"""
    w=h*.55; t=h*.13; step=w+h*.25; y0=-step*len(text)/2
    for i,ch in enumerate(text):
        a0=y0+i*step
        r=dict(a=(0,w,h-t,h),g=(0,w,h/2-t/2,h/2+t/2),d=(0,w,0,t),f=(0,t,h/2,h),b=(w-t,w,h/2,h),e=(0,t,0,h/2),c=(w-t,w,0,h/2))
        for s in SEG[ch]:
            l,r_,b,t_=r[s]; ya,yb=sorted([yc+sx*(a0+l),yc+sx*(a0+r_)]); P_(m,col,[tuple(sorted([sx*x,sx*(x+.006)]))+(ya,yb,z+b,z+t_)])
def coach():
    m=MB(21); hw=1.58; bl=(.018,.06,.22,1); cr=(.60,.52,.34,1); H=10.85; zf=1.22
    for yc in(-7.45,7.45): bogie(m,yc)
    ends(m,11.5)
    P_(m,(.03,.028,.025,1),[(-1.45,1.45,-10.7,10.7,1.02,zf),(-1.2,-.35,-4.2,-2.0,.45,1.02),(.35,1.2,-4.2,-2.0,.45,1.02),(-1.25,1.25,.6,3.4,.55,1.02)])
    m.cyl('P_Rust',(-.7,-1.5,.75),(-.7,.2,.75),.24,14); m.cyl('P_Rust',(.7,3.9,.75),(.7,5.2,.75),.24,14)
    wy=np.arange(-7.6,7.61,1.52); doors=(-9.65,9.65)
    for sx in(-1,1):
        X=lambda a,b:tuple(sorted([sx*a,sx*b]))
        def wall(y0,y1,z0,z1,c): P_(m,c,[X(hw-.05,hw)+(y0,y1,z0,z1)],flat='frlktb')
        # lower and upper bands, pillars between windows
        wall(-9.0,9.0,zf-.1,1.55,bl); wall(-9.0,9.0,1.55,1.66,cr); wall(-9.0,9.0,1.66,2.02,bl); wall(-9.0,9.0,2.72,2.92,cr); wall(-9.0,9.0,2.92,3.55,bl)
        edges=[-9.0]+[v for y in wy for v in(y-.56,y+.56)]+[9.0]
        for a,b in zip(edges[::2],edges[1::2]): wall(a,b,2.02,2.72,cr)
        for y in wy:
            P_(m,dark,[X(hw-.02,hw+.012)+(y-.6,y+.6,1.985,2.02),X(hw-.02,hw+.012)+(y-.6,y+.6,2.72,2.755),X(hw-.02,hw+.012)+(y-.6,y-.56,2.02,2.72),X(hw-.02,hw+.012)+(y+.56,y+.6,2.02,2.72)])
            for zz in(2.13,2.25,2.37,2.49,2.61): m.cyl('W_Metal',(sx*(hw-.012),y-.56,zz),(sx*(hw-.012),y+.56,zz),.011,6,False,col=(.22,.23,.24,1))
            m.cyl('W_Metal',(sx*(hw-.006),y,2.02),(sx*(hw-.006),y,2.72),.012,6,False,col=(.22,.23,.24,1))
        for yd in doors:
            y0,y1=yd-.65,yd+.65
            (wall(y1,yd+1.2,zf-.1,3.55,bl) if yd>0 else wall(yd-1.2,y0,zf-.1,3.55,bl)); wall(y0,y1,3.2,3.55,bl)          # (the inner piece lay in the same place as the side wall and flickered)
            P_(m,cr,[X(hw-.13,hw-.09)+(y0,y1,zf,2.15),X(hw-.13,hw-.09)+(y0,y0+.4,2.15,2.9),X(hw-.13,hw-.09)+(y1-.4,y1,2.15,2.9),X(hw-.13,hw-.09)+(y0,y1,2.9,3.2)])
            P_(m,dark,[X(hw-.12,hw-.11)+(y0+.4,y1-.4,2.15,2.9)],mat='H_Glass')
            for yy in(y0-.06,y1+.06): m.cyl('P_Galv',(sx*(hw+.035),yy,1.35),(sx*(hw+.035),yy,2.65),.018,8)
            for zz in(.55,.9): P_(m,stee,[X(hw-.25,hw-.02)+(y0+.05,y1-.05,zz,zz+.035)],mat='P_Galv')
        wall(-10.95,-10.85,zf-.1,3.55,bl); wall(10.85,10.95,zf-.1,3.55,bl)
        m.boxes('P_Light',[X(hw-.42,hw-.40)+(-9.0,9.0,1.95,2.8)],col=(.055,.042,.026,1))
        for y in wy: P_(m,(.02,.03,.06,1),[X(hw-.39,hw-.2)+(y+.62,y+.80,1.6,2.45)])
        P_(m,white,[X(hw,hw+.008)+(-1.5,1.5,2.96,3.22)]); P_(m,(.14,.14,.14,1),[X(hw,hw+.012)+(-9.0,9.0,3.52,3.55),X(hw,hw+.010)+(-9.0,9.0,1.105,1.135)],r=.003); m.rods('P_Paint',[(sx*(hw+.001),y+d_,1.16) for y in wy for d_ in(-.70,.70)],[(sx*(hw+.001),y+d_,3.5) for y in wy for d_ in(-.70,.70)],.004,5,col=bl)                      # joints of the sheets
        number(m,'084271',sx,hw+.008,0,3.0,.18,dark); number(m,'2613',sx,hw,-6.0,1.74,.2,cr)
        for y in(-10.9,10.9): P_(m,(.5,.04,.03,1),[X(hw,hw+.01)+(y-.04,y+.04,1.3,1.45)])
    P_(m,(.03,.028,.025,1),[(-hw+.05,hw-.05,-10.9,10.9,zf-.1,zf)])
    for s in(-1,1):
        y0,y1=sorted([s*10.95,s*10.87]); P_(m,bl,[(-hw+.05,-.55,y0,y1,zf-.1,3.55),(.55,hw-.05,y0,y1,zf-.1,3.55),(-.55,.55,y0,y1,3.2,3.55)],flat='frlktb')
        P_(m,dark,[(-.5,.5)+tuple(sorted([s*10.83,s*10.87]))+(zf,3.2)])
        for i in range(5):
            ya=s*(10.95+i*.055); P_(m,(.02,.02,.02,1),[(-.68,-.55)+tuple(sorted([ya,ya+s*.03]))+(1.2,3.32),(.55,.68)+tuple(sorted([ya,ya+s*.03]))+(1.2,3.32),(-.68,.68)+tuple(sorted([ya,ya+s*.03]))+(3.2,3.34)])
        P_(m,(.6,.02,.01,1),[(1.15,1.3)+tuple(sorted([s*10.95,s*10.97]))+(1.6,1.75)])
    vault(m,'P_Paint',hw+.02,3.55,.62,-10.95,10.95,(.22,.23,.24,1))
    for y in np.arange(-8,8.1,3.2): chbox(m,'P_Paint',-.35,.35,y-.45,y+.45,4.12,4.26,(.2,.21,.22,1),.08)
    return m
part('SM_Train_Coach',coach())
def wagon():
    m=MB(22); hw=1.55; br=(.20,.052,.028,1); br2=(.15,.04,.025,1)
    for yc in(-3.9,3.9): bogie(m,yc)
    ends(m,6.1)
    P_(m,(.04,.025,.02,1),[(-1.45,1.45,-5.4,5.4,1.02,1.28)]); P_(m,br,[(-hw,hw,-5.4,5.4,1.28,3.5)],r=.02)
    for sx in(-1,1):
        X=lambda a,b:tuple(sorted([sx*a,sx*b]))
        for y in np.arange(-5.4,5.41,.6):
            if abs(y)>1.3: P_(m,br2,[X(hw,hw+.045)+(y-.035,y+.035,1.28,3.5)])
        P_(m,br2,[X(hw,hw+.05)+(-5.45,5.45,1.24,1.36),X(hw,hw+.05)+(-5.45,5.45,3.42,3.54),X(hw,hw+.09)+(-1.45,1.45,3.36,3.42),X(hw,hw+.09)+(-1.45,1.45,1.36,1.40)])
        for s in(-1,1):
            P_(m,br,[X(hw+.02,hw+.06)+tuple(sorted([s*.02,s*1.2]))+(1.4,3.36)])
            for z in(1.55,2.05,2.55,3.05): P_(m,br2,[X(hw+.06,hw+.08)+tuple(sorted([s*.1,s*1.12]))+(z,z+.09)])
            m.cyl('P_Galv',(sx*(hw+.1),s*.16,2.0),(sx*(hw+.1),s*.16,2.5),.014,8)
        number(m,'31820465',sx,hw+.06,-.62*0+3.3,2.75,.2,white); number(m,'5207',sx,hw+.06,-3.3,2.75,.2,white)
    vault(m,'P_Paint',hw+.04,3.5,.42,-5.45,5.45,(.12,.06,.045,1))
    return m
part('SM_Train_Wagon',wagon())
GL.save(OUT+'glb/stations.glb')
# ---------------------------------------------------------------- where the copies go
INST={}; LAMPS=[]
def put(mesh,x,y,z,yaw,sx=1.,gx=0.,gy=0.):
    INST.setdefault(mesh,[]).append((x,y,z,yaw,sx,gx,gy))
def free(p,r):
    a=np.arange(8)*math.pi/4; P=np.c_[p[0]+np.cos(a)*r,p[1]+np.sin(a)*r]; return not BR[cell(P[:,0],P[:,1])].any() and not BR[cell(p[0],p[1])]
for R in RUNS:
    u=R['u']; L=R['L']; st=R['st']
    def at(uu,across=0.):
        p=np.array([np.interp(uu,u,R['mid'][:,0]),np.interp(uu,u,R['mid'][:,1])]); t=np.array([np.interp(uu+3,u,R['mid'][:,0])-np.interp(uu-3,u,R['mid'][:,0]),np.interp(uu+3,u,R['mid'][:,1])-np.interp(uu-3,u,R['mid'][:,1])]); t/=max(np.linalg.norm(t),1e-9)
        n=np.array([t[1],-t[0]]); return p+n*across,math.atan2(t[1],t[0])-math.pi/2,float(np.interp(uu,u,R['z'])),float(np.interp(uu,u,R['W'])),t
    def place(mesh,uu,across=0.,turn=0.,sx=1.,dz=0.,slope=True):
        p,yaw,z,w,t=at(uu,across); sl=(at(uu+2)[2]-at(uu-2)[2])/4 if slope else 0.; put(mesh,p[0],p[1],z+dz,yaw+turn,sx,sl*t[0],sl*t[1]); return p,yaw,z
    u0,u1=u[0]+14,u[-1]-14
    if u1-u0<20: continue
    cover=.62 if L>300 else .45; a=(u[0]+u[-1])/2-L*cover/2; bays=[]
    for uu in np.arange(a+3,a+L*cover-2,6.):
        p,yaw,z,w,t=at(uu); ws=min(at(uu-3)[3],w,at(uu+3)[3])
        if ws<4.6 or uu<u0 or uu>u1: continue
        sx=min(1.15,(ws-.5)/7.)
        if not free(p,3.5*sx): continue
        place('SM_Station_Roof',uu,sx=sx,slope=True); bays.append(uu)
    roofed=lambda uu:any(abs(uu-b)<4.5 for b in bays)
    taken=[]
    def spot(uu,need):
        if at(uu)[3]<need or any(abs(uu-a_)<r_ for a_,r_ in taken): return False
        return uu>u0 and uu<u1
    # tea stalls and taps first (big), in the middle of the platform
    for uu in np.arange(u0+40,u1-20,150.):
        uu=a+round((uu-a)/6)*6
        if spot(uu,5.6): p,yaw,z=place('SM_Station_TeaStall',uu,turn=math.pi/2,slope=False); taken.append((uu,4.))
    for uu in np.arange(u0+18,u1,90.):
        uu=a+round((uu-a)/6)*6+1.5
        if spot(uu,4.2): place('SM_Station_Tap',uu,turn=math.pi/2,slope=False); taken.append((uu,2.5))
    for uu in np.arange(u0+6,u1,18.):
        uu=a+round((uu-a)/6)*6-1.5
        if spot(uu,3.6):
            w=at(uu)[3]; sides=(-1,1) if w>6 else (1,)
            for s in sides: place('SM_Station_Bench',uu,across=s*.45 if w<=6 else s*.8,turn=s*math.pi/2,slope=False)
            taken.append((uu,1.8))
    for uu in np.arange(u0+12,u1,30.):
        if spot(uu,3.4): place('SM_Station_Dustbin',uu,across=.0,turn=math.pi/2,slope=False); taken.append((uu,1.2))
    for uu in np.arange(u0+33,u1,80.):
        if spot(uu,4.4): place('SM_Station_Trolley',uu,across=.7,turn=float(rg.uniform(-.4,.4))); taken.append((uu,1.8))
    for uu in np.arange(a+9,a+L*cover-6,96.):
        uu=a+round((uu-a)/6)*6
        if roofed(uu-2) and roofed(uu+2): place('SM_Station_Clock',uu,slope=False)
    # lamp posts where there is no roof
    for uu in np.arange(u[0]+10,u[-1]-6,22.):
        if roofed(uu) or at(uu)[3]<2.6 or any(abs(uu-a_)<r_ for a_,r_ in taken): continue
        sx=min(1.,max(.5,(at(uu)[3]-1.2)/2.8)); p,yaw,z=place('SM_Station_Lamp',uu,sx=sx,slope=False); c,s=math.cos(yaw),math.sin(yaw)
        for h in(-1.13,1.13): LAMPS.append([round(float(p[0]+c*h*sx),2),round(float(p[1]+s*h*sx),2),round(float(z+4.92),2)])
        taken.append((uu,1.5))
    # name boards: near both ends and in the middle
    for uu in ([u[0]+15,u[-1]-15]+([] if L<120 else [(u[0]+u[-1])/2+3])):
        for d_ in (0,4,-4,8,-8,12,-12,18):
            uv=float(np.clip(uu+d_,u[0]+6,u[-1]-6)); p,yaw,z,w,t=at(uv)
            if w>=2.6 and not roofed(uv) and not any(abs(uv-a_)<r_ for a_,r_ in taken): place(f'SM_Station_Board_{st}',uv,sx=min(1.,(w-.9)/3.7),slope=False); taken.append((uv,3.)); break
    R['bays']=len(bays)
# ---------------------------------------------------------------- trains on the lines
def pose(P,zz,s,half):
    S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    f=lambda a:np.array([np.interp(a,S,P[:,0]),np.interp(a,S,P[:,1]),np.interp(a,S,zz)])
    a,b=f(s-half),f(s+half); c=(a+b)/2; d=b-a; h=math.atan2(d[1],d[0]); sl=d[2]/np.hypot(d[0],d[1]); return c,h-math.pi/2,sl*math.cos(h),sl*math.sin(h)
def line_len(P): return float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()) if len(P)>1 else 0.
def train(P,zz,mesh,ncar,pitch,half):
    S=line_len(P); first=(S-ncar*pitch)/2+pitch/2
    for i in range(ncar): c,yaw,gx,gy=pose(P,zz,first+i*pitch,half); put(mesh,c[0],c[1],c[2],yaw,1.,gx,gy)
TRAINS=[]
for st in('central','junction'):
    best=None
    for R in [r for r in RUNS if r['st']==st and r['L']>200]:
        for side in(0,1):
            if not R['has'][side]: continue
            m_=len(R['u']); i=m_//2; e=R['c']+R['u'][i]*R['d']+(R['a'] if side==0 else R['b'])[i]*R['n']; dd,ii=TT.query(e)
            if dd>2.6: continue
            P,zz=both((TX[ii],TY[ii]),135.)
            if line_len(P)<232: continue
            dd_,_=TT.query(P); score=line_len(P)+100*(R['L']>400)-float(np.mean(dd_))
            if best is None or score>best[0]: best=(score,P,zz,e)
    if best: train(best[1],best[2],'SM_Train_Coach',10,23.,7.45); TRAINS.append((st,best[1]))
    else: print('no track long enough for the passenger train at',st)
# goods train in the yard: a long line near Central away from platforms
allP=np.concatenate([r['mid'] for r in RUNS]); PT=cKDTree(allP); best=None
for x in range(-2700,-2600,3):
    dd,ii=TT.query((x,-190.))
    if dd>2: continue
    P,zz=both((TX[ii],TY[ii]),100.)
    if line_len(P)<14*12.25+2: continue
    far=float(PT.query(P)[0].min()); other=min(float(cKDTree(tp).query(P)[0].min()) for _,tp in TRAINS) if TRAINS else 99
    if far<7. or other<3.8: continue
    if best is None or far<best[0]: best=(far,P,zz)
if best: train(best[1],best[2],'SM_Train_Wagon',14,12.25,3.9); TRAINS.append(('yard',best[1]))
else: print('no yard track for the goods train')
for nm,P in TRAINS: print('train',nm,'mid',P[len(P)//2].round(),'length of line',round(line_len(P)))
J=[]
opts={'SM_Station_Roof':dict(coll=1,shadow=1,far=900),'SM_Station_Bench':dict(coll=1,shadow=1,far=250),'SM_Station_Lamp':dict(coll=1,shadow=1,far=900),'SM_Station_Tap':dict(coll=1,shadow=1,far=250),'SM_Station_Dustbin':dict(coll=1,shadow=1,far=200),'SM_Station_Clock':dict(coll=0,shadow=1,far=200),'SM_Station_Trolley':dict(coll=1,shadow=1,far=250),'SM_Station_TeaStall':dict(coll=1,shadow=1,far=600),'SM_Train_Coach':dict(coll=1,shadow=1,far=1500),'SM_Train_Wagon':dict(coll=1,shadow=1,far=1500)}
for mesh,L in sorted(INST.items()):
    x,y,z,yaw,sx,gx,gy=np.array(L,float).T; J.append(save('st_'+mesh[3:].lower(),'Stations/'+mesh,x,y,z,tilt(yaw,gx,gy),np.stack([sx,0*sx+1,0*sx+1],1),**opts.get(mesh,dict(coll=1,shadow=1,far=600))))
json.dump(J,open(OUT+'inst/pending_Stations.json','w'),indent=0); json.dump(LAMPS,open(OUT+'stations_lamps.json','w'))
if not os.path.exists(OUT+'signs/T_MG_Sign_Station_D.png') or '--signs' in sys.argv:
    subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',os.path.join(os.path.dirname(os.path.abspath(__file__)),'draw_station_signs.ps1'),OUT+'signs'],check=True)
print('copies',{k:len(v) for k,v in INST.items()},'lamp heads',len(LAMPS))
print('part tris',PARTS); print('platform meshes',sum(1 for k in TRIS if 'Platform' in k),'tris',sum(v for k,v in TRIS.items() if 'Platform' in k),'bridge tris',sum(v for k,v in TRIS.items() if 'Bridge' in k))
say('done')
