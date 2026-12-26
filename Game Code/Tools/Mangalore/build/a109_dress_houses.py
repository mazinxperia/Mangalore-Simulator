"""Dresses all 82,000 houses by rules: every house gets its own fixed look from its place on the map, its kind, its area, its age and how rich it is; colours never repeat next door. Uses anchors.json (a107), dress.glb (a108).
-> inst/house_*.bin with new colours (first ones kept in inst/house_first/), inst/dr_*.bin, index group Dress. args: <pylib>"""
import sys,os,shutil; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; from a9_instances import index; from scipy.spatial import cKDTree; import collections
D=OUT+'inst/'; rg=np.random.default_rng(240612); J=json.load(open(D+'index.json')); AN={int(k):v for k,v in json.load(open(OUT+'anchors.json')).items()}; F0=D+'house_first/'; os.makedirs(F0,exist_ok=True); HF=3.05
HS=[q for q in J['Houses']]; [shutil.copy(D+q['file']+'.bin',F0+q['file']+'.bin') for q in HS if not os.path.exists(F0+q['file']+'.bin')]
R=[np.fromfile(F0+q['file']+'.bin','<f4').reshape(-1,18).astype(np.float64) for q in HS]; mid=[int(q['mesh'][-3:]) for q in HS]; ID=np.concatenate([np.full(len(r),m) for r,m in zip(R,mid)]); A=np.concatenate(R); n=len(A); X=A[:,0]/100; Y=-A[:,1]/100; Z=A[:,2]/100; YAW=-2*np.arctan2(A[:,5],A[:,6]); S=A[:,7:10]; CD=A[:,10:18].copy(); KIND=np.array([AN[m]['kind'] for m in ID]); NF=np.array([AN[m]['nf'] for m in ID]); say('houses',n)
BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); occ=lambda x,y:BR[np.clip(((y+E)*2).astype(int),0,BR.shape[0]-1),np.clip(((x+E)*2).astype(int),0,BR.shape[1]-1)]
# ---- areas: name, middle, share of old houses (+age), how rich, colours, what is common there
s2l=lambda c:[((v/255+.055)/1.055)**2.4 for v in c]; hx=lambda s:s2l([int(s[i:i+2],16) for i in(0,2,4)])
CREAM,WHITE,LEMON,OCHRE,PEACH,MINT,SKY,PINK,TERRA,GREY,SAND,LILAC,BRICK,BLUE,AQUA,OLIVE,COFFEE,PISTA,CORAL,STEEL='E8DEC4','EDEAE0','EBDC9C','CFA35F','E3BFA2','BFD3B8','AFCBDB','DDB4B0','BE7A5C','B9BBB6','D3C09A','C9BBD6','A8583F','6F97B8','8FC4BE','A9A878','A98C6E','C9D79B','DE9478','8E9AA3'
AREA=[('Pumpwell',-504,695,0.,.5,[CREAM,WHITE,LEMON,PEACH,SKY,TERRA,GREY,SAND,CORAL]),('Kankanady',-1290,400,.05,.5,[CREAM,LEMON,PINK,MINT,WHITE,OCHRE,AQUA,SAND]),('Hampankatta',-2845,487,.18,.45,[OCHRE,CREAM,LEMON,TERRA,PINK,AQUA,GREY,SAND,COFFEE,MINT]),('Bunder',-3650,-420,.25,.25,[BLUE,OCHRE,AQUA,BRICK,LEMON,GREY,MINT,COFFEE,PINK,SAND]),('Station',-2770,-142,.15,.4,[CREAM,OCHRE,GREY,PEACH,SAND,LEMON,SKY]),('Mangaladevi',-2464,-1586,.10,.45,[LEMON,CREAM,PINK,SKY,TERRA,MINT,LILAC,WHITE]),('Kudroli',-4017,1373,.12,.35,[AQUA,PINK,LEMON,BLUE,MINT,CREAM,CORAL,PISTA]),('Lalbagh',-3242,2410,-.08,.72,[WHITE,CREAM,STEEL,SAND,GREY,PEACH,SKY]),('Kadri',-1436,2381,-.08,.80,[WHITE,CREAM,SAND,OLIVE,PEACH,TERRA,GREY,PISTA]),('Nanthoor',-309,2523,-.03,.58,[CREAM,WHITE,MINT,SAND,PEACH,LEMON,STEEL]),('Kulshekar',1289,2363,.03,.45,[LEMON,CREAM,PISTA,SKY,PEACH,BRICK,WHITE]),('Padil',2340,1082,.08,.35,[PISTA,LEMON,CREAM,SKY,LILAC,BRICK,MINT,OCHRE]),('Bajal',1240,-1190,.05,.38,[CREAM,LEMON,MINT,AQUA,TERRA,PINK,WHITE]),('Jeppu',-2130,-1000,.10,.40,[OCHRE,CREAM,SKY,LEMON,BRICK,GREY,PINK]),('River',-900,-1900,.10,.33,[MINT,CREAM,BLUE,LEMON,BRICK,AQUA,WHITE]),('Home',-100,-200,-.02,.60,[CREAM,WHITE,PEACH,SAND,SKY,LEMON,OLIVE])]
AC_=np.array([[a[1],a[2]] for a in AREA],float); wx=X+90*np.sin(Y/170.)+60*np.sin(X/83.+2); wy=Y+90*np.cos(X/190.)+50*np.sin(Y/71.); ar=cKDTree(AC_).query(np.stack([wx,wy],1))[1]
rich=np.clip(np.array([a[4] for a in AREA])[ar]+rg.normal(0,.17,n)+np.select([KIND=='villa',KIND=='tile',KIND=='shed'],[.25,-.12,-.4],0),0,1); age=np.clip(CD[:,6]+np.array([a[3] for a in AREA])[ar]-.18*(rich-.5),0,1)
# ---- colours: from the area, never the same as a neighbour within 26 m, trim fits the wall
P=[np.array([hx(c) for c in a[5]]) for a in AREA]; T=cKDTree(np.stack([X,Y],1)); W=np.full((n,3),-1.); TR=np.array([hx(c) for c in('F0ECE0','F0ECE0','B5642F','7A3B22','5E6E86','8F8F8A','D9C48F','4E7D6C','F4F1E8','A3462F')]); nb=T.query(np.stack([X,Y],1),7,distance_upper_bound=26.)[1]; same=0
for i in rg.permutation(n):
    p=P[ar[i]]; o=[W[j] for j in nb[i] if j<n and j!=i and W[j,0]>=0]; k=rg.permutation(len(p)); best=k[0]
    if o:
        o=np.array(o)**.45; d=[np.abs(o-p[q]**.45).sum(1).min() for q in k]; g=[q for q,v in zip(k,d) if v>.10]; best=g[0] if g else k[int(np.argmax(d))]; same+=not g
    W[i]=np.clip(p[best]*rg.uniform(.90,1.08)*rg.uniform(.97,1.03,3),0,.92)
