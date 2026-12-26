"""Parts that turn 439 house models into 82,000 different houses. Everything is made with the house kit, so colours, age and dirt come from the house itself (same numbers). -> glb/dress.glb. args: <pylib> [sheet=<png>]
Wall parts: origin on the wall plane at the lower middle, -y points out. Roof parts: origin on the roof, front -y."""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; import kit,houses; from kit import *
G=GLB(); INFO={}; I4=np.array([[1.,0,0,0],[0,1,0,0],[0,0,1,0]]); PC=lambda r,g,b:(r,g,b,1.)
def add(name,m): O=m.merged(); G.add('SM_DR_'+name,O); P=np.concatenate([p['P'] for p in O]); INFO[name]=dict(tris=m.tris(),lo=np.round(P.min(0),2).tolist(),hi=np.round(P.max(0),2).tolist())
def fr(x0,y0,x1,y1): return frame((x0,y0),(x1,y1))
def pattern(m,M,a,b,z,h,y,kind,mat='H_Grill'):      # flat iron grill as the smith makes it: frame, bars and a figure
    n=max(2,round((b-a)/.42)); xs=np.linspace(a,b,n+1); P=lambda x,zz:M[:,:3]@np.array([x,y,zz])+M[:,3]; m.boxes(mat,[(a,b,y-.012,y+.012,z,z+.022),(a,b,y-.014,y+.014,z+h-.026,z+h),(a,b,y-.010,y+.010,z+h*.80,z+h*.80+.014)],M=M,r=.002); m.boxes(mat,[(x-.011,x+.011,y-.011,y+.011,z,z+h) for x in xs],M=M,r=.002)
    for x0,x1 in zip(xs,xs[1:]):
        c=(x0+x1)/2; w=(x1-x0)/2; hh=h*.80
        if kind=='ring': [m.tube(mat,[P(c+math.cos(t)*w*.62,z+hh*q+math.sin(t)*w*.62) for t in np.linspace(0,2*math.pi,15)[:-1]],.006,5,closed=True) for q in(.27,.73)]; m.rods(mat,[(c,y,z)],[(c,y,z+hh)],.0055,5,M)
        elif kind=='dia': [m.rods(mat,[(x0,y,z+hh*a_)],[(x1,y,z+hh*b_)],.0058,5,M) for a_,b_ in((0,.5),(.5,1),(.5,0),(1,.5))]
        elif kind=='wave': [m.tube(mat,[P(x0+(x1-x0)*q+math.sin(t)*w*.30,z+hh*t/(2*math.pi)) for t in np.linspace(0,2*math.pi,9)],.0058,5) for q in(.3,.7)]
        else: m.rods(mat,[(x,y,z) for x in np.linspace(x0,x1,5)[1:-1]],[(x,y,z+hh) for x in np.linspace(x0,x1,5)[1:-1]],.0055,5,M)
def rails(m,w,d,kind):
    F=fr(-w/2,-d,w/2,-d); L=fr(-w/2,0,-w/2,-d); R=fr(w/2,-d,w/2,0)
    for M,l in((F,w),(L,d),(R,d)):
        if kind in('ring','dia','wave','rods'): pattern(m,M,.02,l-.02,.03,.97,.03,kind)
        elif kind=='jali':      # concrete screen with holes
            n=max(2,round(l/.24)); s=l/n; m.boxes('H_Trim',[(0,l,.0,.09,0,.12),(0,l,-.015,.105,.90,1.)],M=M); m.boxes('H_Trim',[(i*s-.022,i*s+.022,.015,.075,.12,.90) for i in range(1,n)]+[(0,l,.015,.075,.12+.26*q-.02,.12+.26*q+.02) for q in(1,2)],M=M); m.boxes('H_Trim',[(0,.10,0,.10,0,1.),(l-.10,l,0,.10,0,1.)],M=M)
        else: rail(m,M,.03,l-.03,0.,kind,1.,.06)
