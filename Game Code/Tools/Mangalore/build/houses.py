"""Mangalore building types. build(kind,a,b,floors,seed,ell) -> MB. a = width along the street, b = depth, front at -y, z = 0 finished ground."""
from kit import *
HF=3.05
def outline(a,b,ell=None):
    """ell=(fa,fb): the front right corner fa*a x fb*b is missing"""
    x,y=a/2,b/2
    if not ell: return [(-x,-y),(x,-y),(x,y),(-x,y)]
    cx,cy=x-ell[0]*a,-y+ell[1]*b; return [(-x,-y),(cx,-y),(cx,cy),(x,cy),(x,y),(-x,y)]
def plinth(m,out,h,mat='H_Plinth',proj=.05,deep=3.2):
    run(m,mat,out,-proj,.1,-deep,h-.002,skip='kb',top=h)
def fill_ops(m,M,ops,L=None):
    for o in ops:
        k=o[4]
        if k in('wood','alu','vent'): window(m,M,*o[:4],kind=k,shade=o[5] if len(o)>5 else True,ac=o[6] if len(o)>6 else False,L=L)
        elif k=='door': door(m,M,*o[:4])
        elif k=='dark': m.boxes('H_Dark',[(o[0],o[1],.5,.501,o[2],o[3])],skip='krltb',M=M); a,b,c,d=o[:4]; quads(m,'H_Dark',M,[(((x,.16,c),(x,.5,c),(x,.5,d),(x,.16,d)),n,((.16,c),(.5,c),(.5,d),(.16,d))) for x,n in((a,(1,0,0)),(b,(-1,0,0)))]+[(((a,.16,z),(b,.16,z),(b,.5,z),(a,.5,z)),n,((a,.16),(b,.16),(b,.5),(a,.5))) for z,n in((c+.002,NU),(d,ND))])          # closed on all sides, nobody looks through the house
def plan(m,L,z,front,wk,big=0.,keep=None,dens=.8,acp=.12,shade=True):
    r=m.r; n=max(1,int(L/3.0)); bay=L/n; O=[]
    if L<1.5: return O
    for i in range(n):
        c=(i+.5)*bay+r.uniform(-.15,.15)*(bay>2.6)
        if keep and any(a-.25<c+.9 and c-.9<b+.25 for a,b in keep): continue
        t=r.random()
        if front or t<dens*.75: w=min(bay-.7,r.choice([1.35,1.65,1.8])+big); O.append((c-w/2,c+w/2,z+.85-.35*(big>0),z+2.18,wk,shade,r.random()<acp)) if w>.6 else None
        elif t<dens: w=.62; O.append((c-w/2,c+w/2,z+1.55,z+2.15,'vent',False))
    return O
def terrace(m,out,z,style,tanks=1,mumty=True):
    r=m.r; R=rects(out)
    for x0,x1,y0,y1 in R: m.boxes('H_Terrace',[(x0,x1,y0,y1,z-.13,z)],skip='frlk')
    big=max(R,key=lambda q:(q[1]-q[0])*(q[3]-q[2])); x0,x1,y0,y1=big; h=float(r.choice([.6,.8,.95])); parapet(m,out,z,h)
    if style=='sheet' and x1-x0>4 and y1-y0>4:                                       # steel roof over the terrace, very common here
        q=.35; zt=z+2.5; xs=np.linspace(x0+q,x1-q,max(2,round((x1-x0)/3.4)+1)); ys=np.linspace(y0+q,y1-q,max(2,round((y1-y0)/3.4)+1)); PO=[(x,y) for x in xs for y in ys if y in(ys[0],ys[-1]) or x in(xs[0],xs[-1])]; m.boxes('H_Rail',[(x-.03,x+.03,y-.03,y+.03,z,zt-.06) for x,y in PO],flat='tb'); m.boxes('H_Rail',[(x-.07,x+.07,y-.07,y+.07,z,z+.008) for x,y in PO],skip='b'); m.boxes('H_Rail',[(x0+q-.03,x1-q+.03,y-.03,y+.03,zt-.06,zt) for y in ys]+[(x-.03,x+.03,y0+q+.03,y1-q-.03,zt-.06,zt) for x in xs])
        gable(m,x0+.1,x1-.1,y0+.1,y1-.1,zt,pitch=13,over=.45,axis='x' if x1-x0>=y1-y0 else 'y',mat='H_Sheet',wallmat='H_Sheet',gend=.25,under=False)
        if tanks and r.random()<.6: tank(m,x0+1.,y1-1.,z+.02)
        return
    if mumty and (x1-x0)>5.5 and (y1-y0)>5.5: 
        w,d=2.5,min(3.6,(y1-y0)*.42); sx=1 if r.random()<.5 else -1; mx0=x1-w if sx>0 else x0; my0=y1-d; o=[(mx0,my0),(mx0+w,my0),(mx0+w,y1),(mx0,y1)]; dx=(w-.85)/2
        for i in range(4): M=frame(o[i],o[(i+1)%4]); L=math.dist(o[i],o[(i+1)%4]); ops=[(dx,dx+.85,z,z+2.0,'door')] if i==0 else []; wall(m,M,L,z,z+2.35,ops,cs=ends(o,i)); fill_ops(m,M,ops)
        m.boxes('H_Trim',[(mx0-.3,mx0+w+.3,my0-.45,y1+.15,z+2.35,z+2.47)]); m.boxes('H_Terrace',[(mx0-.28,mx0+w+.28,my0-.43,y1+.13,z+2.47,z+2.475)],skip='frlkb')
        for t in range(tanks): m.boxes('H_Trim',[(mx0+.25+t*1.2,mx0+1.35+t*1.2,my0+.6,my0+1.7,z+2.47,z+2.6)],flat='b'); tank(m,mx0+.8+t*1.2,my0+1.15,z+2.6)
    else:
        for t in range(tanks): tx,ty=x0+1.+t*1.3,y1-1.; m.boxes('H_Trim',[(tx-.6,tx+.6,ty-.6,ty+.6,z,z+.55)],flat='b'); tank(m,tx,ty,z+.55)
def stories(m,out,z0,nf,wk,front=(0,),skipf={},hf=HF,band=True,dens=.8,acp=.12,big=0.,wmat=None,shade=True):
    for f in range(nf):
        z=z0+f*hf
        for i in range(len(out)):
            p,q=out[i],out[(i+1)%len(out)]; L=math.dist(p,q); M=frame(p,q); ex=skipf.get((i,f),skipf.get((i,None)))
            if ex=='none': continue
            keep=[(o[0],o[1]) for o in ex] if ex else None; ops=plan(m,L,z,i in front,wk,big if i in front else 0,keep,dens,acp if f>0 else acp*.4,shade)+(list(ex) if ex else []); wall(m,M,L,z,z+hf,ops,mat=(wmat or {}).get((i,f),'H_Wall'),cs=ends(out,i)); fill_ops(m,M,ops,L)
        if band: run(m,'H_Trim',out,-.03,.02,z+hf-.13,z+hf,skip='k',sides=[i for i in range(len(out)) if skipf.get((i,f),skipf.get((i,None)))!='none'])