raw=(rg.random(n)<np.select([KIND=='shed',KIND=='tile'],[.25,.06],.035)); W[raw]=np.array(hx('A39A8A'))*rg.uniform(.85,1.1,(raw.sum(),1))      # never painted: bare plaster
CD[:,:3]=W; t=TR[rg.integers(0,len(TR),n)]; clash=np.abs(t**.45-W**.45).sum(1)<.16; t[clash]=np.where(W[clash].mean(1)[:,None]>.45,TR[3],TR[0]); CD[:,3:6]=t; CD[:,6]=age; A[:,10:18]=CD; o=0; say('colours done, no better colour free',same)
for q,r in zip(HS,R): A[o:o+len(r)].astype('<f4').tofile(D+q['file']+'.bin'); o+=len(r)
# ---- parts
G=collections.defaultdict(list); COS,SIN=np.cos(YAW),np.sin(YAW); cnt=collections.Counter()
def world(I,ax,ay): return X[I]+ax*S[I,0]*COS[I]-ay*S[I,1]*SIN[I],Y[I]+ax*S[I,0]*SIN[I]+ay*S[I,1]*COS[I]
def put(name,I,ax,ay,az,yaw,sc=(1.,1.,1.),keep_z=True):
    """I = houses, ax ay az = place on the model, yaw = turn of the part on the model (0: looks to the front)"""
    if not len(I): return
    x,y=world(I,ax,ay); z=Z[I]+az*S[I,2]; h=-(YAW[I]+yaw)/2; sc=np.broadcast_to(np.stack([np.broadcast_to(v,(len(I),)) for v in sc],1),(len(I),3)); G[name].append(np.c_[x*100,-y*100,z*100,np.zeros((len(I),2)),np.sin(h),np.cos(h),sc,CD[I]])