def plant(m,x,y,z,s=1.,seed=0):      # small pot with a bushy plant (far simple, near good enough)
    r=np.random.default_rng(seed); m.lathe('H_Plinth',(x,y,z),[(.075*s,0),(.105*s,.17*s),(.118*s,.175*s),(.118*s,.205*s),(.100*s,.205*s),(.095*s,.17*s),(0,.17*s)],12)
    for k in range(int(26*s)):
        a=r.uniform(0,2*math.pi); l=r.uniform(.16,.34)*s; e=r.uniform(.45,1.25); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); b=np.array([x,y,z+.17*s])+d*l*.35; t=b+d*l*.65; sd=np.cross(d,[0,0,1.]); sd/=np.linalg.norm(sd)+1e-9; w=.030*s*r.uniform(.8,1.5); mid=(b+t)/2+np.array([0,0,.02]); P=np.array([b,mid+sd*w,t,mid-sd*w]); n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)+1e-9
        if n[2]<0: n=-n; P=P[::-1]
        g=r.uniform(.5,1.2); m.put('P_Plant',np.concatenate([P,P]),np.array([[0,1,2],[0,2,3],[6,5,4],[7,6,4]]),np.concatenate([np.tile(n,(4,1)),np.tile(-n,(4,1))]),[.045*g,.11*g,.022*g,1.],np.zeros((8,2)))
# ---------------------------------------------------------------- balconies: slab, brackets, spout, railing, things on them
k=0
for w,d,kind,top,wash,pots in((1.9,.95,'ring',0,0,2),(1.9,.95,'steel',1,1,0),(2.5,1.05,'dia',0,1,1),(2.5,1.05,'glass',0,0,3),(2.5,1.0,'jali',1,0,2),(2.5,1.0,'wave',0,1,2),(3.2,1.15,'bars',2,1,1),(3.2,1.15,'baluster',0,0,3),(3.2,1.1,'rods',2,1,0),(2.2,.9,'wall',0,1,2),(3.2,1.2,'ring',1,0,4),(1.9,.9,'dia',2,1,1)):
    m=MB(100+k); m.boxes('H_Trim',[(-w/2,w/2,-d,.02,-.13,0.)],top=0.); m.boxes('H_Floor',[(-w/2+.05,w/2-.05,-d+.12,0,.0,.012)],skip='frlkb'); m.boxes('H_Trim',[(s*(w/2-.22)-.07,s*(w/2-.22)+.07,-d*.72,.02,-.25,-.13) for s in(-1,1)]+[(s*(w/2-.22)-.07,s*(w/2-.22)+.07,-d*.38,.02,-.38,-.25) for s in(-1,1)]); m.cyl('H_White',(w/2-.12,-d-.16,-.05),(w/2-.12,-d+.05,-.045),.022,8); rails(m,w,d,kind)
    if top==1: sheet(m,(-w/2-.12,-d-.30,2.18),(1,0,0),(0,math.cos(.22),math.sin(.22)),w+.24,(d+.32)/math.cos(.22)); m.boxes('H_Rail',[(s*(w/2-.03)-.018,s*(w/2-.03)+.018,-d+.02,-d+.056,1.,2.24) for s in(-1,1)],flat='tb'); m.boxes('H_Rail',[(-w/2,w/2,-d+.02,-d+.056,2.20,2.24)])
    if top==2: pattern(m,fr(-w/2,-d,w/2,-d),.02,w-.02,1.02,1.25,.03,'rods'); [pattern(m,M,.02,d-.02,1.02,1.25,.03,'rods') for M in(fr(-w/2,0,-w/2,-d),fr(w/2,-d,w/2,0))]; m.boxes('H_Trim',[(-w/2-.1,w/2+.1,-d-.12,.02,2.28,2.36)],top=2.36)
    if wash: houses.washing(m,I4,-w/2+.1,w/2-.1,-d+.40,.0,int(2+k%3+(w>3)),(k*.193)%1)
    for q in range(pots): plant(m,-w/2+.25+q*.36+(k%2)*.1,-d+.24,.012,.9+.25*((q*7+k)%3)/2,k*10+q)
    if k%3==1: m.boxes('H_White',[(w/2-.50,w/2-.14,-.52,-.12,.012,.80)],r=.02); m.boxes('H_Dark',[(w/2-.44,w/2-.20,-.525,-.52,.30,.66)],skip='krltb')      # washing machine
    if k%4==2: m.cyl('H_Tank',(w/2-.35,-.35,.012),(w/2-.35,-.35,.42),.17,16)
    add(f'Balcony_{k}',m); INFO[f'Balcony_{k}'].update(w=w,d=d); k+=1