def steps(m,x0,x1,y,z,mat='H_Floor'): n=max(1,round(z/.16)); flight(m,mat,np.array([[1.,0,0,x0],[0,1,0,y-n*.28],[0,0,1,0]]),x1-x0,n*.28,0.,z-.005,n,zb=-.4)
# ---------------------------------------------------------------- old tile houses
def tile_house(a,b,nf,seed,ell=None):
    m=MB(seed); r=m.r; ov=.55; a2,b2=a-2*ov,b-2*ov; vd=float(np.clip(b2*.24,1.3,2.3)) if b2>4.6 else 0.; zp=float(r.choice([.35,.45,.6])); h=2.9 if nf==1 else 2.85; x,y=a2/2,b2/2; body=[(-x,-y+vd),(x,-y+vd),(x,y),(-x,y)]; full=[(-x,-y),(x,-y),(x,y),(-x,y)]; plinth(m,full,zp,'H_Laterite' if r.random()<.45 else 'H_Plinth'); m.boxes('H_Floor',[(-x,x,-y,y,zp-.02,zp)],skip='frlkb'); dx=float(r.uniform(-.25,.25))*a2; dw=1.05; u=dx+x; D={(0,0):[(u-dw/2,u+dw/2,zp,zp+2.1,'door')]}; hz=h*nf; stories(m,body,zp,nf,'wood',skipf=D,hf=h,band=nf>1,dens=.75,acp=.03,shade=False)
    m.meta['door']=(dx,-y); steps(m,dx-.8,dx+.8,-y,zp)
    z=zp+hz; pit=float(r.uniform(27,33)); mode=r.random()
    if vd:                                                                          # sit-out with pillars, half wall or bars
        k=max(2,round(a2/2.6)+1); xs=[v for v in np.linspace(-x+.15,x-.15,k)]; zt=z if nf==1 else zp+h
        for v in xs:
            if abs(v-dx)<.55: continue
            if mode<.5: m.cyl('H_Trim',(v,-y+.16,zp),(v,-y+.16,zt-.1),.10,12,False,.085); m.boxes('H_Trim',[(v-.15,v+.15,-y+.01,-y+.31,zp,zp+.3)],flat='b'); m.boxes('H_Trim',[(v-.14,v+.14,-y+.02,-y+.30,zt-.22,zt-.05)],flat='t'); m.lathe('H_Trim',(v,-y+.16,zp+.3),[(.128,0),(.128,.02),(.112,.035),(.100,.05)],20); m.lathe('H_Trim',(v,-y+.16,zt-.30),[(.087,0),(.105,.012),(.105,.03),(.115,.05),(.125,.08)],20)
            else: m.boxes('H_Wood' if mode<.72 else 'H_Trim',[(v-.08,v+.08,-y+.08,-y+.24,zp,zt-.05)],flat='tb'); m.boxes('H_Wood' if mode<.72 else 'H_Trim',[(v-.10,v+.10,-y+.06,-y+.26,zp,zp+.14),(v-.10,v+.10,-y+.06,-y+.26,zt-.27,zt-.20)],flat='tb')
        m.boxes('H_Wood',[(-x,x,-y+.07,-y+.25,zt-.2,zt-.03)])
        M=frame((-x,-y),(x,-y)); 
        for s0,s1 in((0,u-.75),(u+.75,a2)): 
            if s1-s0>.5: (m.boxes('H_Wall',[(s0,s1,.08,.24,zp,zp+.55)],M=M,top=zp+.55,flat='tb'),m.boxes('H_Floor',[(s0,s1,.02,.30,zp+.55,zp+.60)],M=M)) if r.random()<.6 else rail(m,M,s0,s1,zp,'bars',.85,.16)
        for sx in(-1,1): p,q=((-x,-y+vd),(-x,-y)) if sx<0 else ((x,-y),(x,-y+vd)); M2=frame(p,q); m.boxes('H_Wall',[(0,vd,0,.14,zp,zp+.55)],M=M2,top=zp+.55,flat='brl')
        if nf>1: tiles(m,(-x-ov,-y-ov*.9,zp+h-.35),(1,0,0),(0,math.cos(.42),math.sin(.42)),0,a2+2*ov,0,a2+2*ov,(vd+ov*.9)/math.cos(.42))
    yb=-y if nf==1 else -y+vd
    if ell or r.random()<.45: hip(m,-x,x,yb,y,z,pit,ov)
    else: gable(m,-x,x,yb,y,z,pit,ov,'x' if a2>=(y-yb)*.8 else 'y')
    if r.random()<.35: pipe(m,x+.06,y-.5,zp,z)
    return m
