"""Road and rail net: 5 m steps, real junctions, width from class and house gaps, one solve for all heights. -> roads.npz, bld05.npy (house raster 0.5 m)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter; from PIL import Image,ImageDraw
rng=np.random.default_rng(5)
# ---------------------------------------------------------------- ground: old level ground near home and highway, open height data elsewhere
G,T=raster('bare_ground_gedtm30'); G=Grid(gaussian_filter(np.where(G>1000,0,G),.8),T); og,om,of=old_ground()
OLD=glb_load(MOD+'City_Highway.glb')
def dens(P,F,st=1.):
    e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); a,b=P[e[:,0]],P[e[:,1]]; n=np.maximum(1,np.ceil(np.linalg.norm(b-a,axis=1)/st).astype(int)); r=np.repeat(np.arange(len(e)),n); k=np.concatenate([np.arange(m) for m in n])/n[r]; return a[r]+(b[r]-a[r])*k[:,None]
def pts(pat): 
    L=[dens(P,F) for nm,pr in OLD.items() if any(q in nm for q in pat) for m,P,F in pr]; A=np.concatenate(L); return np.stack([A[:,0],-A[:,2],A[:,1]],1)
HW=pts(('NH66_East_Side','NH66_West_Side')); HT=cKDTree(HW[:,:2]); RB=pts(('Track_Bed',)); RT=cKDTree(RB[:,:2]); say('old highway points',len(HW),'rail',len(RB))
def base(x,y,order=1):
    """natural ground height in level metres"""
    x,y=np.asarray(x,float),np.asarray(y,float); z=G.at(x,y,order)-Z0; d=np.hypot(x,y); ins=np.maximum(abs(x),abs(y))<3390; w=np.clip((420-d)/200,0,1); near=ins&(np.minimum(abs(x+300),4000)<1000)
    if near.any(): dh,_=HT.query(np.stack([x[near],y[near]],1),distance_upper_bound=200.); w[near]=np.maximum(w[near],np.clip((160-np.minimum(dh,999))/110,0,1))
    k=ins&(w>0); zz=z.copy(); zz[k]=z[k]*(1-w[k])+og.at(x[k],y[k])*w[k]; return zz
if __name__=='__main__':
    R=pq('segment',"select class,subtype,names.primary,connectors,road_surface,road_flags,rail_flags,level_rules,access_restrictions,geometry,subclass from $T where subtype in('road','rail')")
    CL=['trunk','primary','secondary','tertiary','unclassified','residential','living_street','service','unknown','track','pedestrian','footway','path','steps','cycleway','rail']; HWID=dict(trunk=(8.6,8.6),primary=(10.,7.6),secondary=(8.,6.8),tertiary=(6.4,5.8),unclassified=(5.,4.6),residential=(4.4,4.2),living_street=(3.6,3.6),service=(4.,3.8),unknown=(3.4,3.4),track=(2.8,2.8),pedestrian=(4.,4.),footway=(1.6,1.6),path=(1.3,1.3),steps=(2.,2.),cycleway=(2.,2.),rail=(3.2,3.2))
    LAM=dict(trunk=70,primary=48,secondary=38,tertiary=30,unclassified=22,residential=18,living_street=14,service=15,unknown=14,track=12,rail=170); SMAX=dict(trunk=.05,primary=.08,secondary=.09,tertiary=.11,unclassified=.15,residential=.17,living_street=.2,service=.17,unknown=.19,track=.24,rail=.012,steps=.7,path=.4,footway=.25)
    node={}; X=[];Y=[]; seg=[]; ei=[];ej=[];es=[]; NB=[];LV=[]
    def nid(k,x,y):
        if k is None or k not in node:
            X.append(x);Y.append(y);NB.append(0);LV.append(0); i=len(X)-1
            if k is not None: node[k]=i
            return i
        return node[k]
    def span(rules,key):
        o=[]
        for r in rules or []: b=r.get('between') or [0.,1.]; o.append((b[0],b[1],r.get(key)))
        return o
    for cl,st,nm,con,sf,rf,lf,lv,ac,ge,sub in R:
        c='rail' if st=='rail' else (cl if cl in CL else 'unknown'); k,v=wkb(ge); p=ll2xy(v[0]); d=np.hypot(*np.diff(p,axis=0).T); L=d.sum()
        if L<.5: continue
        s=np.concatenate([[0],np.cumsum(d)])/L; fl=span(rf if st=='road' else lf,'values'); br=[(a,b) for a,b,q in fl if q and 'is_bridge' in q]; tu=[(a,b) for a,b,q in fl if q and 'is_tunnel' in q]; le=span(lv,'value'); ow=any((r.get('access_type')=='denied' and (r.get('when') or {}).get('heading')=='backward') for r in ac or []); su=(sf[0]['value'] if sf else '') or ''
        cs=sorted({(round(q['at'],7),q['connector_id']) for q in con or []}); cs=[(0.,None)]*(not cs or cs[0][0]>1e-6)+cs+[(1.,None)]*(not cs or cs[-1][0]<1-1e-6); ids=[]; si=len(seg)
        for q,(a,ka) in enumerate(cs):
            ids.append(nid(ka,np.interp(a,s,p[:,0]),np.interp(a,s,p[:,1])))
            if q+1<len(cs):
                b=cs[q+1][0]; n=max(1,round((b-a)*L/5.))
                for t in (a+(b-a)*np.arange(1,n)/n): ids.append(nid(None,np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])))
        # level and bridge per node of this segment
        x=np.array([X[i] for i in ids]); y=np.array([Y[i] for i in ids]); dd=np.hypot(np.diff(x),np.diff(y)); ss=np.concatenate([[0],np.cumsum(dd)]); ss=ss/max(ss[-1],1e-6)
        b_=np.zeros(len(ids),int); l_=np.zeros(len(ids),int)
        for a,b in br: b_[(ss>=a-1e-6)&(ss<=b+1e-6)]=1
        for a,b in tu: b_[(ss>=a-1e-6)&(ss<=b+1e-6)]=2
        for a,b,q in le: l_[(ss>=a-1e-6)&(ss<=b+1e-6)]=q or 0
        l_[(b_==1)&(l_<=0)]=1; l_[(b_==2)&(l_>=0)]=-1
        seg.append(dict(c=CL.index(c),ow=ow,nm=nm or '',su=su,ids=ids,b=b_,l=l_,sub=sub or ''))
    n=len(X); X,Y=np.array(X),np.array(Y); say('segments',len(seg),'nodes',n)
    # roads that run beside the handmade highway: push them outside its walls and banks
    Vv=np.concatenate([dens(P_,F_,2.) for nm_,pr_ in OLD.items() if any(q_ in nm_ for q_ in('NH66_Bank_Wall','NH66_Grass_Bank','Side_Wall','NH66_Deck','NH66_East_Side','NH66_West_Side')) for m_,P_,F_ in pr_]); vx,vy=Vv[:,0],-Vv[:,2]; yb_=np.arange(-3190,2080,10.); kb_=np.digitize(HW[:,1],yb_); xm_=np.array([HW[kb_==q_,0].mean() if (kb_==q_).any() else np.nan for q_ in range(1,len(yb_))]); ym_=(yb_[1:]+yb_[:-1])/2; ok_=~np.isnan(xm_); xm_=np.interp(ym_,ym_[ok_],xm_[ok_]); from scipy.ndimage import gaussian_filter1d as g1,maximum_filter1d as mx1; xm_=g1(xm_,1.5); th_=np.arctan(np.gradient(xm_,10.)); xc=lambda y_:np.interp(y_,ym_,xm_); tc=lambda y_:np.interp(y_,ym_,th_)
    uu=(vx-xc(vy))*np.cos(tc(vy)); kv=np.digitize(vy,yb_)-1; umx=np.full(len(ym_),9.); umn=np.full(len(ym_),9.); kk_=(kv>=0)&(kv<len(ym_))&(abs(uu)<26); np.maximum.at(umx,kv[kk_],uu[kk_]); np.maximum.at(umn,kv[kk_],-uu[kk_]); umx,umn=mx1(umx,3),mx1(umn,3)
    off_=np.concatenate([[0],np.cumsum([len(s_['ids']) for s_ in seg])]); I_=np.concatenate([s_['ids'] for s_ in seg]); dl=np.zeros(n); par_=np.zeros(n,bool)
    for g_,s_ in enumerate(seg):
        c_=CL[s_['c']]; i_=np.array(s_['ids']); 
        if c_ in('rail','footway','path','steps') or len(i_)<2: continue
        w_=(Y[i_]>-3180)&(Y[i_]<2060); u_=(X[i_]-xc(Y[i_]))*np.cos(tc(Y[i_]))
        if not (w_&(abs(u_)<34)).any(): continue
        dx_,dy_=np.gradient(X[i_]),np.gradient(Y[i_]); l_=np.maximum(np.hypot(dx_,dy_),1e-6); t_=tc(Y[i_]); cs_=abs(dx_/l_*np.sin(t_)+dy_/l_*np.cos(t_)); hw_=HWID[c_][1 if s_['ow'] else 0]/2; lim=np.where(u_>0,np.interp(Y[i_],ym_,umx),np.interp(Y[i_],ym_,umn)); need_=lim+hw_+1.1-abs(u_); m_=w_&(cs_>.90)&(abs(u_)>5.5)&(need_>0)&(need_<9.5)
        dl[i_[m_]]=np.maximum(dl[i_[m_]],need_[m_]); par_[i_[m_]]=True
    last_=np.zeros(len(I_),bool); last_[off_[1:]-1]=True; e_=np.flatnonzero(~last_); a_,b_n=I_[e_],I_[e_+1]
    for _ in range(9): m1=np.zeros(n); np.maximum.at(m1,a_,dl[b_n]); np.maximum.at(m1,b_n,dl[a_]); dl=np.where(par_,dl,np.maximum(dl,np.maximum(m1*.88-.12,0)))
    sd_=np.sign((X-xc(Y))*np.cos(tc(Y))); mv_=(dl>.01)&(Y>-3180)&(Y<2060); isT0=np.zeros(n,bool)
    for s_ in seg:
        if CL[s_['c']]=='trunk': isT0[s_['ids']]=True
    dh0,_=HT.query(np.stack([X,Y],1)); mv_&=~(isT0&(dh0<2.6)); X=np.where(mv_,X+dl*sd_*np.cos(tc(Y)),X); Y=np.where(mv_,Y-dl*sd_*np.sin(tc(Y)),Y); say('points pushed away from the highway',mv_.sum(),'most',round(float(dl[mv_].max()),1))
    # flat arrays per segment point
    off=np.concatenate([[0],np.cumsum([len(s['ids']) for s in seg])]); I=np.concatenate([s['ids'] for s in seg]); SG=np.repeat(np.arange(len(seg)),np.diff(off)); B=np.concatenate([s['b'] for s in seg]); LVL=np.concatenate([s['l'] for s in seg]); C=np.array([s['c'] for s in seg]); cn=[CL[c] for c in C]
    last=np.zeros(len(I),bool); last[off[1:]-1]=True; e=np.flatnonzero(~last); EA,EB,ES=I[e],I[e+1],SG[e]; ED=np.maximum(np.hypot(X[EB]-X[EA],Y[EB]-Y[EA]),.3); EL=np.where(abs(LVL[e])>=abs(LVL[e+1]),LVL[e],LVL[e+1])*((B[e]>0)&(B[e+1]>0))
    # the handmade highway stays: its line gives fixed heights
    dh,ih=HT.query(np.stack([X,Y],1),distance_upper_bound=60.); isT=np.zeros(n,bool); isT[I[np.isin(SG,np.flatnonzero(C==0))]]=True; yb=np.arange(-3190,2080,20.); kb=np.digitize(HW[:,1],yb); mxb=np.array([HW[kb==q,0].mean() if (kb==q).any() else np.nan for q in range(1,len(yb))]); ym=(yb[1:]+yb[:-1])/2; ok=~np.isnan(mxb); dxdy=np.gradient(np.interp(ym,ym[ok],mxb[ok]),20.); hd=np.stack([np.interp(Y,ym,dxdy),np.ones(n)],1); hd/=np.linalg.norm(hd,axis=1)[:,None]
    ts=np.zeros((n,2)); np.add.at(ts,EA,np.stack([X[EB]-X[EA],Y[EB]-Y[EA]],1)*np.sign((X[EB]-X[EA])*hd[EA,0]+(Y[EB]-Y[EA])*hd[EA,1]+1e-9)[:,None]); np.add.at(ts,EB,np.stack([X[EB]-X[EA],Y[EB]-Y[EA]],1)*np.sign((X[EB]-X[EA])*hd[EB,0]+(Y[EB]-Y[EA])*hd[EB,1]+1e-9)[:,None]); par=abs((ts*hd).sum(1))/np.maximum(np.linalg.norm(ts,axis=1),1e-6)
    fix=isT&(dh<2.6)&(par>.94)&(Y<2068)&(Y>-3188); zfix=np.where(fix,HW[np.minimum(ih,len(HW)-1),2],0); say('nodes on the handmade highway',fix.sum())
    isR=np.zeros(n,bool); isR[I[np.isin(SG,np.flatnonzero(C==15))]]=True
    zt=base(X,Y); zt=(zt+base(X+9,Y)+base(X-9,Y)+base(X,Y+9)+base(X,Y-9))/5
    # water: roads over the river
    bn=np.zeros(n,int); bn[I[B==1]]=1; bn[I[B==2]]=2
    # weights
    lam=np.array([LAM.get(c,14) for c in cn]); wd=np.ones(n); le_=np.zeros(n); np.maximum.at(le_,EA,ED); 
    deg=np.bincount(np.concatenate([EA,EB]),minlength=n)
    A=sp.coo_matrix((np.concatenate([ED,ED]),(np.concatenate([EA,EB]),np.concatenate([EB,EA]))),shape=(n,n)).tocsr()
    from scipy.sparse.csgraph import dijkstra
    bs=np.flatnonzero(bn>0); db=dijkstra(A,indices=bs,min_only=True,limit=160.) if len(bs) else np.full(n,np.inf); wd=np.clip((np.minimum(db,160)-5)/110,.004,1)**1.5; wd[bn>0]=.002; wd[isR]*=.25
    d=wd*np.maximum(le_,2.); d[fix]=1e5; tgt=np.where(fix,zfix,zt)
    drh,irh=RT.query(np.stack([X,Y],1),distance_upper_bound=12.); rk=isR&(drh<9)&(np.hypot(X,Y)<3000); tgt[rk]=RB[irh[rk],2]+.0; d[rk]*=8
    # curvature rows: inside segments and straight on over junctions
    a,b,c=I[:-2],I[1:-1],I[2:]; k=(SG[:-2]==SG[2:]); ta,tb,tc,tl=a[k],b[k],c[k],lam[SG[:-2][k]]
    ends={}; 
    for s in range(len(seg)):
        i0,i1=off[s],off[s+1]-1
        if i1-i0<1: continue
        ends.setdefault(I[i0],[]).append((I[i0+1],s)); ends.setdefault(I[i1],[]).append((I[i1-1],s))
    J=[]
    for m,L in ends.items():
        if len(L)<2: continue
        v=np.array([[X[q]-X[m],Y[q]-Y[m]] for q,_ in L]); v/=np.maximum(np.hypot(*v.T),.1)[:,None]
        for i in range(len(L)):
            for j in range(i+1,len(L)):
                if v[i]@v[j]<-.7: J.append((L[i][0],m,L[j][0],min(lam[L[i][1]],lam[L[j][1]])))
    J=np.array(J); ta=np.concatenate([ta,J[:,0].astype(int)]); tb=np.concatenate([tb,J[:,1].astype(int)]); tc=np.concatenate([tc,J[:,2].astype(int)]); tl=np.concatenate([tl,J[:,3]])
    d1=np.maximum(np.hypot(X[ta]-X[tb],Y[ta]-Y[tb]),.8); d2=np.maximum(np.hypot(X[tc]-X[tb],Y[tc]-Y[tb]),.8); w=np.sqrt(tl**4/((d1+d2)/2)); r=np.arange(len(ta)); Cv=sp.coo_matrix((np.concatenate([w/d1,w/d2,-w/d1-w/d2]),(np.tile(r,3),np.concatenate([ta,tc,tb]))),shape=(len(r),n)).tocsr(); CtC=(Cv.T@Cv)
    # crossings without a shared junction: over or under
    mx,my=(X[EA]+X[EB])/2,(Y[EA]+Y[EB])/2; pr=cKDTree(np.stack([mx,my],1)).query_pairs(6.,output_type='ndarray'); q0,q1=pr[:,0],pr[:,1]; k=(EA[q0]!=EA[q1])&(EA[q0]!=EB[q1])&(EB[q0]!=EA[q1])&(EB[q0]!=EB[q1]); q0,q1=q0[k],q1[k]
    x1,y1,x2,y2=X[EA[q0]],Y[EA[q0]],X[EB[q0]],Y[EB[q0]]; x3,y3,x4,y4=X[EA[q1]],Y[EA[q1]],X[EB[q1]],Y[EB[q1]]; den=(x2-x1)*(y4-y3)-(y2-y1)*(x4-x3); den=np.where(abs(den)<1e-9,1e-9,den); t=((x3-x1)*(y4-y3)-(y3-y1)*(x4-x3))/den; u=((x3-x1)*(y2-y1)-(y3-y1)*(x2-x1))/den; k=(t>=0)&(t<=1)&(u>=0)&(u<=1); q0,q1,t,u=q0[k],q1[k],t[k],u[k]
    l0,l1=EL[q0],EL[q1]; r0,r1=C[ES[q0]]==15,C[ES[q1]]==15; up0=(l0>l1); eq=l0==l1; say('crossings',len(q0),'different level',(~eq).sum(),'same level without junction',eq.sum(),'rail-rail',(eq&r0&r1).sum())
    CR=[(q0[i] if up0[i] else q1[i],t[i] if up0[i] else u[i],q1[i] if up0[i] else q0[i],u[i] if up0[i] else t[i],(7.2 if (r1[i] if up0[i] else r0[i]) else 6.2),eq[i]) for i in range(len(q0))]
    # the two halves of a divided road stand at the same height
    owS=np.array([bool(q_['ow']) for q_ in seg])&np.isin(C,[0,1,2,3]); fi=np.flatnonzero(owS[SG]); lastm=np.zeros(len(I),bool); lastm[off[1:]-1]=True; firstm=np.zeros(len(I),bool); firstm[off[:-1]]=True; nxt=np.where(lastm,np.arange(len(I)),np.arange(len(I))+1); prv=np.where(firstm,np.arange(len(I)),np.arange(len(I))-1); tdx,tdy=X[I[nxt]]-X[I[prv]],Y[I[nxt]]-Y[I[prv]]; tl_=np.maximum(np.hypot(tdx,tdy),1e-6); tdx/=tl_; tdy/=tl_; Tn=cKDTree(np.stack([X[I[fi]],Y[I[fi]]],1)); dq,jq=Tn.query(np.stack([X[I[fi]],Y[I[fi]]],1),k=14,distance_upper_bound=16.); PA=[];PB=[]
    for c_ in range(1,14):
        g_=np.isfinite(dq[:,c_]); a_=fi[g_]; b_i=fi[jq[g_,c_]]; opp_=(tdx[a_]*tdx[b_i]+tdy[a_]*tdy[b_i])<-.85; lon=np.abs((X[I[b_i]]-X[I[a_]])*tdx[a_]+(Y[I[b_i]]-Y[I[a_]])*tdy[a_]); g2=opp_&(lon<3.2)&(LVL[a_]==LVL[b_i])&(I[a_]!=I[b_i]); PA.append(I[a_][g2]); PB.append(I[b_i][g2])
    PA,PB=np.concatenate(PA),np.concatenate(PB); g2=~(fix[PA]&fix[PB]); PA,PB=PA[g2],PB[g2]; rp=np.arange(len(PA)); wp=np.where(fix[PA]|fix[PB],0.,30.); Pm=sp.coo_matrix((np.concatenate([wp,-wp]),(np.tile(rp,2),np.concatenate([PA,PB]))),shape=(max(len(PA),1),n)).tocsr(); PtP=Pm.T@Pm; say('pairs of road halves',len(PA))
    # solve, then push back what breaks a rule
    sm=np.array([SMAX.get(c,.25) for c in cn])[ES]; sm=np.where(fix[EA]&fix[EB],9,sm); xs=[]; z=tgt.copy(); act=np.zeros(len(EA)); 
    ga=np.zeros(len(CR),bool)
    for it in range(26):
        rows=[];cols=[];vals=[];rhs=[]; m=0
        sl=(z[EB]-z[EA])/ED; v=abs(sl)>sm*1.001
        if it: act=np.where(v,np.sign(sl),act*(abs(sl)>sm*.985))
        k=np.flatnonzero(act!=0); W=30.*np.sqrt(np.maximum(1,it))*np.maximum(1,(lam[ES[k]]/18.)**2); 
        rows+= [np.arange(len(k))]*2; cols+=[EB[k],EA[k]]; vals+=[W,-W]; rhs.append(W*act[k]*sm[k]*ED[k]); m=len(k)
        nb=0
        for q,(e0,t0,e1,t1,cl_,same) in enumerate(CR):
            gap=(z[EA[e0]]*(1-t0)+z[EB[e0]]*t0)-(z[EA[e1]]*(1-t1)+z[EB[e1]]*t1)
            want=0. if same else cl_
            if it==0: continue
            if same or gap<want-.02 or ga[q]:
                ga[q]=True if not same else ga[q]; nb+=(not same and gap<want-.3); W2=400.; rows.append(np.full(4,m)); cols.append(np.array([EA[e0],EB[e0],EA[e1],EB[e1]])); vals.append(W2*np.array([1-t0,t0,-(1-t1),-t1])); rhs.append(np.array([W2*want])); m+=1
        M=sp.diags(d)+CtC+PtP; b_=d*tgt
        if m: K=sp.coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(m,n)).tocsr(); M=M+K.T@K; b_=b_+K.T@np.concatenate(rhs)
        z=spsolve(M.tocsc(),b_,permc_spec='COLAMD'); sl=abs(z[EB]-z[EA])/ED; 
        if it in(0,4,10,18,25): say('round',it,'too steep edges',int((sl>sm*1.05).sum()),'low bridges',nb,'median |road-ground| %.2f p95 %.2f'%(np.median(abs(z-tgt)),np.percentile(abs(z-tgt),95)))
    # house raster 0.5 m
    H=np.load(OUT+'houses_poly.npz'); im=Image.new('L',(20320,20320),0); g=ImageDraw.Draw(im); pp=(H['p']+E)*2; o=H['off']
    for i in range(len(o)-1): g.polygon([tuple(q) for q in pp[o[i]:o[i+1]]],fill=1)
    BR=np.asarray(im).astype(bool); np.save(OUT+'bld05.npy',np.packbits(BR,axis=1)); say('house raster',BR.mean())
    def occ(x,y): i=np.clip(((y+E)*2).astype(int),0,20319); j=np.clip(((x+E)*2).astype(int),0,20319); return BR[i,j]
    # per segment point: direction, width, side shift
    PX,PY=X[I],Y[I]; f=np.arange(len(I)); nx=np.where(last,f,f+1); first=np.zeros(len(I),bool); first[off[:-1]]=True; pv=np.where(first,f,f-1); dx,dy=PX[nx]-PX[pv],PY[nx]-PY[pv]; l=np.maximum(np.hypot(dx,dy),1e-6); dx/=l; dy/=l; NX,NY=-dy,dx       # normal points left
    gL=np.full(len(I),14.); gR=np.full(len(I),14.)
    for t_ in np.arange(13.5,.4,-.5): k=occ(PX+NX*t_,PY+NY*t_); gL[k]=t_; k=occ(PX-NX*t_,PY-NY*t_); gR[k]=t_
    full=np.array([HWID[CL[c]][1 if s['ow'] else 0] for c,s in zip(C,seg)]); jit=rng.uniform(.9,1.14,len(seg)); full=np.where(np.isin(C,[4,5,6,7,8]),full*jit,full); hw=full[SG]/2; free=np.maximum(gL+gR-1.0,2.2)/2; hw2=np.minimum(hw,free); need=np.maximum(np.maximum(hw2+.5-gL,0),0)-np.maximum(hw2+.5-gR,0); sh=np.clip(-need,-2.2,2.2)      # move away from the closer house
    def sm1(v,k=5):
        o=v.copy()
        for _ in range(k): o=(v[pv]*0+o[pv]+2*o+o[nx])/4
        return o
    mn=np.minimum.reduce([hw2,hw2[pv],hw2[nx]]); hw3=np.maximum(sm1(mn,6),.65); sh=sm1(sh,6)*np.where(C[SG]==15,0,1); hw3=np.where(np.isin(C[SG],[0,15]),hw,hw3)
    say('narrowed by houses %.0f %%'%(100*np.mean(hw3<hw-.15)),'road km inside 5 km: %.0f'%(ED[np.hypot(mx,my)<5000].sum()/1000))
    np.savez_compressed(OUT+'roads.npz',X=X,Y=Y,Z=z,fix=fix,I=I,off=off,SG=SG,B=B,LVL=LVL,C=C,ow=np.array([s['ow'] for s in seg]),nm=np.array([s['nm'] for s in seg],dtype=object),su=np.array([s['su'] for s in seg],dtype=object),hw=hw3,sh=sh,gL=gL,gR=gR,NX=NX,NY=NY,CL=np.array(CL),deg=deg,cross=np.array([(EA[c_[0]],EB[c_[0]],c_[1],EA[c_[2]],EB[c_[2]],c_[3],c_[5]) for c_ in CR],float)); say('saved')