# ---------------------------------------------------------------- iron cages round windows (1.5 x 1.4 m, stretched to the window), some with plants
for k,(kind,dp,pots) in enumerate((('rods',.30,0),('ring',.36,3),('dia',.32,2),('wave',.42,4))):
    m=MB(130+k); w,h=1.5,1.42; F=fr(-w/2,-dp,w/2,-dp); pattern(m,F,0,w,0,h,0,kind); [pattern(m,M,0,dp,0,h,0,'rods') for M in(fr(-w/2,0,-w/2,-dp),fr(w/2,-dp,w/2,0))]; m.boxes('H_Grill',[(-w/2,w/2,-dp*q-.012,-dp*q+.012,0,.008) for q in(.2,.45,.7,.95)]+[(-w/2,w/2,-dp*q-.010,-dp*q+.010,h-.008,h) for q in(.3,.7)]); [plant(m,-w/2+.22+q*.34,-dp*.52,.01,.75+.2*(q%2),700+k*9+q) for q in range(pots)]
    if k==3: m.boxes('H_White',[(.30,.62,-.30,-.06,.01,.13)],r=.03)
    add(f'Cage_{k}',m)
# ---------------------------------------------------------------- awnings over windows and doors (1.8 m wide, origin over the opening)
for k in range(4):
    m=MB(140+k); w=1.8; dp=(.62,.75,.70,.95)[k]; dz=(.24,.30,.34,.30)[k]; s=math.atan2(dz,dp)
    if k==2: tiles(m,(-w/2,-dp,0),(1,0,0),(0,math.cos(s),math.sin(s)),0,w,0,w,dp/math.cos(s)); br='H_Wood'
    else: sheet(m,(-w/2,-dp,0),(1,0,0),(0,math.cos(s),math.sin(s)),w,dp/math.cos(s)); br='H_Rail'
    for sx in(-1,1): x=sx*(w/2-.14); m.beam(br,(x,-.01,-.42),(x,-dp+.08,0.),.028,-.014,.014); m.beam(br,(x,0,dz-.06),(x,-dp+.03,.0),.028,-.035,-.008); m.boxes(br,[(x-.018,x+.018,-.022,0,-.46,dz-.03)])
    add(f'Awning_{k}',m)
# ---------------------------------------------------------------- water: tanks on stands with their pipes
def pipes(m,x,y,z,out):      # from the tank down and over the edge of the roof (out = where the edge is, -y)
    m.tube('H_White',[(x,y,z),(x,y,.30),(x+.05,y-.12,.12),(x+.05,out,.12)],.021,8,bend=.05); m.tube('H_White',[(x+.35,y+.1,z+.9),(x+.55,y+.1,z+1.),(x+.62,y+.05,z+.2),(x+.62,y-.1,.07),(x+.62,out,.07)],.016,8,bend=.05); [m.cyl('H_Brass' if q else 'H_Rail',(x,y,z-.10+q*.16),(x,y,z-.03+q*.16),.030,8) for q in(0,)]; m.cyl('H_Rail',(x-.05,y,z-.12),(x+.05,y,z-.12),.008,6)