# ---------------------------------------------------------------- concrete houses, one to three floors
def flat_house(a,b,nf,seed,ell=None,villa=False):
    m=MB(seed); r=m.r; x,y=a/2,b/2; zp=float(r.choice([.3,.45,.6])); dp=float(np.clip(b*.16,.95,1.7)) if b>5 else .5; side=r.random()<.3 and a>8 and nf>=2; sw=1.05 if side else 0.; wk='wood' if r.random()<(.35 if villa else .72) else 'alu'; full=outline(a,b,ell)
    x1=x-sw; o=[(-x,-y+dp),(x1,-y+dp),(x1,y),(-x,y)] if not ell else outline(a,b-dp,ell); o=[(px,py+dp/2) for px,py in o] if ell else o; plinth(m,o,zp,'H_Laterite' if r.random()<.2 else 'H_Plinth')
    fL=math.dist(o[0],o[1]); pw=float(np.clip(fL*r.uniform(.38,.62),2.4,5.5)); left=r.random()<.5; p0=0. if left else fL-pw; dw=1.05; dc=p0+pw*float(r.uniform(.3,.7)); D={(0,0):[(dc-dw/2,dc+dw/2,zp,zp+2.1,'door')]}
    for f in range(1,nf): D[(0,f)]=[(dc-.45,dc+.45,zp+f*HF,zp+f*HF+2.1,'door')]
    WM={}; clad=villa or r.random()<.25
    if clad: WM[(0,0)]='H_Stone' if r.random()<.5 else 'H_Wall'; WM[(0,nf-1)]='H_Wall2'
    elif r.random()<.35: WM={(i,f):'H_Wall2' for i in range(len(o)) for f in range(nf) if f==0 and nf>1}
    stories(m,o,zp,nf,wk,skipf=D,wmat=WM,acp=.10,big=.35 if villa else 0.); zt=zp+nf*HF; M=frame(o[0],o[1]); X=o[0][0]; Yf=o[0][1]
    m.boxes('H_Floor',[(X+p0,X+p0+pw,Yf-dp+.05,Yf,-.5,zp)],top=zp,flat='kb'); steps(m,X+dc-.75,X+dc+.75,Yf-dp+.05,zp); m.meta['door']=(X+dc,Yf-dp)
    k=2 if pw<4 else 3; rk=str(r.choice(['steel','glass','bars','baluster','wall'],p=[.34,.30,.12,.06,.18] if villa or nf>1 else [.4,.05,.3,.1,.15]))
    for f in range(nf):
        zz=zp+f*HF; full_w=f>0 and r.random()<.4; q0,q1=(0,fL) if full_w else (p0,p0+pw)
        for v in np.linspace(p0+.16,p0+pw-.16,k):
            if abs(v-dc)<.6 and k>2: continue
            s=.13 if not villa else .17; m.boxes('H_Stone' if villa and r.random()<.35 else 'H_Trim',[(v-s,v+s,-dp+.10,-dp+.10+2*s,zz if f==0 else zz,zz+HF-.14)],M=M,flat='tb')
        m.boxes('H_Trim',[(q0-.05,q1+.05,-dp-.12,.02,zz+HF-.15,zz+HF)],M=M,top=zz+HF,flat='k')          # slab over the sit-out = balcony floor
        if f>0:
            m.boxes('H_Floor',[(q0,q1,-dp-.1,0,zz,zz+.012)],M=M,skip='frlkb'); rail(m,M,q0,q1,zz,rk,1.0,-dp+.0)
            for xx in(q0,q1): p=(X+xx,Yf); q=(X+xx,Yf-dp); M2=frame(p,q) if xx==q0 else frame(q,p); rail(m,M2,0,dp,zz,rk,1.0,.0)
        elif r.random()<.55: g0,g1=(p0,dc-.7),(dc+.7,p0+pw); [rail(m,M,*g,zz,'bars' if r.random()<.5 else 'wall',.8,-dp+.12) for g in(g0,g1)]
    tilef=nf<=2 and r.random()<(.30 if villa else .14); st='sheet' if (r.random()<.36 and not villa) else 'open'
    if tilef and not ell: terrace(m,o,zt,'open',1,False) if False else hip(m,o[0][0],o[1][0],o[0][1]-.2,o[2][1],zt,26,.6)
    else: terrace(m,o,zt,st,1+(r.random()<.25),nf>0)
    if side: stairs(m,x1+.03,0,0,0,1,1) if False else stair_out(m,x1+.02,-y+dp+.4,zp,zt if nf<3 else zp+HF*2,sw-.05,b-dp-.8)
    for q in range(int(r.integers(1,3))): pipe(m,-x-.05,float(r.uniform(-y+dp+.6,y-.4)),0,zt+.3)
    if r.random()<.5: meter(m,o[0][0]+dc+.75,Yf,zp+1.3)          # electric meter box
    return m
def meter(m,x,y,z):
    """electric meter in its box with door, window, lock and the pipes of the wires"""
    W='H_White'; m.boxes(W,[(x,x+.30,y-.075,y,z,z+.42)],flat='k',r=.008); m.boxes(W,[(x+.008,x+.292,y-.09,y-.075,z+.008,z+.412)],skip='k',r=.005); m.boxes(W,[(x+.05,x+.25,y-.0935,y-.09,z+v,z+v+.012) for v in(.24,.36)]+[(x+u,x+u+.012,y-.0935,y-.09,z+.252,z+.36) for u in(.05,.238)],skip='k',r=.001); m.boxes(W,[(x+.262,x+.28,y-.098,y-.09,z+.18,z+.215)],skip='k',r=.002); [m.cyl(W,(x-.002,y-.082,z+v),(x-.002,y-.082,z+v+.05),.006,8) for v in(.06,.31)]; m.cyl(W,(x+.09,y-.03,z+.42),(x+.09,y-.03,z+1.05),.0125,10); m.cyl(W,(x+.21,y-.03,z-.65),(x+.21,y-.03,z),.0125,10); [m.boxes(W,[(x+u-.022,x+u+.022,y-.045,y,z+v,z+v+.018)],skip='k',r=.002) for u,v in((.09,.62),(.09,.95),(.21,-.2),(.21,-.55))]
def stair_out(m,x0,y0,z0,z1,w,run):
    """outside stairs along the right wall, flights of one floor, going back and forth"""
    n=max(1,round((z1-z0)/HF)); 
    for f in range(n):
        za=0 if f==0 else z0+f*HF; zb=z0+(f+1)*HF; k=max(2,round((zb-za)/.18)); L=min(run-1.,k*.25); t=L/k; h=(zb-za)/k; ya=y0 if f%2==0 else y0+L; d=1 if f%2==0 else -1; flight(m,'H_Trim',np.array([[d,0,0,x0+(w if d<0 else 0)],[0,d,0,ya],[0,0,1.,0]]),w,L,za,zb,k); e=ya+d*L; m.boxes('H_Trim',[(x0,x0+w,min(e,e+d*1.),max(e,e+d*1.),zb-.15,zb)],flat='f' if d>0 else 'k'); a=np.array([x0+w-.05,ya+d*.5*t,za+h+.9]); b=np.array([x0+w-.05,e,zb+.9]); m.cyl('H_Rail',a,b,.022,6); m.cyl('H_Rail',a-[0,0,.45],b-[0,0,.45],.015,5); m.boxes('H_Rail',[(x0+w-.065,x0+w-.035,ya+d*(i+.5)*t-.015,ya+d*(i+.5)*t+.015,za+(i+1)*h,za+(i+1)*h+.9) for i in range(0,k,3)])