def split(name,k,I,ax,ay,az,yaw,sc=(1.,1.,1.)):      # k = variant of every house
    k=np.asarray(k); f=lambda v,m:v[m] if np.ndim(v) else v
    for v in np.unique(k): m=k==v; put(f'{name}_{v}',I[m],f(ax,m),f(ay,m),f(az,m),f(yaw,m),tuple(f(s,m) for s in sc))
U=lambda:rg.random(n); u_cage,u_bal,u_awn,u_shel,u_line,u_sol,u_tank,u_pipe,u_wire,u_ac,u_dish,u_stair,u_porch=[U() for _ in range(13)]; v_cage,v_awn=rg.integers(0,4,n),rg.integers(0,4,n); old=np.isin(ar,[2,3,4,6])
own=lambda I,ax,ay:occ(*world(I,ax,ay))
def freewall(w,x,half,walls):      # is x on this wall line free of openings on all floors
    for v in walls:
        if abs(v[0]-w[0])+abs(v[1]-w[1])+abs(v[2]-w[2])+abs(v[3]-w[3])<.02 and any(a-half<x<b+half for a,b,c,d in v[9]): return False
    return True
order=np.argsort(ID,kind='stable'); st=np.searchsorted(ID[order],np.arange(ID.max()+2))
for m,Q in AN.items():
    I=order[st[m]:st[m+1]] if m<=ID.max() else np.zeros(0,int)
    if not len(I): continue
    kd,nf=Q['kind'],Q['nf']; city=kd in('flats','shop','office','inst'); H=max([w[8] for w in Q['wall']] or [3.]); ga=lambda nx,ny:math.atan2(ny,nx)+math.pi/2; zp=min([w[7] for w in Q['wall'] if w[7]>-.5] or [0.]); r=np.random.default_rng(m)
    if kd in('temple','church','mosque','factory'): continue
    fam=.38 if city else .26 if kd=='flat' else .17 if kd=='villa' else .06
    # windows
    for wi,(x,y,z,nx,ny,w,h,k) in enumerate(Q['win']):
        if k=='vent' or w<.8: continue
        yaw=ga(nx,ny); up=z-zp>2.2; front=ny<-.9; c=rg.random(len(I)); wl=next((v for v in Q['wall'] if abs((x-v[0])*v[4]+(y-v[1])*v[5])<.03 and v[7]-.05<=z<=v[8] and -.05<(x-v[0])*v[2]+(y-v[1])*v[3]<v[6]+.05),None); px=(x-wl[0])*wl[2]+(y-wl[1])*wl[3] if wl else 1.; room=min(px,(wl[6]-px) if wl else 1.); near=any(abs(b[4]-(z-.85))<.8 and min(math.hypot(b[0]-x,b[1]-y),math.hypot(b[2]-x,b[3]-y),math.hypot((b[0]+b[2])/2-x,(b[1]+b[3])/2-y))<2.9 for b in Q['rail'])
        done=np.zeros(len(I),bool)
        if up and room>1.2 and not near and w>=1.2 and kd!='tile':      # a balcony of its own (flats: every family its own kind)
            pb={'flats':.36,'shop':.34,'office':.0,'inst':.0,'flat':.40,'villa':.30}.get(kd,0.)*(1. if front or (kd=='flats' and nf>=3) else .30); col=((round(x*2)*73856093)^(round(y*2)*19349663)^(round(nx)*83492791))%1000/1000.; tall=kd=='flats' and nf>=3
            s=((u_bal[I]*91.7+col*37.3)%1<pb) if tall else ((u_bal[I]*7.13+c*(3. if city else .6))%1<pb);      # blocks of flats: the same column of windows has its balcony on every floor s&=~own(I,x+nx*1.35,y+ny*1.35)&~own(I,x+nx*2.2,y+ny*2.2); sel=I[s]
            if len(sel): W3=2.4 if room>1.75 else 2.0; kk=((v_cage[sel]*5+((np.floor(u_bal[sel]*997)+(rg.random(len(sel))<.12)*3).astype(int) if tall else rg.integers(0,12,len(sel)) if city else (u_bal[sel]*97).astype(int)))%12); wd=np.array([1.9,1.9,2.5,2.5,2.5,2.5,3.2,3.2,3.2,2.2,3.2,1.9])[kk]; mx=min(2*room-.1,3.2); sx=np.clip(np.minimum(wd,mx)/wd,.62,1.)/S[sel,0]; zz=zp+round((z-.85-zp)/HF)*HF if kd!='inst' else z-.9; split('Balcony',kk,sel,x,y,min(zz,z-.35),yaw,(sx,1.,1.)); cnt['balcony']+=len(sel); done|=s
        s=~done&(((u_cage[I]*3.7+(c if kd=='flats' else 0.))%1)<fam*(1.25 if old[I].mean()>.5 else 1.)*(1. if up or city else .75))&(c<.92)&(k!='x'); sel=I[s]
        if len(sel) and h<1.7 and h>1.0: split('Cage',(v_cage[sel]+(rg.integers(0,4,len(sel)) if kd=='flats' else 0))%4,sel,x,y,z-.02,yaw,((w+.06)/1.5,rg.uniform(.85,1.1,len(sel)),(h+.06)/1.42)); cnt['cage']+=len(sel)
        s2=(u_awn[I]*5.3%1<(.34 if kd=='tile' else .20 if kd in('flat','shop','shed') else .10))&(c<.8)&~done; s2&=bool(kd=='tile' or not front); sel=I[s2]
        if len(sel): split('Awning',np.where(kd=='tile',2,v_awn[sel]) if kd=='tile' else v_awn[sel],sel,x,y,z+h+.24,yaw,((w+.45)/1.8,1.,1.)); cnt['awning']+=len(sel)
        s3=~done&up&(c>.84)&(rg.random(len(I))<(.80 if kd in('flats','office') else .40)*np.clip(rich[I]+.2,0,1)); sel=I[s3]
        if len(sel) and wl and room>1.3:
            sd=1 if (wl[6]-px)>px else -1; q=px+sd*(w/2+.55)
            if .45<q<wl[6]-.75 and not any(a-.45<q<b+.75 for a,b,c_,d in wl[9]): e=q-px; put('AC_0',sel,x+wl[2]*e,y+wl[3]*e,z-.05,yaw); cnt['ac']+=len(sel)
            else: put('AC_1',sel,x,y,z-.80,yaw); cnt['ac']+=len(sel)
    # pipes and wires on free wall pieces (side and back first)
    base=[w for w in Q['wall'] if w[7]<zp+.1 and w[6]>1.6]
    for wi,w in enumerate(base):
        fr_=w[5]<-.9; yaw=ga(w[4],w[5])
        for t in range(3):
            q=float(r.uniform(.35,w[6]-.35))
            if fr_ and t<2 or not freewall(w,q,.34,Q['wall']): continue
            sel=I[(u_pipe[I]*(11.3+wi*3.1+t*7.7)%1)<(.55 if city else .30)*(.35 if fr_ else 1.)]; N=max(1,round((H-w[7])/3.05)); hh=(H-w[7]+.0)/N; kk=(u_pipe[sel]*53).astype(int)%3
            for f in range(N): split('Pipe',kk,sel,w[0]+w[2]*q,w[1]+w[3]*q,w[7]+f*hh,yaw,(1.,1.,hh/3.05))
            cnt['pipe']+=len(sel); break
        if w[6]>3.6 and H>2.9:
            sel=I[(u_wire[I]*(5.1+wi*2.3)%1)<np.where(old[I],.55,.26)*(1. if fr_ else .6)]; q=w[6]/2; split('Wire',(u_wire[sel]*31).astype(int)%3,sel,w[0]+w[2]*q,w[1]+w[3]*q,w[7]+2.62,yaw,(min((w[6]-.3)/3.,1.7),1.,1.)); cnt['wire']+=len(sel)
    # roofs
    if Q['roof']:
        x0,x1,y0,y1,z,_,sh,mu=Q['roof'][0]; bx,by=x1-x0,y1-y0; tk=Q['tank'][0] if Q['tank'] else None; side=0 if not mu else (1 if tk and tk[0]>(x0+x1)/2 else -1); fy1=y1-(min(3.6,by*.42)+.5 if mu else .4); fd=fy1-(y0+.4); c=rg.random(len(I)); used=np.zeros(len(I),bool)
        if not sh and bx>3.6 and fd>2.6:
            s=u_shel[I]<{'flat':.30,'shop':.36,'flats':.24,'villa':.12,'office':.10}.get(kd,.1)*(1.2-.5*rich[I]); sel=I[s]; sx=min((bx-.7)/4.8,1.75); sy=min((fd-.3)/4.3,1.75)
            if len(sel): split('Shelter',(u_shel[sel]*61).astype(int)%4,sel,(x0+x1)/2,y0+.45+fd/2,z,np.zeros(len(sel)),(sx*rg.uniform(.82,1.,len(sel)),sy,1.)); cnt['shelter']+=len(sel); used|=s
            s=~used&(u_line[I]<.34*(1.15-.4*rich[I])); sel=I[s]
            if len(sel) and bx>3.4: split('Line',(u_line[sel]*47).astype(int)%3,sel,(x0+x1)/2+rg.uniform(-.1,.1,len(sel))*bx,y0+.6+fd*.45,z,rg.normal(0,.12,len(sel)),(min(1.,(bx-1.)/4.2),1.,1.)); cnt['line']+=len(sel)
            s=~used&(rich[I]>.45)&(u_sol[I]<(.30 if kd in('villa','flat') else .22)); sel=I[s]
            if len(sel): split('Solar',(u_sol[sel]*37).astype(int)%2,sel,x0+1.5,y0+min(2.2,fd*.5),z+.01,-YAW[sel]); cnt['solar']+=len(sel)      # always looks south
        if not sh:
            s=(u_tank[I]<(.62 if not mu else .40))&(bx>3.); sel=I[s]; cx=(x0+1.05 if side>=0 else x1-1.05); cy=y1-1.0 if (not mu or side!=0) and by>3 else (y0+y1)/2; kk=np.where(NF[sel]>3,np.array([2,3,5])[(u_tank[sel]*83).astype(int)%3],(u_tank[sel]*83).astype(int)%6)
            if len(sel): split('Tank',kk,sel,cx,cy,z,np.where(cx<(x0+x1)/2,-math.pi/2,math.pi/2)*np.ones(len(sel))); cnt['tank']+=len(sel)
            if not mu and nf>=1 and bx>4.6 and by>5.2: s=(u_stair[I]<.42)&~used; sel=I[s]; put_k=(u_stair[sel]*29).astype(int)%2; split('Stairroom',put_k,sel,x1-1.45,y1-1.65,z,np.zeros(len(sel))); cnt['stair room']+=len(sel)
        s=(u_dish[I]<.30); sel=I[s]
        if len(sel): split('Dish',np.zeros(len(sel),int),sel,x0+.6,y0+.45,z+(2.4 if sh else .0)*0+.0,math.radians(-40)-YAW[sel],(.72,.72,.72)); cnt['dish']+=len(sel)
    elif kd=='tile':      # the tank of a tile house stands on its own legs behind the house
        ax,ay=(Q['a']/2-1.1)*(1 if m%2 else -1),Q['b']/2+.85; s=(u_tank[I]<.46)&~own(I,ax,ay+.9)&~own(I,ax,ay+.2); sel=I[s]
        if len(sel): split('Tank',np.where(u_tank[sel]*91%1<.5,0,5),sel,ax,ay,-.05,np.full(len(sel),math.pi)); cnt['tank on the ground']+=len(sel)
    if kd=='shed' and Q['door']:
        x,y,z,nx,ny,w,h=Q['door'][0]; s=(u_porch[I]<.34)&~own(I,x,y-2.6); sel=I[s]
        if len(sel): split('Porch',(u_porch[sel]*41).astype(int)%3,sel,x,y,-.02,ga(nx,ny)); cnt['porch']+=len(sel)
FAR=dict(Balcony=300,Cage=110,Awning=150,Tank=380,Solar=300,Shelter=480,Line=170,Pipe=110,Wire=65,AC=130,Stairroom=480,Porch=220,Dish=160); L=[]; tot=0; sig=np.zeros(n)
for f in os.listdir(D):
    if f.startswith('dr_'): os.remove(D+f)      # own lists of an earlier run
for k in sorted(G):
    B=np.concatenate(G[k]); g=k.split('_')[0]; ok=(np.abs(B[:,:2])<508000).all(1); B=B[ok]; B.astype('<f4').tofile(D+f'dr_{k}.bin'); tot+=len(B); L.append(dict(file='dr_'+k,mesh=('Dress/SM_DR_'+k) if g!='Dish' else 'Cars2/SM_V2_dish',n=len(B),cd=8,coll=0,shadow=0 if g=='Wire' else 1,far=FAR[g]))
index('Dress',L); print(dict(cnt),'together',tot,'= %.1f for every house'%(tot/n)); say('done')