def legs(m,w,d,h,n=2):
    for x in np.linspace(-w/2,w/2,n):
        for y in(-d/2,d/2): m.boxes('H_Rail',[(x-.028,x+.028,y-.028,y+.028,0,h)],flat='tb')
    m.boxes('H_Rail',[(-w/2,w/2,y-.022,y+.022,z,z+.045) for y in(-d/2,d/2) for z in(h-.045,h*.42)]+[(x-.022,x+.022,-d/2,d/2,z,z+.045) for x in(-w/2,w/2) for z in(h-.045,h*.42)]); m.boxes('H_Rail',[(x-.03,x+.03,-d/2,d/2,h,h+.03) for x in np.linspace(-w/2,w/2,5)])
W_='H_White'
for k,(stand,h,L) in enumerate((('legs',1.6,[('H_Tank',0,.56,1.25)]),('brick',.62,[(W_,0,.56,1.25)]),('legs',2.3,[('H_Tank',-.62,.52,1.12),('H_Tank',.62,.52,1.12)]),('brick',.45,[('H_Tank',-.60,.48,1.02),(W_,.60,.52,1.15)]),('low',.12,[('H_Tank',0,.46,.98)]),('legs',1.1,[(W_,0,.62,1.42)]))):
    m=MB(150+k); w=1.3+(1.25 if len(L)>1 else 0)
    if stand=='legs': legs(m,w,1.25,h,2+(len(L)>1)); h+=.03
    elif stand=='brick': [m.boxes('H_Block',[(x-.12,x+.12,-.55,.55,0,h-.08)],flat='tb') for x in np.linspace(-w/2+.15,w/2-.15,2+(len(L)>1))]; m.boxes('H_Trim',[(-w/2,w/2,-.62,.62,h-.08,h)])
    else: m.boxes('H_Trim',[(-w/2+.05,w/2-.05,-.55,.55,0,h)])
    for mt,x,r_,hh in L: tank(m,x,0,h,r_,hh,mt)
    pipes(m,L[0][1]+L[0][2]+.05,-.1,h+.12,-1.7); add(f'Tank_{k}',m)
# ---------------------------------------------------------------- solar water heaters (many in Mangalore): glass tubes or flat plate, tank behind
for k in(0,1):
    m=MB(160+k); w=1.7 if k==0 else 1.1; a=math.radians(24); c,s=math.cos(a),math.sin(a); f=lambda x,t,o=0.:(x,-.95+t*c-o*s,.22+t*s+o*c); L=1.75
    if k==0: [m.cyl('H_BlueGlass',f(x,.05,.05),f(x,L,.05),.028,10) for x in np.linspace(-w/2+.08,w/2-.08,15)]; m.boxes('H_Rail',[(-w/2,w/2,f(0,.0)[1]-.03,f(0,.0)[1]+.05,.19,.28)])
    else: P=[f(-w/2,0),f(w/2,0),f(w/2,L),f(-w/2,L)]; [m.beam('H_Rail',p,q,.05,-.05,.05) for p,q in zip(P,P[1:]+P[:1])]; m.quad('H_BlueGlass',*[f(x,t,.045) for x,t in((-w/2+.03,.03),(w/2-.03,.03),(w/2-.03,L-.03),(-w/2+.03,L-.03))])
    T=f(0,L+.18,.12); m.cyl('H_White',(-w/2-.05,T[1],T[2]),(w/2+.05,T[1],T[2]),.235,24); [m.cyl('H_Grill',(sx*(w/2+.055),T[1],T[2]),(sx*(w/2+.075),T[1],T[2]),.205,24) for sx in(-1,1)]; [m.beam('H_Rail',(sx*(w/2-.12),T[1]+.05,0),(sx*(w/2-.12),T[1]+.02,T[2]-.2),.035,-.017,.017) for sx in(-1,1)]; [m.beam('H_Rail',(sx*(w/2-.12),-.92,.0),(sx*(w/2-.12),-.92,.24),.035,-.017,.017) for sx in(-1,1)]; [m.beam('H_Rail',(sx*(w/2-.12),-.92,.10),(sx*(w/2-.12),T[1]+.05,.10),.03,-.015,.015) for sx in(-1,1)]; m.tube('H_White',[(w/2+.1,T[1],T[2]),(w/2+.22,T[1],T[2]),(w/2+.22,T[1],.08),(w/2+.22,-1.9,.08)],.018,8,bend=.05); add(f'Solar_{k}',m)