def shed(a,b,nf,seed,ell=None):
    m=MB(seed); r=m.r; x,y=a/2-.2,b/2-.25; t=r.random(); h=float(r.uniform(2.1,2.7)); o=[(-x,-y),(x,-y),(x,y),(-x,y)]; wm='H_Block' if t<.3 else 'H_Laterite' if t<.5 else 'H_Sheet_Wall' if t<.72 else 'H_Wall'; w=2*x; plinth(m,o,.12); op=[(w*.5-min(.5*w*.7,1.2),w*.5+min(.5*w*.7,1.2),.12,2.05,'dark')] if w>1.6 else []
    for i in range(4):
        M=frame(o[i],o[(i+1)%4]); L=math.dist(o[i],o[(i+1)%4]); ops=op if i==0 else ([(L/2-.4,L/2+.4,1.2,1.8,'vent',False)] if r.random()<.4 and L>2 else []); wall(m,M,L,.12,h+(.0 if i==0 else .0),ops,mat=wm,cs=ends(o,i))
        if i==0 and op: (shutter(m,M,*op[0][:4]) if r.random()<.45 else door(m,M,*op[0][:4]) if op[0][1]-op[0][0]<1.5 else fill_ops(m,M,op))
        else: fill_ops(m,M,ops)
    sl=float(r.uniform(.35,.6))
    c=CR; hy=lambda v:h+sl*(v+y)/(2*y)                                                # the part between wall and sloping roof, corners round like below
    for sx in(-1,1): P=np.array([(sx*x,-y+c,h),(sx*x,y-c,h),(sx*x,y-c,hy(y-c)),(sx*x,-y+c,hy(-y+c))]); quads(m,wm,None,[(P,(sx,0,0),P[:,1:]),(((sx*x,y-c,h),(sx*x,y-c,hy(y-c)),(sx*(x-c/2),y-c/2,h+sl),(sx*(x-c/2),y-c/2,h)),((sx,0,0),(sx,0,0),(sx,1,0),(sx,1,0)),((y-c,h),(y-c,hy(y-c)),(y-.3*c,h+sl),(y-.3*c,h)))],h+sl)
    M=frame((x,y),(-x,y)); wall(m,M,2*x,h,h+sl,[],mat=wm,cs=(c,c)); m.boxes(wm,[(-x+c,x-c,y-.12,y-.115,h,h+sl)],skip='krltb'); shed_roof(m,-x,x,-y,y,h+.03,h+sl+.03); m.meta['door']=(0,-y); return m
# ---------------------------------------------------------------- shops, with homes or offices above
def shops(a,b,nf,seed,ell=None,style='home'):
    m=MB(seed); r=m.r; x,y=a/2,b/2; cd=float(np.clip(b*.12,.7,1.5)); zp=float(r.choice([.2,.35,.5])); hg=3.45; o=[(-x,-y+cd),(x,-y+cd),(x,y),(-x,y)] if not ell else [(px,py+cd/2) for px,py in outline(a,b-cd,ell)]; fL=math.dist(o[0],o[1]); plinth(m,o,zp); M=frame(o[0],o[1]); n=max(1,round(fL/3.3)); w=fL/n; ops=[]; X,Yf=o[0]
    m.boxes('H_Floor',[(0,fL,-cd,0,-.6,zp-.03)],M=M,top=zp,flat='kb'); m.boxes('H_Floor',[(0,fL,-cd-.3,-cd,-.6,(zp-.03)/2)],M=M,top=zp,flat='kb')
    for i in range(n): ops.append((i*w+.16,(i+1)*w-.16,zp,zp+2.45,'shop'))
    wall(m,M,fL,zp,zp+hg,ops,rev=.2,cs=ends(o,0))
    for i,q in enumerate(ops):
        if r.random()<.62: goods(m,M,*q[:4],depth=min(2.6,b*.3)); z=q[3]; shutter_roll(m,M,q[0],q[1],z)
        else: shutter(m,M,*q[:4])
        m.meta['boards'].append((X+i*w+.08,X+(i+1)*w-.08,Yf-.10,zp+2.55,zp+hg-.12)); m.meta['lamps'].append((X+(i+.5)*w,Yf-.5,zp+2.4))
    t=r.random()
    if t<.45: P=(X-.05,Yf-cd-.25,zp+2.32); L=fL+.1; s=math.atan2(.38,cd+.25); sheet(m,P,(1,0,0),(0,math.cos(s),math.sin(s)),L,(cd+.25)/math.cos(s),'H_Sheet'); m.boxes('H_Rail',[(X+v-.025,X+v+.025,Yf-cd-.2,Yf-cd-.15,zp-.1,zp+2.33) for v in np.linspace(.05,fL-.05,n+1)],flat='tb'); m.boxes('H_Rail',[(X,X+fL,Yf-cd-.195,Yf-cd-.155,zp+2.285,zp+2.325)],flat='t')
    elif t<.8: m.boxes('H_Trim',[(-.05,fL+.05,-cd,.02,zp+hg-.15,zp+hg)],M=M,top=zp+hg,flat='k')
    for i in range(1,len(o)): MM=frame(o[i],o[(i+1)%len(o)]); L=math.dist(o[i],o[(i+1)%len(o)]); op=[v for v in plan(m,L,zp,False,'wood',dens=.45)]; wall(m,MM,L,zp,zp+hg,op,cs=ends(o,i)); fill_ops(m,MM,op,L)
    zz=zp+hg; wk='alu' if style=='office' or r.random()<.5 else 'wood'; rk=str(r.choice(['steel','bars','wall','glass']))
    if nf>1:
        D={}; bal=style=='home' and r.random()<.75
        if bal:
            for f in range(nf-1): D[(0,f)]=[((i+.5)*w-.45,(i+.5)*w+.45,zz+f*HF,zz+f*HF+2.1,'door') for i in range(0,n,2)]
        if style=='office':
            for f in range(nf-1): D[(0,f)]='none'
        stories(m,o,zz,nf-1,wk,skipf=D,acp=.35,wmat={(0,f):'H_Wall2' for f in range(nf) if r.random()<.35})
        for f in range(nf-1):
            z=zz+f*HF
            if bal:
                m.boxes('H_Trim',[(0,fL,-cd,0,z-.13,z)],M=M,top=z,flat='k'); rail(m,M,0,fL,z,rk,1.,-cd+.05); [rail(m,frame((X,Yf),(X,Yf-cd)) if q==0 else frame((X+fL,Yf-cd),(X+fL,Yf)),0,cd,z,rk) for q in(0,1)]
            if style=='office':
                sill=.75 if r.random()<.5 else .0; wall(m,M,fL,z,z+HF,[(.25,fL-.25,z+sill,z+2.55,'band')],mat='H_Wall2',cs=ends(o,0)); k=max(2,round((fL-.5)/1.25)); xs=np.linspace(.25,fL-.25,k+1); m.boxes('H_BlueGlass',[(p,q,.06,.061,z+sill,z+2.55) for p,q in zip(xs,xs[1:])],M=M,skip='krltb',col=[[float(r.random()),0,0,1]]*k); m.boxes('H_White',[(v-.025,v+.025,.0,.07,z+sill,z+2.55) for v in xs],M=M,flat='tb'); m.boxes('H_White',[(.25,fL-.25,.003,.07,z+sill+(2.55-sill)*q-.02,z+sill+(2.55-sill)*q+.02) for q in(0,.62,1)],M=M,flat='rl')
                if r.random()<.5: a0=float(r.uniform(.3,fL*.4)); a1=min(fL-.3,a0+float(r.uniform(2.5,5))); m.meta['boards'].append((X+a0,X+a1,Yf-.12,z+2.55,z+HF+.35))
    zt=zz+(nf-1)*HF
    if nf==1 and r.random()<.45 and not ell: 
        if r.random()<.5: gable(m,-x+.3,x-.3,-y+cd,y-.3,zz,27,.5,'x' if a>b else 'y')
        else: gable(m,-x+.2,x-.2,-y+cd,y-.2,zz,14,.4,'x' if a>b else 'y',mat='H_Sheet',wallmat='H_Wall',under=False)
    else: terrace(m,o,zt,'sheet' if r.random()<.42 else 'open',1+(nf>2),nf>1)
    if nf>=2 and r.random()<.30: hoarding(m,X+fL*.5,Yf+1.2,zt,min(fL*.8,9.),float(r.uniform(2.6,4.)))
    for q in range(2): pipe(m,x+.05 if not ell else -x-.05,float(r.uniform(-y+cd+.5,y-.5)),0,zt)
    m.meta['door']=(0,-y); return m