# ---------------------------------------------------------------- sheet roofs on steel posts over a terrace (4.4 x 3.8 m, stretched to fit), as on every second house here
for k in range(4):
    m=MB(170+k); X,Y=2.2,1.9; zt=(2.35,2.55,2.45,2.3)[k]; PO=[(x,y) for x in(-X,0,X) for y in(-Y,Y)]; m.boxes('H_Rail',[(x-.03,x+.03,y-.03,y+.03,0,zt-.05) for x,y in PO],flat='tb'); m.boxes('H_Rail',[(x-.07,x+.07,y-.07,y+.07,0,.008) for x,y in PO],skip='b'); m.boxes('H_Rail',[(-X,X,y-.03,y+.03,zt-.06,zt) for y in(-Y,Y)]+[(x-.03,x+.03,-Y,Y,zt-.06,zt) for x in(-X,0,X)])
    if k in(0,2): gable(m,-X,X,-Y,Y,zt,pitch=(14,0,19)[k],over=.35,axis='x',mat='H_Sheet',wallmat='H_Sheet',gend=.2,under=False)
    else: shed_roof(m,-X,X,-Y,Y,zt+.02,zt+.55)
    if k==1: m.boxes('H_Sheet_Wall',[(-X,X,Y-.02,Y,.02,zt)]); m.boxes('H_Sheet_Wall',[(X-.02,X,-Y,Y,.02,zt)])
    if k in(2,3): houses.washing(m,I4,-X+.2,X-.2,.4,.0,7,(k*.31)%1)
    add(f'Shelter_{k}',m)
# ---------------------------------------------------------------- clothes lines on open terraces
for k in range(3):
    m=MB(180+k); w=(3.2,4.2,2.6)[k]; [m.cyl('H_Rail',(sx*w/2,0,0),(sx*w/2,0,2.05),.019,8) for sx in(-1,1)]; [m.boxes('H_Trim',[(sx*w/2-.14,sx*w/2+.14,-.14,.14,0,.16)]) for sx in(-1,1)]; [m.cyl('H_Rail',(sx*w/2,-.28,1.97),(sx*w/2,.28,1.97),.012,6) for sx in(-1,1)]; [houses.washing(m,I4,-w/2,w/2,y,.0,int(w/.5),(k*.23+j*.4)%1) for j,y in enumerate((-.26,.26))]; add(f'Line_{k}',m)
# ---------------------------------------------------------------- pipes and wires on the wall: one floor (3.05 m) high / 3 m long
for k in range(3):
    m=MB(190+k); L=[[(-.10,.055,'H_White'),(.06,.028,'H_White')],[(0,.055,'H_Rail'),(.13,.021,'H_White'),(.20,.021,'H_White')],[(0,.040,'H_White')]][k]
    for x,r_,mt in L: m.cyl(mt,(x,-r_-.02,0),(x,-r_-.02,3.05),r_,12,False); [m.boxes('H_Grill',[(x-r_-.018,x+r_+.018,-r_*2-.026,-.002,z,z+.022)],r=.002) for z in(.45,1.75,2.75)]; m.cyl(mt,(x,-r_-.02,1.35),(x,-r_-.02,1.47),r_*1.14,12)
    if k<2: x,r_,mt=L[0]; m.tube(mt,[(x,-r_-.02,2.35),(x+.22,-r_-.02,2.52),(x+.22,.02,2.56)],r_*.8,10,bend=.05)
    add(f'Pipe_{k}',m)
for k in range(3):
    m=MB(200+k); r=np.random.default_rng(k)
    for j in range(3+k): z0=.03*j; pts=[(x,-.018-.006*(j%2),z0-.05*math.sin((x+1.5)/3*math.pi*(2+j%2))**2-r.uniform(0,.012)) for x in np.linspace(-1.5,1.5,13)]; m.tube('P_Cable',pts,.0055+.002*(j%2),5)
    if k==1: m.boxes('H_White',[(-.14,.14,-.09,0,-.28,-.06)],r=.008)
    if k==2: m.tube('P_Cable',[(.9+.11*math.cos(t),-.03,-.18+.11*math.sin(t)) for t in np.linspace(0,2*math.pi*2,26)],.005,5)
    add(f'Wire_{k}',m)
# ---------------------------------------------------------------- air conditioner on its bracket with pipes; stair room; porch roof on two posts
m=MB(210); kit.acunit(m,I4,-.41,.0); m.tube('H_White',[(.44,-.12,.30),(.52,-.05,.30),(.52,-.03,1.4)],.022,8,bend=.05); add('AC_0',m)
m=MB(211); kit.acunit(m,I4,-.41,.0,True); m.tube('P_Cable',[(.42,-.12,.22),(.55,-.03,.25),(.60,-.03,-1.2)],.02,8,bend=.05); add('AC_1',m)
for k in range(2):
    m=MB(220+k); w,d,h=2.5,2.9,2.35; o=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    for i in range(4): M=frame(o[i],o[(i+1)%4]); L=math.dist(o[i],o[(i+1)%4]); ops=[(.8,1.65,0,2.0,'door')] if i==0 else [(L/2-.3,L/2+.3,1.3,1.9,'vent',False)] if i==1 else []; wall(m,M,L,0,h,ops,cs=ends(o,i)); houses.fill_ops(m,M,ops)
    if k==0: m.boxes('H_Trim',[(-w/2-.3,w/2+.3,-d/2-.45,d/2+.15,h,h+.12)]); m.boxes('H_Terrace',[(-w/2-.28,w/2+.28,-d/2-.43,d/2+.13,h+.12,h+.125)],skip='frlkb'); tank(m,.45,.3,h+.13,.52,1.12)
    else: hip(m,-w/2,w/2,-d/2,d/2,h,27,.45)
    add(f'Stairroom_{k}',m)
for k in range(3):
    m=MB(230+k); w,d,h=2.6,2.0,2.55; s=math.atan2(.35,d); [m.boxes('H_Rail',[(sx*(w/2-.12)-.03,sx*(w/2-.12)+.03,-d+.1,-d+.16,-.1,h)],flat='tb') for sx in(-1,1)]; m.boxes('H_Rail',[(-w/2,w/2,-d+.1,-d+.16,h-.02,h+.04)])
    (tiles(m,(-w/2,-d-.1,h+.04),(1,0,0),(0,math.cos(s),math.sin(s)),0,w,0,w,(d+.1)/math.cos(s)) if k==1 else sheet(m,(-w/2,-d-.1,h+.04),(1,0,0),(0,math.cos(s),math.sin(s)),w,(d+.1)/math.cos(s))); [m.beam('H_Rail',(sx*(w/2-.1),0,h+.33),(sx*(w/2-.1),-d+.1,h+.02),.04,-.05,.0) for sx in(-1,1)]
    if k==2: [plant(m,sx*(w/2-.25),-d+.35,.0,1.5,900+sx) for sx in(-1,1)]
    add(f'Porch_{k}',m)
G.save(OUT+'glb/dress.glb'); json.dump(INFO,open(OUT+'dress_parts.json','w')); mats=sorted({p['mat'] for q in [] for p in q}); print(len(INFO),'parts',{k:v['tris'] for k,v in INFO.items()}); say('done')