def shutter_roll(m,M,a,b,z):
    """the round cover of a rolled up shutter, with the bottom rail hanging out"""
    t=np.linspace(0,1,9)*math.pi/2; pr=[(.02,z)]+[(.02+.11*(1-math.cos(v)),z-.19-.11*math.sin(v)) for v in t]+[(.24,z-.30)]; Q=[]; nr=[(-1,0)]+[(-math.cos(v),-math.sin(v)) for v in t]+[(0,-1)]
    for (y0,z0),(y1,z1),n0,n1 in zip(pr,pr[1:],nr,nr[1:]): Q.append((((a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1)),((0,*n0),(0,*n0),(0,*n1),(0,*n1)),((a,z0),(b,z0),(b,z1-y1),(a,z1-y1))))
    quads(m,'H_Shutter',M,Q,z); m.boxes('H_Shutter',[(a+.03,b-.03,.10,.15,z-.345,z-.295),(a+.03,b-.03,.092,.10,z-.345,z-.333)],M=M,flat='rl'); m.boxes('H_Shutter',[(a+(b-a)*f-.05,a+(b-a)*f+.05,.066,.10,z-.335,z-.325) for f in(.25,.75)],M=M)
def hoarding(m,x,y,z,w,h):
    n=max(2,round(w/2.2)); xs=np.linspace(x-w/2,x+w/2,n+1); m.boxes('H_Grill',[(v-.04,v+.04,y+.0,y+.08,z,z+1.2+h) for v in xs],flat='b'); m.boxes('H_Grill',[(x-w/2,x+w/2,y+.004,y+.07,z+1.2+h*q,z+1.27+h*q) for q in(0,.33,.66,.97)]); [m.cyl('H_Grill',(v,y+.05,z+1.2+h*.7),(v,y+1.9,z),.035,5,False) for v in xs]; m.boxes('H_Grill',[(v-.10,v+.10,yy-.10,yy+.10,z,z+.012) for v in xs for yy in(y+.04,y+1.9)],skip='b'); m.meta['boards'].append((x-w/2,x+w/2,y-.06,z+1.2,z+1.2+h,'big'))
# ---------------------------------------------------------------- flats and towers
def washing(m,M,a0,a1,y,z,n,c):
    """clothes on a line in the balcony: they hang, sag and fold"""
    zl=lambda x:z+1.97-.05*(1-((x-(a0+a1)/2)/((a1-a0)/2))**2); xs=np.linspace(a0+.06,a1-.06,9); m.rods('H_White',[(p,y,zl(p)) for p in xs[:-1]],[(p,y,zl(p)) for p in xs[1:]],.0025,4,M); g=np.random.default_rng(int(c*1e9))
    for j in range(n):
        x0=a0+.3+j*.42; w,h=.32,float(g.uniform(.45,.80)); ph=float(g.uniform(0,6)); k,l=9,7; u,v=np.meshgrid(np.linspace(0,1,k),np.linspace(0,1,l)); narrow=1-.10*np.sin(v*np.pi)*float(g.random()); xx=x0+w/2+(u-.5)*w*narrow; yy=y+.016*np.sin(u*8+ph)*np.minimum(1,v*2.2)+.009*np.sin(u*17+v*4+ph); zz=zl(xx)-v*h-.012*np.cos(u*np.pi*2+ph)*v; P=np.stack([xx,yy,zz],-1); du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=np.cross(du,dv).reshape(-1,3); P=P.reshape(-1,3); i=(np.arange(k-1)+np.arange(l-1)[:,None]*k).ravel(); m.put('H_Cloth',P@M[:,:3].T+M[:,3],np.concatenate([np.stack([i,i+1,i+k+1],1),np.stack([i,i+k+1,i+k],1)]),N@M[:,:3].T,[(c+j*.137)%1,0,0,1],np.stack([P[:,0],P[:,2]],1))
def flats(a,b,nf,seed,ell=None):
    m=MB(seed); r=m.r; x,y=a/2,b/2; bd=1.25; stilt=nf>=4 and r.random()<.6; hg=2.9 if stilt else 3.05; zp=.15 if stilt else .6; o=[(-x,-y+bd),(x,-y+bd),(x,y-bd),(-x,y-bd)] if not ell else [(px,py) for px,py in outline(a,b-2*bd,ell)]; hi=nf>9; wk='alu'; rk=str(r.choice(['steel','bars','wall','glass'],p=[.3,.2,.3,.2])); plinth(m,o,zp)
    if stilt:
        R=rects(o); 
        for x0,x1,y0,y1 in R:
            m.boxes('H_Trim',[(u-.17,u+.17,v-.26,v+.26,zp,zp+hg) for u in np.linspace(x0+.2,x1-.2,max(2,round((x1-x0)/4.4)+1)) for v in np.linspace(y0+.3,y1-.3,max(2,round((y1-y0)/4.8)+1))],flat='tb'); m.boxes('H_Terrace',[(x0,x1,y0,y1,zp-.02,zp)],skip='frlkb'); m.boxes('H_Trim',[(x0,x1,y0,y1,zp+hg-.02,zp+hg)],skip='frlkt')
        cx=(o[0][0]+o[1][0])/2; q=[(cx-2.6,-1.5),(cx+2.6,-1.5),(cx+2.6,y-bd-.4),(cx-2.6,y-bd-.4)]; [wall(m,frame(q[i],q[(i+1)%4]),math.dist(q[i],q[(i+1)%4]),zp,zp+hg,[(1.9,3.3,zp,zp+2.2,'dark')] if i==0 else [],cs=(CR,CR)) for i in range(4)]
    else: stories(m,o,zp,1,wk,skipf={(0,0):[(math.dist(o[0],o[1])/2-.9,math.dist(o[0],o[1])/2+.9,zp,zp+2.3,'door')]},band=True)
    z0=zp+hg; nn=nf-1 if True else nf; stories(m,o,z0,nn,wk,front=(0,2),band=not hi,dens=.7,acp=.22 if not hi else .08,shade=nf<=8,wmat={(i,f):'H_Wall2' for i in(1,3) for f in range(nn)} if r.random()<.4 else None)
    for sd in(0,2) if not ell else (0,):                                             # stacks of balconies, front and back
        p,q=o[sd],o[(sd+1)%len(o)]; L=math.dist(p,q); M=frame(p,q); k=max(1,round(L/8.5)); bw=float(np.clip(L/k*.42,2.2,3.8)); cs=[(i+.5)*L/k for i in range(k)]
        for c in cs:
            a0,a1=c-bw/2,c+bw/2
            for f in range(nn):
                z=z0+f*HF; m.boxes('H_Trim',[(a0-.05,a1+.05,-bd,.0,z-.12,z)],M=M,top=z,skip='k'); m.boxes('H_Dark',[(a0+.1,a1-.1,-.004,-.003,z,z+2.25)],M=M,skip='krltb'); m.boxes('H_White',[(a0+.1+(bw-.2)*q_-.03,a0+.1+(bw-.2)*q_+.03,-.03,.0,z,z+2.25) for q_ in(0.02,.35,.66,.98)],M=M,flat='ktb'); m.boxes('H_White',[(a0+.1+(bw-.2)*.02+.03,a0+.1+(bw-.2)*.98-.03,-.026,.0,zz,zz+.045) for zz in(z+.0,z+2.205)],M=M,flat='krl'); rail(m,M,a0,a1,z,rk if not hi else ('wall' if rk=='wall' else 'steel'),1.0,-bd+.06); m.boxes('H_Wall2',[(a0-.06,a0+.06,-bd,0,z,z+HF-.12),(a1-.06,a1+.06,-bd,0,z,z+HF-.12)],M=M,top=z+HF,flat='ktb')
                if r.random()<.30 and not hi: washing(m,M,a0,a1,-bd+.36,z,int(r.integers(2,6)),(r.random(),float(r.random()))[1])
    zt=z0+nn*HF; terrace(m,o,zt,'sheet' if nf<6 and r.random()<.3 else 'open',2+(nf>5),True)
    if nf>5: R=max(rects(o),key=lambda q:(q[1]-q[0])*(q[3]-q[2])); cx,cy=(R[0]+R[1])/2,(R[2]+R[3])/2; m.boxes('H_Wall',[(cx-2.4,cx+2.4,cy-3,cy+3,zt,zt+4.2)],top=zt+4.2,flat='tb'); m.boxes('H_Trim',[(cx-2.6,cx+2.6,cy-3.2,cy+3.2,zt+4.2,zt+4.35)])
    for q in range(4): pipe(m,(x+.06)*(1 if q%2 and not ell else -1),float(r.uniform(-y+bd+.5,y-bd-.5)),0,zt)
    m.meta['door']=(0,-y); return m
def institute(a,b,nf,seed,ell=None):
    """school, college, office or hospital block: open corridor in front with pillars"""
    m=MB(seed); r=m.r; x,y=a/2,b/2; cd=2.1 if b>8 else 1.2; zp=.6; o=[(-x,-y+cd),(x,-y+cd),(x,y),(-x,y)] if not ell else [(p,q+cd/2) for p,q in outline(a,b-cd,ell)]; fL=math.dist(o[0],o[1]); plinth(m,o,zp); X,Yf=o[0]; M=frame(o[0],o[1]); m.boxes('H_Plinth',[(0,fL,-cd,0,-3.,zp)],M=M,top=zp,flat='kb'); D={}; hf=3.3; k=max(2,round(fL/3.6)); w=fL/k; hall=int(k//2)
    for f in range(nf): D[(0,f)]=[((i+.5)*w-1.55,(i+.5)*w-.65,zp+f*hf,zp+f*hf+2.1,'door') for i in range(k)]+[((i+.5)*w-.35,(i+.5)*w+1.45,zp+f*hf+.9,zp+f*hf+2.2,'wood',False) for i in range(k)]
    stories(m,o,zp,nf,'wood',front=(2,),skipf=D,hf=hf,dens=.95,acp=.10)
    for f in range(nf):
        z=zp+f*hf; m.boxes('H_Trim',[(0,fL,-cd-.1,0,z+hf-.16,z+hf)],M=M,top=z+hf,flat='k'); m.boxes('H_Trim',[(i*w-.16,i*w+.16,-cd,-cd+.32,z,z+hf-.16) for i in range(k+1)],M=M,flat='tb'); m.boxes('H_Trim',[(i*w-.18,i*w+.18,-cd-.02,-cd+.34,zz,zz+.10) for i in range(k+1) for zz in(z,z+hf-.26)],M=M,flat='tb'); m.boxes('H_Floor',[(0,fL,-cd,0,z,z+.01)],M=M,skip='frlkb')
        for i in range(k):
            if f==0 and i==hall: continue
            rail(m,M,i*w+.16,(i+1)*w-.16,z,'wall' if r.random()<.0 or nf<3 else 'bars',1.,-cd+.12)
    steps(m,X+hall*w+.2,X+(hall+1)*w-.2,Yf-cd,zp); zt=zp+nf*hf
    if nf<=2 and r.random()<.55 and not ell: hip(m,-x+.1,x-.1,-y+.1,y-.1,zt,25,.7)
    else: terrace(m,o,zt,'open',3,True)
    m.meta['door']=(X+(hall+.5)*w,-y); return m
def factory(a,b,nf,seed,ell=None):
    m=MB(seed); r=m.r; x,y=a/2-.4,b/2-.4; h=float(np.clip(4.2+.02*a*b**.5,4.2,7.5)); o=[(-x,-y),(x,-y),(x,y),(-x,y)]; plinth(m,o,.2); ax='x' if a>=b else 'y'
    for i in range(4):
        M=frame(o[i],o[(i+1)%4]); L=math.dist(o[i],o[(i+1)%4]); ops=[(L/2-2.,L/2+2.,.2,4.,'gate')] if i==0 and L>6 else []; n=max(1,int(L/5)); ops+=[((j+.5)*L/n-.8,(j+.5)*L/n+.8,h-1.3,h-.5,'vent',False) for j in range(n) if not(ops and abs((j+.5)*L/n-L/2)<3.)]; wall(m,M,L,.2,h,ops,mat='H_Block' if r.random()<.4 else 'H_Wall',cs=ends(o,i)); fill_ops(m,M,[q for q in ops if q[4]=='vent']); [shutter(m,M,*q[:4]) for q in ops if q[4]=='gate']
    gable(m,-x,x,-y,y,h,15,.5,ax,mat='H_Sheet',wallmat='H_Sheet_Wall',under=False); m.meta['door']=(0,-y); return m
def church(a,b,nf,seed,ell=None):
    m=MB(seed); r=m.r; x,y=a/2-.6,b/2-.6; h=6.5; zp=.7; tw=min(3.4,a*.2); o=[(-x,-y+tw),(x,-y+tw),(x,y),(-x,y)]; plinth(m,o,zp); n=max(3,int((b-tw)/3.6))
    for i in range(1,4):
        M=frame(o[i],o[(i+1)%4]); L=math.dist(o[i],o[(i+1)%4]); k=max(1,int(L/3.6)); ops=[((j+.5)*L/k-.55,(j+.5)*L/k+.55,zp+1.6,zp+4.4,'wood',False) for j in range(k)]; wall(m,M,L,zp,zp+h,ops,cs=(CR if i>1 else 0.,CR if i<3 else 0.)); fill_ops(m,M,ops); [m.cyl('H_Trim',M[:,:3]@np.array([q,-.02,zp+4.4])+M[:,3],M[:,:3]@np.array([q,.1,zp+4.4])+M[:,3],.72,18) for q in [(j+.5)*L/k for j in range(k)]]
    gable(m,-x,x,-y+tw*.7,y,zp+h,34,.5,'y'); hf=zp+h+math.tan(math.radians(34))*x; M=frame((-x,-y+tw*.7),(x,-y+tw*.7)); L=2*x
    for q,(w,z0,z1) in enumerate(((1.,zp,zp+h),(.72,zp+h,zp+h+2.),(.45,zp+h+2.,hf+1.2),(.2,hf+1.2,hf+2.6))): c=L/2; ops=[(c-1.2,c+1.2,zp,zp+3.4,'door'),(c-L*.32-.55,c-L*.32+.55,zp,zp+2.5,'door'),(c+L*.32-.55,c+L*.32+.55,zp,zp+2.5,'door')] if q==0 else []; M2=M.copy(); a0=c-w*L/2; M2[:,3]=M[:,:3]@np.array([a0,0,0])+M[:,3]; ops=[(u-a0,v-a0,*z) for u,v,*z in ops]; wall(m,M2,w*L,z0,z1,ops,rev=.4) if not q else m.boxes('H_Wall',[(0,w*L,-.012,.45,z0,z1)],M=M2,flat='tb'); fill_ops(m,M2,ops); m.boxes('H_Trim',[(-.12,w*L+.12,-.12,.5,z1-.18,z1)],M=M2)
    m.cyl('H_Trim',(0,-y+tw*.7-.06,zp+h+1.2),(0,-y+tw*.7+.02,zp+h+1.2),.9,24); m.cyl('H_Glass',(0,-y+tw*.7-.08,zp+h+1.2),(0,-y+tw*.7,zp+h+1.2),.72,24)
    for sx in(-1,1):
        c=(sx*(x-tw*.35),-y+tw*.5); 
        for q,(w,z0,z1) in enumerate(((tw/2,0,zp+h+.4),(tw*.44,zp+h+.4,zp+h+3.6),(tw*.36,zp+h+3.6,zp+h+6.2))): m.boxes('H_Wall',[(c[0]-w,c[0]+w,c[1]-w,c[1]+w,z0,z1)],top=z1,flat='tb'); m.boxes('H_Trim',[(c[0]-w-.12,c[0]+w+.12,c[1]-w-.12,c[1]+w+.12,z1-.2,z1)]); m.boxes('H_Dark',[(c[0]-.42,c[0]+.42,c[1]-w-.012,c[1]+w+.012,z0+(z1-z0)*.3,z0+(z1-z0)*.8),(c[0]-w-.012,c[0]+w+.012,c[1]-.42,c[1]+.42,z0+(z1-z0)*.3,z0+(z1-z0)*.8)]) if q else None
        z=zp+h+6.2; w=tw*.36; m.cyl('H_Trim',(*c,z),(*c,z+3.4),w*1.2,8,False,.05); m.boxes('H_Rail',[(c[0]-.04,c[0]+.04,c[1]-.04,c[1]+.04,z+3.3,z+4.7),(c[0]-.4,c[0]+.4,c[1]-.04,c[1]+.04,z+4.1,z+4.2)])
    m.boxes('H_Trim',[(-.09,.09,-y+tw*.7+.1,-y+tw*.7+.28,hf+2.6,hf+4.9),(-.62,.62,-y+tw*.7+.1,-y+tw*.7+.28,hf+3.8,hf+4.0)]); steps(m,-2.4,2.4,-y+tw*.7-.0,zp); m.meta['door']=(0,-y); return m
def temple(a,b,nf,seed,ell=None):
    m=MB(seed); r=m.r; x,y=a/2-.7,b/2-.7; zp=.6; h=3.0; o=[(-x,-y),(x,-y),(x,y),(-x,y)]; plinth(m,o,zp,'H_Laterite'); hw=min(x,3.2)
    for i in range(4): M=frame(o[i],o[(i+1)%4]); L=math.dist(o[i],o[(i+1)%4]); ops=[(L/2-1.1,L/2+1.1,zp,zp+2.4,'dark')] if i==0 else [((j+.5)*L/max(1,int(L/3))-.4,(j+.5)*L/max(1,int(L/3))+.4,zp+1.2,zp+2.,'vent',False) for j in range(max(1,int(L/3)))]; wall(m,M,L,zp,zp+h,ops,cs=ends(o,i)); fill_ops(m,M,ops)
    for q in range(3): run(m,'H_Trim',o,-.06,.02,zp+.3+q*.9,zp+.42+q*.9,skip='k',gaps={0:[(x-1.1,x+1.1)]})
    hip(m,-x,x,-y,y,zp+h,30,.8); z=zp+h+min(x,y)*.45
    if min(a,b)>7: q=min(2.6,min(x,y)*.45); c=[(-q,-q+y*.2),(q,-q+y*.2),(q,q+y*.2),(-q,q+y*.2)]; [wall(m,frame(c[i],c[(i+1)%4]),2*q,z,z+2.2,[],cs=(CR,CR)) for i in range(4)]; hip(m,-q,q,-q+y*.2,q+y*.2,z+2.2,42,.7); m.cyl('H_Brass',(0,y*.2,z+2.22+q*.9),(0,y*.2,z+3.2+q*.9),.16,10,True,.02)
    g=[(-hw,-y-.05),(hw,-y-.05)]; w=min(2.4,hw)
    for q in range(4): k=1-q*.2; m.boxes('H_Wall2',[(-w*k,w*k,-y-.9*k,-y+.3,zp+2.9+q*.95,zp+3.8+q*.95)],top=zp+3.8+q*.95,flat='tb'); m.boxes('H_Trim',[(-w*k-.12,w*k+.12,-y-.9*k-.12,-y+.4,zp+3.75+q*.95,zp+3.85+q*.95)]); n=int(w*k*2/.42); [(m.lathe('H_Brass',(-w*k+(j+.5)*2*w*k/n,-y-.9*k-.01,zp+3.02+q*.95),[(.078,0),(.080,.03),(.050,.05),(.062,.14),(.056,.20),(.040,.26),(.066,.33),(.060,.37),(.026,.40),(.036,.44),(.036,.49),(.028,.52),(.012,.56),(0,.58)],12,sq=(1.25,1.)),m.boxes('H_Brass',[(-w*k+(j+.5)*2*w*k/n-.10,-w*k+(j+.5)*2*w*k/n+.10,-y-.9*k-.09,-y-.9*k,zp+2.99+q*.95,zp+3.02+q*.95)],flat='k')) for j in range(n)]
    m.boxes('H_Trim',[(sx*w-.18,sx*w+.18,-y-.95,-y-.6,zp,zp+2.9) for sx in(-1,1)],flat='tb'); m.boxes('H_Trim',[(sx*w-.22,sx*w+.22,-y-.99,-y-.56,zz,zz+.12) for sx in(-1,1) for zz in(zp,zp+.42,zp+2.45,zp+2.72)],flat='b'); m.boxes('H_Floor',[(-w-.3,w+.3,-y-1.1,-y,-.6,zp)],flat='kb'); steps(m,-1.2,1.2,-y-1.1,zp); m.cyl('H_Brass',(0,-y-3.,0),(0,-y-3.,7.),.09,10); m.meta['door']=(0,-y-1.); return m
def mosque(a,b,nf,seed,ell=None):
    m=MB(seed); r=m.r; x,y=a/2-.5,b/2-.5; zp=.6; h=3.6; nf=max(1,min(nf,3)); o=[(-x,-y),(x,-y),(x,y),(-x,y)]; plinth(m,o,zp)
    for f in range(nf):
        z=zp+f*h
        for i in range(4):
            M=frame(o[i],o[(i+1)%4]); L=math.dist(o[i],o[(i+1)%4]); k=max(1,round(L/2.9)); w=L/k; ops=[((j+.5)*w-.65,(j+.5)*w+.65,z+(0 if f==0 and i==0 else .8),z+2.3,'door' if f==0 and i==0 and j==k//2 else 'alu',False) for j in range(k)]; wall(m,M,L,z,z+h,ops,cs=ends(o,i)); fill_ops(m,M,ops)
            for j in range(k): 
                q=M[:,:3]@np.array([(j+.5)*w,-.05,z+2.3])+M[:,3]; e=M[:,0]; up=np.array([0,0,1.]); t=np.linspace(0,np.pi,17); T=np.stack([e,up,np.cross(e,up),q],1); m.plate('H_Wall2',[(.72*np.cos(v),.72*np.sin(v)**.8) for v in t],-.045,.0,M=T,c=.009,soft=False); m.plate('H_Trim',[(.60*np.cos(v),.03+.58*np.sin(v)**.8) for v in t],.0,.012,M=T,c=.002)
        run(m,'H_Trim',o,-.08,.02,z+h-.2,z+h)
    zt=zp+nf*h; terrace(m,o,zt,'open',1,False); R=min(x,y)*.5; m.cyl('H_Wall',(0,y*.1,zt),(0,y*.1,zt+1.5),R,28,False); m.dome(('H_Green' if r.random()<.6 else 'H_White'),(0,y*.1,zt+1.5),R,R*1.25,28,12,[1.,1.08,1.1,1.02,.86,.62,.34,.12,.0]); m.cyl('H_Brass',(0,y*.1,zt+1.5+R*1.22),(0,y*.1,zt+2.9+R*1.22),.07,8,True,.02)
    for sx in(-1,1): 
        c=(sx*(x-.9),-y+.9); m.cyl('H_Wall',(*c,zt),(*c,zt+7.),.85,14,False,.72); m.cyl('H_Trim',(*c,zt+5.2),(*c,zt+5.4),1.15,14); m.cyl('H_Trim',(*c,zt+7.),(*c,zt+7.2),1.05,14); m.dome('H_Green',(*c,zt+7.2),.8,1.5,14,8,[1.,1.08,1.05,.9,.62,.3,.0]); m.cyl('H_Brass',(*c,zt+8.6),(*c,zt+9.4),.04,6)
    m.meta['door']=(0,-y); return m
KINDS=dict(tile=tile_house,flat=flat_house,villa=lambda *a,**k:flat_house(*a,villa=True,**k),shed=shed,shop=shops,office=lambda *a,**k:shops(*a,style='office',**k),flats=flats,inst=institute,factory=factory,church=church,temple=temple,mosque=mosque)
def build(kind,a,b,nf,seed,ell=None): return KINDS[kind](a,b,nf,seed,ell=ell)
if __name__=='__main__':
    G=GLB(); T=[('tile',11,9,1),('tile',9,12,1),('tile',12,11,2),('flat',9,10,1),('flat',10,11,2),('flat',11,12,2,(.4,.35)),('villa',12,13,2),('flat',9,12,3),('shed',4,4,1),('shop',10,8,1),('shop',13,11,3),('office',18,16,5),('flats',22,16,5),('flats',26,20,14),('inst',34,12,3),('factory',24,16,1),('church',16,30,1),('temple',12,14,1),('mosque',14,16,2)]; x=0; info=[]
    for i,t in enumerate(T): m=build(t[0],t[1],t[2],t[3],100+i,t[4] if len(t)>4 else None); x+=t[1]/2+3; info.append((t[0],t[3],round(x,1),m.tris())); G.add(f'SM_Test_{i:02d}',m.merged(x,0,0)); x+=t[1]/2+3
    print(info); print('MB',G.save(OUT+'glb/test_houses.glb')/1e6)
