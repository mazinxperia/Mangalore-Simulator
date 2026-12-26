"""Small things that make 82,000 houses look lived in, and dressing for the fruit stalls. -> glb/details.glb, inst/dt_*.bin, inst/pending_Details.json
Wall things: origin on the wall plane (back 1.5 cm in the plaster), local -y points out. Ground things: origin at the foot middle, front -y."""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB,sidesof; from a9_instances import save,quat; from street_shapes import grid,crate_box,fruit,rot3,hsv,rotz,rotx,KINDS
from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates,maximum_filter,minimum_filter
import collections
PI=math.pi; V3=lambda *a:np.array(a,float)
# ================================================================ shape helpers
def put(m,mat,P,F,N,col,uv=None,uv1=None):
    """add with UV in metres; winding follows the normals"""
    P=np.asarray(P,float); F=np.asarray(F,int); N=np.broadcast_to(np.asarray(N,float),P.shape).copy(); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; k=np.cross(b-a,c-a); ok=np.linalg.norm(k,axis=1)>1e-10; F=F[ok]; k=k[ok]; fl=(k*N[F].sum(1)).sum(1)<0; F[fl]=F[fl][:,::-1]
    if uv is None:
        ax=np.abs(N).argmax(1); uv=np.where((ax==0)[:,None],P[:,[1,2]],np.where((ax==1)[:,None],P[:,[0,2]],P[:,[0,1]]))
    m.add(mat,P,F,uv,uv1,col,N)
def C(r,g,b,a=1.): return [r,g,b,a]
def cbox(m,mat,x0,x1,y0,y1,z0,z1,col=None,ch=.006,R=None,o=None,**k):
    """box with rounded edges; R,o: turn and move"""
    M=None if R is None and o is None else np.c_[np.eye(3) if R is None else R,np.zeros(3) if o is None else o]; x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); m.boxes(mat,[(x0,x1,y0,y1,z0,z1)],col=col,r=ch,M=M,**k)
def rot(ax,a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]]) if ax=='x' else np.array([[c,0,s],[0,1,0],[-s,0,c]]) if ax=='y' else np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def lathe(m,mat,c,prof,n=14,col=None,R=None,sq=(1.,1.),noise=0.,seed=0,soft=44.):
    """turned shape round z: prof = [(r,z),...] with the outside to the right (bottom to top outside); flat corners shade smooth"""
    m.lathe(mat,c,prof,max(n,sidesof(max(p[0] for p in prof))),col,R=np.eye(3) if R is None else R,sq=sq,noise=noise,seed=seed,soft=soft)
def tube(m,mat,pts,r,n=8,col=None,cap=True,round_=True):
    """round bar along a path, corners bent round; r one number or one per point"""
    pts=np.array(pts,float); r=np.broadcast_to(np.asarray(r,float),(len(pts),)); n=max(n,sidesof(r.max())) if n>4 else n
    if round_ and 2<len(pts)<9:
        P=[pts[0]];Q=[r[0]]
        for i in range(1,len(pts)-1):
            a,c,d=pts[i-1],pts[i],pts[i+1]; p0,p1=c+(a-c)*.46,c+(d-c)*.46; r0,r1=r[i]+(r[i-1]-r[i])*.46,r[i]+(r[i+1]-r[i])*.46; k=4 if np.linalg.norm(np.cross(c-a,d-c))>1e-3*np.linalg.norm(c-a)*np.linalg.norm(d-c) else 1
            for t in np.linspace(0,1,k+1): P.append((1-t)**2*p0+2*t*(1-t)*c+t*t*p1); Q.append((1-t)**2*r0+2*t*(1-t)*r[i]+t*t*r1)
        pts=np.array(P+[pts[-1]]); r=np.array(Q+[r[-1]]); k=np.r_[True,np.linalg.norm(np.diff(pts,axis=0),axis=1)>1e-6]; pts,r=pts[k],r[k]
    m.tube(mat,pts,r,n,col,cap)
def torus(m,mat,c,R_,r,n=24,k=6,col=None,ax='y'):
    m.ring(mat,c,R_,r,(0,1,0) if ax=='y' else (0,0,1) if ax=='z' else (1,0,0),max(n,min(40,int(R_*180))),max(k,6 if r>.004 else k),col)
def sheetg(m,mat,G,col,thick=0.):
    """grid of points (rows, cols, 3) as a surface; thick>0 also makes a back side"""
    G=np.array(G,float); a,b=G.shape[:2]; du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); N=np.cross(du,dv); N/=np.maximum(np.linalg.norm(N,axis=2),1e-9)[...,None]
    F=[]
    for i in range(a-1):
        for j in range(b-1): q=i*b+j; F+=[(q,q+1,q+b+1),(q,q+b+1,q+b)]
    put(m,mat,G.reshape(-1,3),F,N.reshape(-1,3),col)
    if thick: put(m,mat,(G-N*thick).reshape(-1,3),F,-N.reshape(-1,3),col)
def leaf(m,p,d,L,w,col,droop=.3,mat='P_Cloth',n=4):
    d=V3(*d); d/=np.linalg.norm(d); s=np.cross(d,V3(0,0,1)); s=s/np.linalg.norm(s) if np.linalg.norm(s)>1e-3 else V3(1,0,0); G=[]
    for i in range(n+1):
        t=i/n; c=V3(*p)+d*L*t+V3(0,0,-droop*L*t*t); h=w*math.sin(PI*(.08+.84*t))/2 if i<n else .002; G.append([c-s*h+V3(0,0,h*.35),c,c+s*h+V3(0,0,h*.35)])
    sheetg(m,mat,G,col)
TERRA=C(.33,.11,.055); SOIL=C(.045,.025,.015); WHITE=C(.62,.62,.58); GREY=C(.2,.21,.21); DARK=C(.022,.022,.024); STEEL=C(.35,.36,.36)
BLUE=C(.03,.11,.34); RED=C(.34,.035,.025); GREEN=C(.04,.2,.07); YEL=C(.55,.36,.03); ORG=C(.55,.16,.02); PINK=C(.5,.1,.2); JUTE=C(.27,.17,.07); CEM=C(.3,.29,.27)
# ================================================================ the props   (name -> MB, and foot size w, d, height h)
PR={}
def new(name,w,d,h,far,coll=0,wall=False):
    m=MB(len(PR)+11); PR[name]=dict(m=m,w=w,d=d,h=h,far=far,coll=coll,shadow=1 if h>.4 else 0,wall=wall); return m
# ---------------- wall things
m=new('RainPipe',.16,.16,3.0,110,wall=True)
tube(m,'P_Plastic',[(0,-.085,0),(0,-.085,2.92)],.045,14,GREY,False); lathe(m,'P_Plastic',(0,-.085,0),[(.046,2.9),(.056,2.91),(.056,3.0),(.048,3.0),(.046,2.92)],14,GREY)
for z in(.45,1.95):
    lathe(m,'P_Galv',(0,-.085,z),[(.047,0),(.054,.003),(.054,.032),(.047,.035)],14,STEEL)
    for s in(-1,1): cbox(m,'P_Galv',s*.05-.012,s*.05+.012,-.095,.015,z+.008,z+.027,STEEL,.003); cbox(m,'P_Galv',s*.078-.022,s*.078+.022,-.006,.015,z-.004,z+.04,STEEL,.003); lathe(m,'P_Rust',(s*.082,-.006,z+.018),[(.009,0),(.007,.006),(0,.007)],8,DARK,R=rot('x',PI/2))
m=new('RainShoe',.16,.24,.3,70,wall=True)
m.tube('P_Plastic',[(0,-.085,.34),(0,-.085,.15),(0,-.10,.095),(0,-.215,.052)],.048,18,GREY,False,bend=.09,k=6); m.lathe('P_Plastic',(0,-.200,.0575),[(.049,-.02),(.056,-.016),(.056,.016),(.0505,.018),(.044,.010),(.044,-.03),(0,-.035)],18,GREY,ax=(0,-.936,-.352)); lathe(m,'P_Plastic',(0,-.085,.29),[(.048,0),(.058,.006),(.058,.05),(.048,.056)],16,GREY); torus(m,'P_Galv',(0,-.085,.25),.052,.006,18,6,STEEL,'z'); cbox(m,'P_Galv',-.02,.02,-.035,.015,.24,.26,STEEL,.003)
for x0,x1 in((-.15,-.055),(.055,.15)): cbox(m,'P_Concrete',x0,x1,-.40,-.02,-.02,.045,CEM,.010)
cbox(m,'P_Concrete',-.06,.06,-.40,-.02,-.02,.028,CEM,.004)
m=new('ACUnit',.86,.34,.7,110,wall=True)
cbox(m,'P_Plastic',-.4,.4,-.34,-.06,.1,.66,C(.55,.56,.53),.018); cbox(m,'P_Plastic',.165,.392,-.343,-.33,.115,.645,C(.52,.53,.50),.004); lathe(m,'P_Plastic',(-.11,-.3405,.38),[(.238,.0025),(0,.0025)],28,C(.03,.03,.032),R=rot('x',PI/2)); lathe(m,'P_Plastic',(-.11,-.3395,.38),[(.262,0),(.260,.010),(.248,.013),(.240,.010),(.238,.002)],32,C(.55,.56,.53),R=rot('x',PI/2)); cbox(m,'P_Plastic',-.36,-.20,-.342,-.339,.60,.635,C(.42,.43,.42),.001)
for r_ in(.05,.11,.165,.225): torus(m,'P_Galv',(-.11,-.352,.38),r_,.0045,26,4,GREY)
for a in np.linspace(0,PI,5)[:-1]: tube(m,'P_Galv',[(-.11+math.cos(a)*.23,-.355,.38+math.sin(a)*.23),(-.11-math.cos(a)*.23,-.355,.38-math.sin(a)*.23)],.004,4,GREY)
lathe(m,'P_Plastic',(-.11,-.345,.38),[(.045,0),(.03,.015),(0,.018)],12,DARK,R=rot('x',PI/2))
for z in np.arange(.17,.62,.035): cbox(m,'P_Plastic',.19,.36,-.346,-.338,z,z+.012,GREY,.002)
for x in(-.3,.3): cbox(m,'P_Galv',x-.02,x+.02,-.33,.015,.055,.1,STEEL,.004); cbox(m,'P_Galv',x-.02,x+.02,-.012,.015,-.04,.1,STEEL,.004); tube(m,'P_Galv',[(x,-.28,.06),(x,-.005,-.03)],.008,6,STEEL)
tube(m,'P_Plastic',[(.4,-.11,.22),(.45,-.1,.2),(.47,-.05,.12),(.47,-.03,-.25),(.46,-.03,-.55),(.47,-.025,-.9)],.014,7,C(.45,.44,.4)); tube(m,'P_Plastic',[(.4,-.14,.17),(.43,-.12,.13),(.44,-.05,.02),(.43,-.02,-.6)],.008,6,DARK)
m=new('MeterBox',.34,.13,.42,70,wall=True)
cbox(m,'P_Plastic',-.15,.15,-.11,.015,0,.4,C(.48,.46,.38),.012); cbox(m,'P_Plastic',-.128,.128,-.122,-.108,.02,.38,C(.55,.53,.45),.006); cbox(m,'H_Glass',-.07,.07,-.127,-.121,.22,.32,C(.3,0,0),.002); cbox(m,'P_Paint',-.085,.085,-.126,-.121,.09,.16,C(.05,.05,.05),.002)
for x in(-.11,.11):
    for z in(.04,.36): lathe(m,'P_Galv',(x,-.121,z),[(.008,0),(.006,.005),(0,.006)],8,STEEL,R=rot('x',PI/2))
cbox(m,'P_Galv',.09,.115,-.135,-.122,.18,.22,STEEL,.003); tube(m,'P_Plastic',[(-.05,-.045,.39),(-.05,-.03,.55),(-.05,-.015,.85),(-.05,-.012,1.15)],.017,8,GREY); tube(m,'P_Plastic',[(.05,-.045,.01),(.05,-.02,-.2),(.05,-.012,-.55)],.015,8,GREY)
for z in(.6,1.0,-.35): cbox(m,'P_Galv',-.08 if z>0 else .02,-.02 if z>0 else .08,-.032,.012,z,z+.018,STEEL,.002)
m=new('WallLamp',.22,.3,.3,70,wall=True)
lathe(m,'P_Paint',(0,.015,.1),[(.065,0),(.065,.02),(.05,.03),(0,.032)],16,DARK,R=rot('x',PI/2)); tube(m,'P_Paint',[(0,-.01,.1),(0,-.07,.11),(0,-.12,.17),(0,-.18,.205),(0,-.215,.19)],.011,8,DARK); tube(m,'P_Paint',[(0,-.01,.05),(0,-.07,.09),(0,-.11,.16)],.006,6,DARK)
lathe(m,'P_Paint',(0,-.22,.13),[(.098,0),(.100,.003),(.088,.019),(.070,.034),(.046,.050),(.028,.060),(.026,.072),(.014,.078),(0,.079)],24,C(.05,.09,.06)); lathe(m,'P_White',(0,-.22,.13),[(0,.06),(.04,.045),(.09,.002),(.098,0)],18,WHITE)
lathe(m,'P_Plastic',(0,-.22,.105),[(.02,0),(.02,.04)],10,DARK); lathe(m,'P_Light',(0,-.22,.045),[(0,0),(.014,.002),(.026,.009),(.034,.020),(.036,.032),(.032,.046),(.023,.058),(.019,.066)],18,C(1,.82,.5))
m=new('Dish',.66,.5,.72,110,wall=True)
Rd=rot('x',PI/2+.45)@np.diag([1,1,1.]); c=V3(0,-.3,.4)
lathe(m,'P_White',c,[(0,0),(.08,.004),(.17,.02),(.25,.045),(.315,.075),(.325,.078),(.325,.086),(.31,.085),(.25,.058),(.17,.033),(.08,.017),(0,.013)],28,WHITE,R=Rd,sq=(1,1.08))
ax=Rd@V3(0,0,1); tube(m,'P_Galv',[c+Rd@V3(0,-.31,.08),c+ax*.3+Rd@V3(0,-.03,0)],.011,7,STEEL); lathe(m,'P_Plastic',c+ax*.3,[(0,-.05),(.022,-.048),(.028,.02),(.02,.04),(0,.042)],12,GREY,R=Rd)
tube(m,'P_Galv',[c-ax*.01,(0,-.2,.3),(0,-.07,.22),(0,-.06,.08)],.022,9,GREY); cbox(m,'P_Galv',-.06,.06,-.02,.015,.02,.2,GREY,.005); tube(m,'P_Galv',[(0,-.06,.1),(0,-.01,.1)],.022,9,GREY); tube(m,'P_Cable',[c+ax*.3,c+Rd@V3(.02,-.3,.1),(.03,-.04,.15),(.04,-.012,-.4)],.005,5,DARK)
m=new('Exhaust',.22,.28,.26,70,wall=True)
lathe(m,'P_Galv',(0,.015,.13),[(.095,0),(.095,.022),(.07,.028),(.06,.03)],20,STEEL,R=rot('x',PI/2)); tube(m,'P_Rust',[(0,.0,.13),(0,-.13,.13),(0,-.18,.118),(0,-.2,.075),(0,-.2,.04)],.055,16,DARK,False); tube(m,'P_Galv',[(0,-.2,.05),(0,-.2,.03)],.064,16,STEEL,False)
for a in np.linspace(0,2*PI,5)[:-1]: lathe(m,'P_Rust',(math.cos(a)*.079,-.008,.13+math.sin(a)*.079),[(.008,0),(.006,.005),(0,.006)],8,DARK,R=rot('x',PI/2))
# ---------------- on the ground
def cylinder_gas(m,x,y):
    lathe(m,'P_Paint',(x,y,0),[(.12,0),(.135,.004),(.135,.035),(.122,.045),(.14,.075),(.158,.12),(.158,.245),(.162,.25),(.162,.265),(.158,.27),(.158,.45),(.14,.51),(.09,.55),(.03,.562),(0,.564)],20,RED)
    lathe(m,'P_Galv',(x,y,.56),[(.022,0),(.022,.045),(.012,.05),(0,.052)],10,STEEL); torus(m,'P_Paint',(x,y,.635),.095,.011,20,6,RED,'z')
    for a in(0,2.1,4.2): tube(m,'P_Paint',[(x+.085*math.cos(a),y+.085*math.sin(a),.54),(x+.095*math.cos(a),y+.095*math.sin(a),.635)],.011,6,RED)
m=new('GasPair',.72,.36,.65,70); cylinder_gas(m,-.175,0); cylinder_gas(m,.175,.01)
def pot(m,r,h,col=TERRA,x=0,y=0,z=0):
    lathe(m,'P_Paint',(x,y,z),[(0,0),(r*.68,0),(r*.74,.012),(r*.97,h*.82),(r*1.1,h*.84),(r*1.1,h),(r*.93,h),(r*.9,h*.88),(0,h*.87)],16,col); lathe(m,'P_Rust',(x,y,z),[(r*.92,h*.9),(r*.4,h*.93),(0,h*.94)],12,SOIL)
_P0=0
m=new('PotCroton',.6,.6,.85,45); pot(m,.17,.28); g=np.random.default_rng(3)
for s in range(5):
    a=s*1.3; top=V3(.09*math.cos(a),.09*math.sin(a),g.uniform(.48,.75)); tube(m,'P_Rust',[(0,0,.24),top*V3(.6,.6,.7),top],[.009,.007,.004],5,C(.08,.06,.02))
    for q in range(11):
        t=g.uniform(.45,1.02); p=V3(0,0,.24)+(top-V3(0,0,.24))*min(t,1); b=g.uniform(0,6.28); col=[C(.05,.16,.02),C(.42,.3,.02),C(.35,.05,.015),C(.08,.2,.03),C(.3,.12,.01)][int(g.integers(5))]; leaf(m,p,(math.cos(b),math.sin(b),g.uniform(.1,.9)),g.uniform(.13,.2),g.uniform(.05,.075),col,.45,n=3)
m=new('PotTulsi',.46,.46,1.05,70)
for k in range(5):
    w=.2 if k in(0,4) else .165
    for sx,sy,lx,ly in((0,-1,w,.05),(0,1,w,.05),(-1,0,.05,w-.1),(1,0,.05,w-.1)): cbox(m,'P_Paint',sx*(w-.05)-lx,sx*(w-.05)+lx,sy*(w-.05)-ly,sy*(w-.05)+ly,k*.095,k*.095+.088,C(.3,.085,.04) if k not in(0,4) else C(.55,.52,.45),.008)
    if k<4: cbox(m,'P_Concrete',-w+.012,w-.012,-w+.012,w-.012,k*.095+.084,k*.095+.098,CEM,.002)
cbox(m,'P_Rust',-.13,.13,-.13,.13,.44,.46,SOIL,.003)
for s in range(9):
    a=s*.7; rr=.02+.008*s%.09; top=V3(rr*2.2*math.cos(a),rr*2.2*math.sin(a),g.uniform(.72,1.0)); tube(m,'P_Rust',[(rr*math.cos(a),rr*math.sin(a),.44),top],[.006,.003],4,C(.1,.09,.04))
    for q in range(13):
        p=V3(rr*math.cos(a),rr*math.sin(a),.46)+(top-V3(rr*math.cos(a),rr*math.sin(a),.46))*g.uniform(.3,1.); b=g.uniform(0,6.28); leaf(m,p,(math.cos(b),math.sin(b),g.uniform(-.1,.6)),g.uniform(.045,.07),.032,C(.05,.17,.025) if q%4 else C(.1,.07,.08),.3,n=2)
m=new('PotAloe',.6,.6,.62,45); pot(m,.19,.22,C(.28,.1,.05))
for q in range(17):
    a=q*2.4; L=.22+.2*g.random(); el=.5+.9*q/17; d=V3(math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)); p0=V3(.035*math.cos(a),.035*math.sin(a),.2)
    m.tube('P_Cloth',[p0+d*L*t+V3(0,0,-.09*L*t*t*(1.6-el)) for t in np.linspace(0,1,7)],[.024,.028,.025,.020,.014,.008,.001],7,C(.09*g.uniform(.8,1.15),.22*g.uniform(.85,1.1),.09),False)
m=new('Chair',.56,.56,.84,70); cc=C(.6,.6,.56)
cbox(m,'P_Plastic',-.23,.23,-.23,.21,.41,.445,cc,.014)
for sx in(-1,1):
    for sy in(-1,1): tube(m,'P_Plastic',[(sx*.255,sy*.245,0),(sx*.21,sy*.2,.43)],[.018,.027],9,cc)
    tube(m,'P_Plastic',[(sx*.21,.19,.43),(sx*.22,.235,.62),(sx*.2,.27,.82)],[.026,.022,.02],9,cc); tube(m,'P_Plastic',[(sx*.215,-.19,.43),(sx*.25,-.2,.6),(sx*.255,-.13,.645),(sx*.245,.12,.64),(sx*.225,.235,.62)],.022,8,cc)
tube(m,'P_Plastic',[(-.205,.27,.815),(-.1,.29,.84),(.1,.29,.84),(.205,.27,.815)],.028,9,cc); tube(m,'P_Plastic',[(-.215,.232,.6),(0,.25,.6),(.215,.232,.6)],.018,8,cc)
for x in(-.12,-.04,.04,.12): cbox(m,'P_Plastic',x-.022,x+.022,.248,.268,.6,.83,cc,.006)
m=new('Slippers',.95,.55,.04,45)
cbox(m,'P_Rust',-.42,.2,-.2,.2,0,.014,C(.12,.07,.03),.006)
for x in np.arange(-.39,.18,.038): cbox(m,'P_Rust',x,x+.022,-.175,.175,.012,.022,C(.16,.09,.035),.004)
def sandal(x,y,yaw,col,strap):
    R=rot('z',yaw); sx=1 if x>.2 else -1; o=[(.0,.128),(.022,.124),(.040,.108),(.047,.080),(.045,.045),(.036,.005),(.031,-.040),(.034,-.085),(.028,-.112),(.010,-.125),(-.012,-.125),(-.029,-.110),(-.034,-.080),(-.033,-.040),(-.037,.0),(-.043,.045),(-.042,.085),(-.028,.115)]; q=np.array(o)*[sx,1]; q=q if ((q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum()>0) else q[::-1]; T=np.c_[R,V3(x,y,0)]; dk=[v*.45 for v in col[:3]]+[1]
    m.plate('P_Plastic',q,0,.010,dk,T,c=.002,soft=True); m.plate('P_Plastic',q*.985,.0098,.022,col,T,c=.003,soft=True); [cbox(m,'P_Plastic',-.024,.024,v,v+.004,.0215,.0228,[c_*.8 for c_ in col[:3]]+[1],.0004,R=R,o=V3(x,y,0)) for v in np.linspace(-.10,.10,12)]
    for s in(-1,1): tube(m,'P_Plastic',[V3(x,y,0)+R@V3(0,.07,.02),V3(x,y,0)+R@V3(s*.022,.035,.05),V3(x,y,0)+R@V3(s*.045,-.01,.022)],.0055,6,strap)
sandal(.3,-.02,.1,BLUE,WHITE); sandal(.42,.0,-.12,BLUE,WHITE); sandal(.0,-.28,.4,DARK,DARK); sandal(.12,-.3,.15,DARK,DARK)
m=new('Bucket',.56,.4,.4,45)
lathe(m,'P_Plastic',(0,0,0),[(0,0),(.12,0),(.128,.015),(.168,.33),(.178,.335),(.178,.352),(.16,.352),(.156,.33),(.119,.022),(0,.02)],22,BLUE)
tube(m,'P_Galv',[(.17*math.cos(a),-.11*math.sin(a),.33-.05*math.sin(a)) for a in np.linspace(0,PI,13)],.0045,5,STEEL)
lathe(m,'P_Plastic',(.245,-.08,0),[(0,0),(.045,0),(.057,.115),(.049,.115),(.039,.008),(0,.008)],16,PINK); tube(m,'P_Plastic',[(.295,-.08,.1),(.33,-.08,.085),(.32,-.08,.04),(.292,-.08,.03)],.007,6,PINK)
lathe(m,'H_Glass',(0,0,0),[(.143,.21),(0,.21)],18,C(.1,0,0))
m=new('Tap',.4,.4,.82,70)
tube(m,'P_Galv',[(0,.08,0),(0,.08,.72),(0,.07,.755),(0,.04,.765),(0,-.02,.765)],.017,10,STEEL)
for z in(.12,.45,.7): lathe(m,'P_Galv',(0,.08,z),[(.017,0),(.025,.004),(.025,.035),(.017,.039)],10,STEEL)
tube(m,'P_Galv',[(0,-.01,.765),(0,-.085,.765),(0,-.11,.755),(0,-.118,.72)],[.022,.022,.018,.013],10,C(.4,.28,.08)); tube(m,'P_Galv',[(0,-.055,.765),(0,-.055,.82)],.008,6,STEEL); tube(m,'P_Plastic',[(-.035,-.055,.82),(.035,-.055,.82)],.009,7,RED)
cbox(m,'P_Concrete',-.2,.2,-.24,.14,0,.05,CEM,.015); cbox(m,'P_Concrete',-.045,.045,.07,.15,0,.6,CEM,.012)
def clothes(n,name,seed):
    g=np.random.default_rng(seed); m=new(name,2.7,.3,1.9,70)
    for x in(-1.3,1.3): tube(m,'P_Galv',[(x,0,0),(x,0,1.82)],.022,8,STEEL); tube(m,'P_Galv',[(x,-.14,1.8),(x,.14,1.8)],.012,6,STEEL); lathe(m,'P_Concrete',(x,0,0),[(.11,0),(.09,.06),(0,.065)],12,CEM)
    line=lambda x:1.78-.09*(1-(x/1.3)**2)
    tube(m,'P_Cable',[(x,0,line(x)) for x in np.linspace(-1.3,1.3,17)],.004,5,DARK)
    w=2.35/n
    for i in range(n):
        cx=-1.175+(i+.5)*w; kind=int(g.integers(3)); ww=min(w*.88,[.46,.34,.52][kind]); hh=[.66,.82,.5][kind]; col=[WHITE,BLUE,RED,C(.05,.3,.25),YEL,PINK,C(.07,.07,.09),C(.4,.12,.3),C(.15,.25,.45)][int(g.integers(9))]; G=[]; ph=g.uniform(0,6)
        for k in range(8):
            t=k/7; row=[]
            for j in range(8):
                u=j/7; wid=1.
                if kind==0: wid=1.25 if t<.22 else .78
                x=cx+(u-.5)*ww*wid; y=.022*math.sin(u*9+ph)*min(1,t*2)+.012*math.sin(u*17+t*5); z=line(x)-t*hh
                if kind==1 and t>.35 and j in(3,4): x+=(-1 if j==3 else 1)*.035*(t-.35)*2
                row.append((x,y,z))
            G.append(row)
        sheetg(m,'P_Cloth',G,col)
        for u in(.18,.82): x=cx+(u-.5)*ww; cbox(m,'P_Plastic',x-.008,x+.008,-.03,.03,line(x)-.03,line(x)+.025,GREEN,.002)
clothes(4,'ClothesA',5); clothes(6,'ClothesB',9)
m=new('Dustbin',.48,.48,.7,70)
lathe(m,'P_Plastic',(0,0,0),[(0,0),(.155,0),(.165,.02),(.208,.6),(.222,.605),(.222,.625),(.208,.63)],22,GREEN)
lathe(m,'P_Plastic',(0,0,.62),[(.232,0),(.234,.025),(.2,.04),(.09,.065),(0,.07)],22,C(.03,.13,.05)); tube(m,'P_Plastic',[(-.05,0,.685),(-.04,0,.72),(.04,0,.72),(.05,0,.685)],.01,6,DARK)
for s in(-1,1): tube(m,'P_Plastic',[(s*.19,-.04,.52),(s*.235,-.04,.55),(s*.235,.04,.55),(s*.19,.04,.52)],.012,6,DARK)
m=new('SandHeap',1.9,1.6,.55,70,coll=1)
nr,na=11,32; g=np.random.default_rng(8); nz=g.standard_normal((nr,na)); G=[]
for i in range(nr):
    t=i/(nr-1); row=[]
    for j in range(na+1):
        a=j/na*2*PI; q=nz[i,j%na]; rr=(.02+t*.82)*(1+.1*math.sin(3*a+1)+.035*q); z=max(.46*(1-t**1.25)+.016*q*(0<t<1),-.0) if i<nr-1 else -.03; row.append((rr*math.cos(a),rr*math.sin(a)*.82,z))
    G.append(row)
G=np.array(G); sheetg(m,'P_Sand',G[::-1],C(.42,.27,.12))
tube(m,'P_Wood',[(.5,-.28,.2),(.73,-.55,.55),(.86,-.7,.8)],.017,8,C(.3,.18,.08)); torus(m,'P_Wood',(.89,-.735,.85),.05,.012,14,6,C(.3,.18,.08),'x'); cbox(m,'P_Rust',-.11,.11,-.15,.15,-.006,.006,DARK,.003,R=rot('z',.86)@rot('x',-.85),o=V3(.43,-.2,.14))
m=new('Laterite',1.4,.8,.62,70,coll=1); g=np.random.default_rng(12)
g2=np.random.default_rng(77)
def lat(x0,x1,y0,y1,z0,z1,ang):
    R=rot('z',ang); o=V3((x0+x1)/2,(y0+y1)/2,0); t=MB(0); j=lambda:float(g2.uniform(-.006,.006)); t.hexa('W_Laterite',[[[(sx*(x1-x0)/2+j(),sy*(y1-y0)/2+j(),z+(j() if z>.3 else 0)) for z in(z0,z1)] for sy in(-1,1)] for sx in(-1,1)],.013,col=C(1,1,1,.55),M=np.c_[R,o])
    for P,F,uv,u1,col,N in t.d['W_Laterite']: m.add('W_Laterite',P,F,uv,np.stack([P[:,2]+.6,np.full(len(P),.62)-P[:,2]],1),col,N)
for k,(n_,off) in enumerate(((3,0),(3,.06),(2,.16))):
    for i in range(n_):
        for j in range(3 if k<2 else 2): x=-.66+off+i*.42+g.uniform(-.015,.015); y=-.36+j*.235+g.uniform(-.012,.012); lat(x,x+.39,y,y+.215,k*.202,k*.202+.198,g.uniform(-.05,.05))
m=new('TileStack',1.1,.5,.5,70,coll=1); g=np.random.default_rng(13)
for sx in(-.28,.24):
    for i in range(int(g.integers(8,11))):
        z=.03+i*.032; dx=g.uniform(-.02,.02); col=C(g.random(),0,0,1)
        u=np.array([-.21,-.2,-.185,-.17,-.155,-.12,-.05,-.03,-.012,.0,.012,.03,.05,.12,.155,.17,.185,.2,.21]); h_=np.array([.004,.016,.021,.016,.005,0,0,.006,.017,.021,.017,.006,0,0,.005,.016,.021,.016,.004]); yy=np.array([-.19,-.186,.186,.19]); th=.0125; X_=sx+dx+u; G=np.array([[(a,dx+b,z+c+th-(.003 if b in(-.19,.19) else 0)) for a,c in zip(X_,h_)] for b in yy]); grid(m,'H_Tiles',G,col); grid(m,'H_Tiles',(G*[1,1,1]-[0,0,th]+np.array([0,0,.003])*(np.abs(yy)>.188)[:,None,None])[:, ::-1],col)
        for b,ny in((-.19,-1),(.19,1)): E=np.array([[(a,dx+b,z+c+q*(th-.003)) for a,c in zip(X_,h_)] for q in(0,1)]); m.put('H_Tiles',E.reshape(-1,3),[(i_,i_+1,i_+20) for i_ in range(18)]+[(i_,i_+20,i_+19) for i_ in range(18)],(0,ny,0),col)
        for i_,nx in((0,-1),(18,1)): cbox(m,'H_Tiles',X_[i_]-.0015,X_[i_]+.0015,dx-.187,dx+.187,z+.004,z+.004+th-.002,col,.001)
for x in(-.45,-.1,.08,.42): cbox(m,'P_Wood',x-.035,x+.035,-.2,.2,0,.032,C(.2,.12,.06),.004)
m=new('Bicycle',1.75,.5,1.05,70)
fc=C(.02,.05,.14)
for x in(-.54,.54):
    torus(m,'P_Plastic',(x,0,.33),.31,.022,32,7,DARK); torus(m,'P_Galv',(x,0,.33),.28,.008,32,5,STEEL); tube(m,'P_Galv',[(x,-.045,.33),(x,.045,.33)],.022,8,STEEL)
    for a in np.linspace(0,PI,9)[:-1]: tube(m,'P_Galv',[(x+.28*math.cos(a),0,.33+.28*math.sin(a)),(x-.28*math.cos(a),0,.33-.28*math.sin(a))],.0025,3,STEEL,False)
    tube(m,'P_Paint',[(x+.36*math.cos(a),0,.33+.36*math.sin(a)) for a in np.linspace(.35,2.8,12)],.014,6,fc)
BB=V3(-.06,0,.3); ST_=V3(-.2,0,.79); HD=V3(.36,0,.77)
for a,b in((BB,ST_),(ST_,HD),(BB,HD+V3(.03,0,-.11)),((-.54,0,.33),BB),((-.54,0,.33),ST_+V3(.01,0,-.03)),(HD+V3(-.01,0,.05),(.42,0,.62)),((.42,0,.62),(.54,0,.33))): tube(m,'P_Paint',[V3(*a),V3(*b)],.016,9,fc)
tube(m,'P_Galv',[ST_,ST_+V3(-.03,0,.1)],.012,8,STEEL); cbox(m,'P_Plastic',-.36,-.12,-.055,.055,.88,.92,DARK,.018); tube(m,'P_Galv',[HD,HD+V3(-.02,0,.21)],.012,8,STEEL); tube(m,'P_Galv',[(.27,-.27,.95),(.33,-.2,.99),(.35,0,.98),(.33,.2,.99),(.27,.27,.95)],.012,8,STEEL)
for s in(-1,1): tube(m,'P_Plastic',[(.305,s*.235,.97),(.255,s*.285,.945)],.018,9,DARK)
torus(m,'P_Galv',(-.06,-.035,.3),.085,.008,20,5,STEEL); tube(m,'P_Galv',[(-.06,-.06,.3),(.05,-.07,.22)],.01,6,STEEL); cbox(m,'P_Plastic',.02,.1,-.13,-.06,.205,.23,DARK,.005); tube(m,'P_Galv',[(-.1,.03,.3),(-.3,.13,.01)],.01,6,STEEL); cbox(m,'P_Galv',-.72,-.38,-.07,.07,.69,.705,STEEL,.004)
# ---------------- shop things
def packet(m,col,R,o,sd):
    g=np.random.default_rng(sd); u=np.linspace(-1,1,7); v=np.array([-1.,-.80,-.74,-.45,0,.45,.74,.80,1.]); lt=[min(1,c*1.5+.1) for c in col[:3]]+[1]
    for s in(-1,1):
        G=np.array([[(a*.058*(1-.05*(1-abs(b))),s*(.0008+(.020*((1-a*a)**.6)*max(0,1-(b/.76)**2)**.55 if abs(b)<.76 else .0012*(int((a+1)*8)%2))+.0012*float(g.normal())*(abs(b)<.7)*(abs(a)<.99)),b*.072) for a in(u if s<0 else u[::-1])] for b in v]); c=np.array([[lt if .15<abs(b)<.5 and abs(a)<.75 else col for a in u] for b in v]); grid(m,'P_Plastic',G@R.T+o,c)
m=new('Snacks',1.1,.12,.9,70); g=np.random.default_rng(21); PK=[RED,YEL,GREEN,BLUE,ORG,C(.5,.5,.52),C(.3,.02,.2)]
tube(m,'P_Galv',[(-.55,0,.87),(.55,0,.87)],.006,6,STEEL)
for i in range(6):
    x=-.47+i*.188; z=.86; col=PK[int(g.integers(len(PK)))]; tube(m,'P_Cable',[(x,0,.87),(x,0,.12)],.002,3,DARK,False)
    while z>.14+g.random()*.15:
        a=g.uniform(-.14,.14); Rz=rot('z',a*2)@rot('y',a); o=V3(x+g.uniform(-.012,.012),g.uniform(-.015,.01),z-.075); packet(m,col,Rz,o,int(z*1e4)); z-=.13
def crate(m,x,y,z,col,w=.44,d=.32,h=.27,ang=0.): crate_box(m,x,y,z,w,d,h,col,ang)
def crate_old(m,x,y,z,col,w=.44,d=.32,h=.27,ang=0.):
    R=rot('z',ang); o=V3(x,y,z); B=lambda *a:cbox(m,'P_Plastic',*a,col,.005,R=R,o=o)
    for sx in(-1,1):
        for sy in(-1,1): B(sx*w/2-.025*(sx>0),sx*w/2+.025*(sx<0),sy*d/2-.025*(sy>0),sy*d/2+.025*(sy<0),0,h)
        for z0,t in((0,.05),(.11,.045),(h-.045,.045)): B(sx*w/2-.014*(sx>0),sx*w/2+.014*(sx<0),-d/2+.024,d/2-.024,z0,z0+t)
    for sy in(-1,1):
        for z0,t in((0,.05),(.11,.045),(h-.045,.045)): B(-w/2+.024,w/2-.024,sy*d/2-.014*(sy>0),sy*d/2+.014*(sy<0),z0,z0+t)
    for x_ in np.linspace(-w/2+.07,w/2-.07,4): B(x_-.028,x_+.028,-d/2+.012,d/2-.012,.004,.016)
m=new('Crates',.5,.4,.84,70,coll=1); crate(m,0,0,0,C(.3,.07,.05),ang=.03); crate(m,.01,.01,.275,C(.06,.13,.3),ang=-.06); crate(m,-.01,0,.55,C(.36,.27,.07),ang=.09)
m=new('Sacks',.9,.55,.6,70,coll=1)
def sack(x,y,r,h,col,seed,lean=0.):
    g=np.random.default_rng(seed); n=30; t=np.linspace(0,2*PI,n+1); ph=g.uniform(0,6,6); G=[]
    for f,rr,k in((0,.0,0),(0,.80,0),(.02,.93,.3),(.10,1.02,.6),(.26,1.07,1),(.44,1.05,1),(.60,.99,1),(.74,.88,1.2),(.84,.70,1.6),(.90,.50,2.2),(.925,.42,2.2),(.945,.44,2.2),(.97,.60,2.6),(1.,.70,3.),(.985,.66,3.),(.95,.35,2.)):
        w=1+k*(.018*np.sin(3*t+ph[0]+f*5)+.012*np.sin(5*t+ph[1]-f*7)+.010*np.sin(11*t+ph[2]+f*3)); G.append(np.stack([x+r*rr*w*np.cos(t),y+r*rr*.84*w*np.sin(t),np.full(n+1,f*h)+(.012*np.sin(4*t+ph[3]) if f>.95 else 0*t)],1))
    grid(m,'P_Cloth',np.array(G)[:, ::1],col); m.ring('P_Cloth',(x,y,h*.925),r*.44,.008,(.1,0,1),24,6,C(.10,.07,.03)); m.ring('P_Cloth',(x,y,h*.935),r*.44,.007,(-.1,.05,1),24,6,C(.10,.07,.03)); m.tube('P_Cloth',[(x+r*.44,y-r*.05,h*.93),(x+r*.62,y-r*.12,h*.86),(x+r*.72,y-r*.10,h*.74)],[.007,.007,.005],6,C(.10,.07,.03)); m.boxes('P_Cloth',[(x-r*.5,x+r*.5,y-r*.93,y-r*.90,h*.34,h*.52)],col=[v*.55 for v in col[:3]]+[1],r=.001) if False else None
sack(-.23,0,.2,.56,JUTE,1); sack(.2,.03,.19,.5,C(.33,.22,.1),2); sack(.03,-.2,.14,.3,C(.4,.33,.2),3)
m=new('Fridge',.68,.64,1.72,70,coll=1); fc2=C(.45,.04,.03)
for x0,x1,y0,y1,z0,z1 in((-.33,-.29,-.27,.3,.1,1.62),(.29,.33,-.27,.3,.1,1.62),(-.29,.29,.25,.3,.1,1.62),(-.33,.33,-.3,.3,1.62,1.72),(-.33,.33,-.3,.3,.04,.24)): cbox(m,'P_Plastic',x0,x1,y0,y1,z0,z1,fc2,.014)
cbox(m,'P_Light',-.27,.27,-.283,-.28,1.645,1.7,C(.35,.4,.45),.001); cbox(m,'P_White',-.29,.29,.235,.25,.24,1.62,WHITE,.004); g=np.random.default_rng(30)
for z in(.25,.6,.95,1.28):
    cbox(m,'P_Galv',-.29,.29,-.2,.23,z-.012,z,STEEL,.002)
    for i in range(6): lathe(m,'P_Plastic',(-.23+i*.092,-.13,z),[(0,0),(.033,0),(.035,.15),(.012,.21),(.012,.235),(0,.236)],8,[ORG,DARK,C(.2,.35,.05),YEL,RED,C(.3,.3,.33)][int(g.integers(6))])
for x0,x1,z0,z1 in((-.31,-.27,.25,1.61),(.27,.31,.25,1.61),(-.27,.27,.25,.29),(-.27,.27,1.57,1.61)): cbox(m,'P_Plastic',x0,x1,-.31,-.27,z0,z1,GREY,.006)
for x in(-.19,.13): tube(m,'H_Glass',[(x,-.29,.33),(x+.06,-.29,1.53)],.0025,3,C(.2,0,0),False)
tube(m,'P_Galv',[(.23,-.31,.75),(.23,-.345,.78),(.23,-.345,1.12),(.23,-.31,1.15)],.012,8,STEEL)
for x in(-.27,.27):
    for y in(-.23,.23): lathe(m,'P_Plastic',(x,y,0),[(.028,0),(.028,.042)],8,DARK)
m=new('Stool',.36,.36,.45,45)
cbox(m,'P_Wood',-.17,.17,-.17,.17,.41,.45,C(.3,.18,.08),.01)
for sx in(-1,1):
    for sy in(-1,1): tube(m,'P_Wood',[(sx*.16,sy*.16,0),(sx*.125,sy*.125,.42)],[.02,.024],8,C(.25,.15,.07))
for s in(-1,1): tube(m,'P_Wood',[(s*.145,-.145,.15),(s*.145,.145,.15)],.012,7,C(.25,.15,.07)); tube(m,'P_Wood',[(-.14,s*.14,.2),(.14,s*.14,.2)],.012,7,C(.25,.15,.07))
torus(m,'P_Wood',(0,0,.412),.02,.004,10,4,C(.2,.12,.06),'z')
m=new('Broom',.45,.3,1.25,45); g=np.random.default_rng(31)
top=V3(0,.14,1.25); bot=V3(0,-.0,.42); tube(m,'P_Wood',[top,bot],.014,9,C(.35,.22,.1))
for i in range(46):
    a=g.uniform(0,6.28); r_=math.sqrt(g.random()); e=V3(.17*r_*math.cos(a),-.06+.08*r_*math.sin(a),g.uniform(0,.03)); tube(m,'P_Cloth',[bot+V3(.015*math.cos(a),.015*math.sin(a),.05),bot+(e-bot)*.5+V3(0,0,.04),e],[.004,.003,.0015],3,C(.36,.26,.08),False)
for z in(.4,.47): torus(m,'P_Plastic',(0,-.0+(z-.42)*.17,z),.024,.006,12,5,RED,'z')
m=new('Board',.66,.5,.95,70)
for s in(-1,1):
    R=rot('x',-s*.24); o=V3(0,s*.23,0)
    cbox(m,'P_Paint',-.3,.3,-.012,.012,.16,.92,BLUE if s<0 else GREEN,.006,R=R,o=o); cbox(m,'P_Paint',-.25,.25,-.017,.017,.34,.74,C(.55,.52,.4),.003,R=R,o=o); cbox(m,'P_Paint',-.25,.25,-.019,.019,.78,.86,YEL,.003,R=R,o=o)
    for x in(-.3,.3): cbox(m,'P_Galv',x-.018,x+.018,-.018,.018,0,.95,STEEL,.004,R=R,o=o)
    for z in(.16,.92): cbox(m,'P_Galv',-.3,.3,-.018,.018,z-.018,z+.018,STEEL,.004,R=R,o=o)
m=new('Awning',1.9,.95,.6,70,wall=True)
G=[[( (j/12-.5)*1.85, .01-.85*t, .48-.3*t-.045*math.sin(PI*t)-.035*abs(math.sin(j/12*PI*3))*t) for j in range(13)] for t in np.linspace(0,1,8)]
G=np.array(G); sheetg(m,'P_Cloth',G,JUTE); edge=G[-1]; sheetg(m,'P_Cloth',[edge,[(x,y-.005,z-.09-.02*(j%2)) for j,(x,y,z) in enumerate(edge)]],C(.2,.13,.055))
tube(m,'P_Wood',edge+V3(0,0,.004),.016,7,C(.3,.2,.1))
for x in(-.86,.86): tube(m,'P_Wood',[(x,.012,.02),(x,-.82,.17)],.017,8,C(.3,.2,.1)); cbox(m,'P_Rust',x-.03,x+.03,-.012,.015,0,.07,DARK,.004); tube(m,'P_Cable',[(x,.008,.55),(x,-.45,.32)],.004,4,DARK)
# ---------------- fruit stall things
m=new('Scale',.34,.34,.34,45)
cbox(m,'P_Paint',-.15,.15,-.11,.11,.008,.07,GREEN,.011); cbox(m,'P_Paint',-.12,.12,-.08,.08,.069,.076,GREEN,.002); lathe(m,'P_Galv',(0,0,.07),[(.035,0),(.026,.09),(.04,.1),(0,.102)],12,STEEL); lathe(m,'P_Galv',(0,0,.172),[(0,0),(.09,.004),(.16,.035),(.168,.04),(.16,.045),(.09,.016),(0,.012)],26,STEEL)
lathe(m,'P_White',(0,-.11,.09),[(.062,0),(.062,.025),(.052,.028),(0,.028)],22,WHITE,R=rot('x',PI/2)); torus(m,'P_Galv',(0,-.139,.09),.062,.006,22,5,STEEL); tube(m,'P_Paint',[(0,-.14,.09),(.028,-.14,.125)],.003,4,RED)
for x in(-.11,.11): lathe(m,'P_Plastic',(x,-.05,0),[(.018,0),(.018,.008)],8,DARK)
m=new('FruitCrate',.55,.42,.34,70); g=np.random.default_rng(41); crate(m,0,0,0,C(.05,.12,.28),.52,.38,.24)
base=[ORG,C(.6,.33,.02),C(.3,.36,.04),C(.45,.04,.02)][1]
for i in range(6):
    for j in range(4):
        for k,(zz,sc) in enumerate(((.19,1),(.25,.6))):
            if k and (i in(0,5) or j in(0,3)): continue
            r_=g.uniform(.037,.044); c=[base,ORG,C(.55,.3,.02)][int(g.integers(3))]; fruit(m,'round',V3(-.2+i*.08+g.uniform(-.008,.008)+k*.04,-.13+j*.087+g.uniform(-.008,.008),zz),r_*1.03,rot3(g),c)
m=new('BaseStone',.46,.46,.16,45)
lathe(m,'P_Concrete',(0,0,0),[(0,0),(.21,0),(.224,.010),(.228,.03),(.226,.10),(.219,.125),(.20,.143),(.13,.152),(.05,.155),(.037,.150),(.035,.11),(0,.11)],30,CEM,noise=.004,seed=5); torus(m,'P_Rust',(0,0,.157),.043,.008,16,6,DARK,'z')
for a in(0,2.1,4.2): lathe(m,'P_Rust',(.12*math.cos(a),.12*math.sin(a),.148),[(.014,0),(.012,.012),(0,.014)],8,DARK)
m=new('CashTin',.24,.18,.13,45)
cbox(m,'P_Paint',-.11,.11,-.08,.08,0,.075,C(.05,.1,.3),.005); cbox(m,'P_Paint',-.113,.113,-.083,.083,.077,.105,C(.06,.12,.34),.006); cbox(m,'P_Paint',-.114,.114,-.084,.084,.077,.082,C(.05,.1,.3),.001); cbox(m,'P_Plastic',-.035,.035,-.006,.006,.104,.107,DARK,.001)
tube(m,'P_Galv',[(-.045,.03,.104),(-.038,.03,.125),(.038,.03,.125),(.045,.03,.104)],.006,7,STEEL); cbox(m,'P_Galv',-.02,.02,-.09,-.08,.06,.092,STEEL,.003)
for x in(-.07,.07): tube(m,'P_Galv',[(x-.02,.083,.076),(x+.02,.083,.076)],.006,7,STEEL)
lathe(m,'P_Galv',(.04,-.02,.105),[(.018,0),(.018,.004),(0,.005)],10,STEEL); lathe(m,'P_Galv',(.07,.015,.105),[(.016,0),(.016,.004),(0,.005)],10,STEEL)
# ---------------- write the meshes
G=GLB(); TRI={}
for k,p in PR.items():
    O=p['m'].merged(); G.add('SM_D_'+k,O); TRI[k]=p['m'].tris(); P_=np.concatenate([q['P'] for q in O]); p['lo'],p['hi']=P_.min(0),P_.max(0)
G.save(OUT+'glb/details.glb'); say('meshes',len(PR),TRI)
if 'meshes' in sys.argv: sys.exit()
# ================================================================ the walls of the house models, seen from their four sides
AR=json.load(open(OUT+'archetypes.json')); META=json.load(open(OUT+'archetypes_meta.json')); RS=.05; ZN=200; Z0_=-.2
MATS={}; mid=lambda n:MATS.setdefault(n,len(MATS))
WALL=[mid(n) for n in('H_Wall','H_Wall2','H_Block','H_Laterite','H_Stone','H_Sheet_Wall')]; TRIM,WOOD,SHUT,PLINTH=mid('H_Trim'),mid('H_Wood'),mid('H_Shutter'),mid('H_Plinth')
NS=((0,-1),(1,0),(0,1),(-1,0))          # front, right, back, left: outward normal; along the wall = normal turned 90 deg counter-clockwise
RA={}
for f in range((len(AR)+35)//36):
    for nm,prs in glb_load(OUT+f'glb/house_{f:02d}.glb').items():
        i=int(nm[5:]); T=[];Mi=[]
        for mat,P,F in prs: Q=np.stack([P[:,0],-P[:,2],P[:,1]],1)[F]; T.append(Q); Mi.append(np.full(len(F),mid(mat)))
        T=np.concatenate(T); Mi=np.concatenate(Mi); k=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); k/=np.maximum(np.linalg.norm(k,axis=1),1e-12)[:,None]; sides=[]
        for sd,(nx,ny) in enumerate(NS):
            tx,ty=-ny,nx; half=(AR[i]['a'] if sd%2==0 else AR[i]['b'])/2; s0=-half-.6; ns=int((2*half+1.2)/RS)+1; D=np.full((ZN,ns),-99.,np.float32); Mm=np.full((ZN,ns),-1,np.int16)
            fc=(k[:,0]*nx+k[:,1]*ny)>.5; q=T[fc]; mi=Mi[fc]; S=q[:,:,0]*tx+q[:,:,1]*ty; O=(q[:,:,0]*nx+q[:,:,1]*ny).mean(1); Zt=q[:,:,2]
            j0=np.clip(((S.min(1)-s0)/RS+.02).astype(int),0,ns); j1=np.clip(np.ceil((S.max(1)-s0)/RS-.02).astype(int),0,ns); i0=np.clip(np.floor((Zt.min(1)-Z0_)/RS+.02).astype(int),0,ZN); i1=np.clip(np.ceil((Zt.max(1)-Z0_)/RS-.02).astype(int),0,ZN)
            o=np.flatnonzero((j1>j0)&(i1>i0)); o=o[np.argsort(O[o],kind='stable')]
            for a_,b_,c_,d_,dv,mv in zip(i0[o].tolist(),i1[o].tolist(),j0[o].tolist(),j1[o].tolist(),O[o].tolist(),mi[o].tolist()): D[a_:b_,c_:d_]=dv; Mm[a_:b_,c_:d_]=mv
            sides.append((s0,D,Mm,half))
        RA[i]=sides
say('walls of',len(RA),'models read')
CAND={}
def spots(i,sd,w,z0,z1,zlo,zhi,tol=.025,trim=False):
    """places on side sd of model i where a w x (z0..z1) thing lies flat on wall; bottom between zlo and zhi. -> array (s, z, depth)"""
    key=(i,sd,w,z0,z1,zlo,zhi)
    if key in CAND: return CAND[key]
    s0,D,Mm,half=RA[i][sd]; ok=np.isin(Mm,WALL)
    if trim: ok|=(Mm==TRIM)
    wc=max(1,int(math.ceil((w/.85+.08)/RS))); hc=max(1,int(math.ceil((z1-z0+.08)/RS)))
    if wc>=D.shape[1] or hc>=ZN: CAND[key]=np.zeros((0,3)); return CAND[key]
    lo=minimum_filter(np.where(ok,D,-99.),(hc,wc),mode='constant',cval=-99.); hi=maximum_filter(np.where(ok,D,99.),(hc,wc),mode='constant',cval=99.)
    rows=np.arange(ZN); z_base=Z0_+(rows-hc//2)*RS-z0+.02          # window centre row -> prop origin height
    r=np.flatnonzero((z_base>=zlo)&(z_base<=zhi)); good=(lo[r]>-90)&(hi[r]-lo[r]<=tol); ri,ci=np.nonzero(good); ri_=r[ri]
    A=np.stack([s0+(ci-wc//2+wc/2)*RS,z_base[ri_],hi[ri_,ci]],1) if len(ri) else np.zeros((0,3))
    A=A[np.abs(A[:,0])<half-w/2*.6]; CAND[key]=A; return A
EXT={}
def extent(i,sd,zmax=1.1):
    """how far the model reaches out near the ground, per column of the side (-99 = nothing)"""
    k=(i,sd)
    if k not in EXT: s0,D,Mm,half=RA[i][sd]; a=int((.03-Z0_)/RS); EXT[k]=D[a:int((zmax-Z0_)/RS)].max(0)
    return EXT[k]
DOOR={}
def doorway(i):
    """(u, floor height, door plane depth) of the front door, or None"""
    if i not in DOOR:
        DOOR[i]=None; d=META[str(i)]['door']
        if d and AR[i]['kind'] in('tile','flat','villa','flats','inst'):
            s0,D,Mm,half=RA[i][0]; j=int((d[0]-s0)/RS)
            if 0<=j<D.shape[1]:
                r=int((1.45-Z0_)/RS); c=Mm[:,max(j-6,0):j+7]; w=(c==WOOD).mean(1)>.45
                if w[r]:
                    k=r
                    while k>0 and w[k-1]: k-=1
                    zf=Z0_+k*RS
                    if -.1<zf<1.: DOOR[i]=(d[0],max(zf,0.),float(np.median(D[r,max(j-6,0):j+7][c[r]==WOOD])))
    return DOOR[i]
# ================================================================ the houses as they stand
IDX=json.load(open(OUT+'inst/index.json')); H=[]
for e in IDX['Houses']:
    A=np.fromfile(OUT+f"inst/{e['file']}.bin",'<f4').reshape(-1,10+e['cd']).astype(float); ai=int(e['mesh'].rsplit('_',1)[1])
    H.append(np.stack([A[:,0]/100,-A[:,1]/100,A[:,2]/100,-2*np.arctan2(A[:,5],A[:,6]),A[:,7],A[:,8],A[:,9],np.full(len(A),ai)],1))
H=np.concatenate(H); HX,HY,HZ,HYAW,HSX,HSY,HSZ=H[:,:7].T; HA=H[:,7].astype(int); nH=len(H)
akind=np.array([q['kind'] for q in AR]); ab=np.array([(q['a'],q['b'],q['nf']) for q in AR],float)
HK=akind[HA]; HW_=ab[HA,0]*np.abs(HSX); HD_=ab[HA,1]*np.abs(HSY); HNF=ab[HA,2].astype(int); HC,HS=np.cos(HYAW),np.sin(HYAW); say('houses',nH,collections.Counter(HK).most_common(5))
# ================================================================ where things go
rg=np.random.default_rng(4207); ROWS=[]      # (prop, x, y, z, yaw, house, kind 0 wall / 1 ground / 2 on floor, radius)
def world(h,u,v): return HX[h]+u*HC[h]-v*HS[h], HY[h]+u*HS[h]+v*HC[h]
def side_frame(h,i,sd):
    """arch side sd of house h -> function (s, depth) -> local u,v after stretch and mirror, and the turn of the thing"""
    nx,ny=NS[sd]; tx,ty=-ny,nx; sx,sy=HSX[h],HSY[h]; yaw=HYAW[h]+math.atan2(ny*math.copysign(1,sy),nx*math.copysign(1,sx))+PI/2
    return (lambda s,d:((tx*s+nx*d)*sx,(ty*s+ny*d)*sy)),yaw
taken={}          # per house
def wallthing(h,i,name,sides,zlo,zhi,z0=0.,z1=None,w=None,near=None,trim=False,tol=.025):
    p=PR[name]; w=w or p['w']; z1=p['h'] if z1 is None else z1
    for sd in sides:
        A=spots(i,sd,w,z0,z1,zlo,zhi,tol,trim)
        if near is not None and len(A): A=A[(np.abs(A[:,0]-near)>.62)&(np.abs(A[:,0]-near)<1.5)]
        if not len(A): continue
        for _ in range(4):
            s,z,d=A[int(rg.random()*len(A))]; T=taken.setdefault((h,sd),[])
            if any(abs(s-a)<(w+b)/2+.08 and z+z0<d_ and z+z1>c for a,b,c,d_ in T): continue
            T.append((s,w,z+z0,z+z1)); f,yaw=side_frame(h,i,sd); u,v=f(s,d); x,y=world(h,u,v); ROWS.append((name,x,y,HZ[h]+z*HSZ[h],yaw,h,0,p['d'])); return (sd,s,z,d)
    return None
gtaken={}
def ground(h,i,name,sides,gap=.03,s=None,turn=0.,tries=4):
    """thing on the ground beside side sd, just clear of the model"""
    p=PR[name]; w,dp=p['w'],p['d']
    for _ in range(tries):
        sd=sides[int(rg.random()*len(sides))]; s0,D,Mm,half=RA[i][sd]; sc=abs(HSX[h]) if sd%2==0 else abs(HSY[h]); so=abs(HSY[h]) if sd%2==0 else abs(HSX[h])
        wa=w/sc
        s_=rg.uniform(-half+wa/2,half-wa/2) if s is None and wa<2*half else (s if s is not None else 0.)
        if sd==0:
            D0=doorway(i)
            dd=META[str(i)]['door']
            if dd and abs(s_-dd[0])<wa/2+.65/sc: continue
        e=extent(i,sd)[max(int((s_-wa/2-s0)/RS),0):int((s_+wa/2-s0)/RS)+2]; e=float(e.max()) if len(e) and e.max()>-90 else (ab[i,1] if sd%2==0 else ab[i,0])/2
        d=e+(dp/2+gap)/so; f,yaw=side_frame(h,i,sd); u,v=f(s_,d); x,y=world(h,u,v); r=max(w,dp)/2; G_=gtaken.setdefault(h,[])
        if any((x-a)**2+(y-b)**2<(min(r,c)+max(r,c)*.75+.05)**2 for a,b,c in G_): continue
        G_.append((x,y,r)); ROWS.append((name,x,y,np.nan,yaw+turn,h,1,r)); return True
    return False
def shop_front(h,i):
    lamps=META[str(i)]['lamps']
    if not lamps: return
    zp=lamps[0][2]-2.4; Yf=lamps[0][1]+.5; s0,D,Mm,half=RA[i][0]; sx,sy,sz=HSX[h],HSY[h],HSZ[h]
    def floor(name,u,v,turn=0.):
        x,y=world(h,u*sx,v*sy); ROWS.append((name,x,y,HZ[h]+zp*sz,HYAW[h]+turn,h,2,max(PR[name]['w'],PR[name]['d'])/2))
    X0=min(l[0] for l in lamps); bw=(lamps[1][0]-lamps[0][0]) if len(lamps)>1 else 2*(-X0 if X0<0 else 1.6); bw=abs(bw) or 3.
    for l in lamps:
        u=l[0]; j=int((u-s0)/RS); r=int((zp+1.6-Z0_)/RS)
        if not 0<=j<D.shape[1]: continue
        shut=Mm[r,j]==SHUT; bay=max(bw*abs(sx)-.35,1.2); wx=lambda q:u+q*bay/abs(sx)
        if not shut:
            if rg.random()<.55: x,y=world(h,wx(rg.choice([-.2,.2]))*sx,(Yf-.09)*sy); ROWS.append(('Snacks',x,y,HZ[h]+(zp+1.52)*sz,HYAW[h],h,2,.5))
            side=1 if rg.random()<.5 else -1; q=rg.random()
            if rg.random()<.62: floor(('Crates','Sacks','Fridge','Crates')[int(q*4)],wx(side*.33),Yf-.42,rg.uniform(-.1,.1))
            if rg.random()<.38: floor(('Sacks','Stool','Crates','Broom','Fridge')[int(rg.random()*5)],wx(-side*.34),Yf-.4,rg.uniform(-.15,.15))
            if rg.random()<.3: floor('Stool',wx(rg.uniform(-.08,.08)),Yf-.5,rg.uniform(-.4,.4))
        elif rg.random()<.18: floor('Broom' if rg.random()<.5 else 'Stool',wx(rg.uniform(-.3,.3)),Yf-.3)
        if rg.random()<.16:
            z=zp+2.0; reg=Mm[int((z+.1-Z0_)/RS):int((z+.5-Z0_)/RS),max(j-18,0):j+18]; dep=D[int((zp+1.9-Z0_)/RS):int((zp+2.6-Z0_)/RS),max(j-18,0):j+18]
            if dep.size and dep.max()<-Yf+.3: x,y=world(h,u*sx,Yf*sy); ROWS.append(('Awning',x,y,HZ[h]+z*sz,HYAW[h],h,2,.9))
        if rg.random()<.2:
            x,y=world(h,wx(rg.uniform(-.35,.35))*sx,(Yf-float(np.clip(ab[i,1]*.12,.7,1.5))-.65)*sy); ROWS.append(('Board',x,y,np.nan,HYAW[h]+rg.uniform(-.3,.3),h,1,.35))
ALL=(1,2,3); order=lambda *a:[a[k] for k in rg.permutation(len(a))]
for h in range(nH):
    i=HA[h]; kd=HK[h]; R_=rg.random(40)/.82; alt=rg.random()<.5
    home=kd in('tile','flat','villa','flats','inst'); shop=kd in('shop','office')
    if kd in('church','temple','mosque','factory'):
        if R_[0]<.5: wallthing(h,i,'WallLamp',(0,),2.1,2.8)
        if R_[1]<.5: ground(h,i,'Dustbin',order(0,1,3))
        if R_[2]<.3: ground(h,i,'Tap',order(1,2,3))
        continue
    if kd=='shed':
        if R_[0]<.14: wallthing(h,i,'MeterBox',order(0,1,3),1.1,1.5,-.55,1.2,.36,trim=True)
        if R_[1]<.12: wallthing(h,i,'WallLamp',(0,),1.8,2.1)
        for j,(nm,p,sides) in enumerate((('Bucket',.12,(0,1,3)),('Laterite',.07,(1,2,3)),('TileStack',.06,(1,2,3)),('SandHeap',.035,(1,2,3)),('Broom',.09,(0,1,3)),('GasPair',.02,(2,3)),('Bicycle',.05,(1,3)),('Tap',.04,(1,3)))):
            if R_[10+j]<p: ground(h,i,nm,order(*sides),gap=.3 if nm in('SandHeap','Laterite','TileStack') else .03)
        continue
    if shop:
        shop_front(h,i)
        if R_[0]<.3: wallthing(h,i,'ACUnit',order(1,3),1.9,5.8,-.1,.7,1.0)
        if R_[1]<.45: wallthing(h,i,'MeterBox',order(1,3),1.2,1.55,-.55,1.2,.36,trim=True)
        if R_[2]<.2: wallthing(h,i,'Exhaust',order(1,2,3),2.0,2.6)
        if R_[3]<.14: wallthing(h,i,'Dish',order(1,2,3),2.6,7.)
        if R_[4]<.35: PIPES=(1,3,2)
        else: PIPES=()
        if R_[5]<.08: ground(h,i,'GasPair',order(2,3))
        if R_[6]<.1: ground(h,i,'Dustbin',order(1,3))
    else:
        PIPES=(1,3,2,0) if R_[4]<(.22 if kd=='tile' else .42) else ()
    # rain pipes: at a corner, one piece per floor
    if PIPES:
        cnt=0
        for sd in order(*PIPES):
            s0,D,Mm,half=RA[i][sd]; got=None
            for end in order(1,-1):
                for inset in(.18,.3,.5,.8):
                    s=end*(half-.55*(not shop)*0-inset); j=int((s-s0)/RS)
                    if not 1<=j<D.shape[1]-2: continue
                    col=D[:,j-1:j+2]; cm=Mm[:,j-1:j+2]; a=int((.35-Z0_)/RS); b=int((2.9-Z0_)/RS); w_=np.isin(cm[a:b],WALL)|(cm[a:b]==TRIM)|(cm[a:b]==PLINTH); d0=float(np.median(col[a:b]))
                    if w_.mean()>.97 and np.ptp(col[a:b])<.09:
                        n=1
                        while n<min(HNF[h],4):
                            a2=int((3.0*n+.35-Z0_)/RS); b2=int((3.0*n+2.6-Z0_)/RS)
                            if b2>=ZN or not (np.isin(Mm[a2:b2,j],WALL+[TRIM]).mean()>.95 and abs(float(np.median(D[a2:b2,j]))-d0)<.04): break
                            n+=1
                        got=(s,d0,n); break
                if got: break
            if got:
                s,d0,n=got; f,yaw=side_frame(h,i,sd); u,v=f(s,d0); x,y=world(h,u,v); taken.setdefault((h,sd),[]).append((s,.25,0,3.*n+.3))
                ROWS.append(('RainShoe',x,y,HZ[h],yaw,h,0,.2))
                for q in range(n): ROWS.append(('RainPipe',x,y,HZ[h]+(.3+3.0*q)*HSZ[h],yaw,h,0,.2))
                cnt+=1
                if cnt>=1+(R_[7]<.3): break
    if not home: continue
    D0=doorway(i); upper=HNF[h]>1
    if D0 and R_[0]<.55:
        u,zf,dd=D0; x,y=world(h,u*HSX[h],-(dd+.34/abs(HSY[h]))*HSY[h]); ROWS.append(('Slippers',x,y,HZ[h]+zf*HSZ[h]+.004,HYAW[h]+rg.uniform(-.06,.06),h,2,.3))
    if R_[1]<.46: wallthing(h,i,'WallLamp',(0,),1.95,2.5,near=D0[0] if D0 else None) or wallthing(h,i,'WallLamp',order(0,1,3),1.95,2.5)
    if R_[2]<.55: wallthing(h,i,'MeterBox',order(0,1,3),1.15,1.6,-.55,1.2,.36,trim=True)
    if R_[3]<(.27 if kd in('flat','villa','flats') else .07): wallthing(h,i,'ACUnit',order(1,3,0,2),4.0 if upper and rg.random()<.5 else 1.9,5.8 if upper else 2.6,-.1,.7,1.0) or wallthing(h,i,'ACUnit',order(1,2,3),1.8,2.7,-.1,.7,1.0)
    if R_[5]<.2: wallthing(h,i,'Dish',order(1,2,3,0),2.2,6.5)
    if R_[6]<.15: wallthing(h,i,'Exhaust',order(2,1,3),1.8,2.6)
    for j,(nm,p) in enumerate((('PotCroton',.24),('PotTulsi',.2),('PotAloe',.17),('PotCroton',.1))):
        if R_[8+j]<p: ground(h,i,nm,(0,0,0,1,3) if nm!='PotTulsi' else (0,),gap=.05 if nm!='PotTulsi' else .7)
    for j,(nm,p,sides,gap) in enumerate((('Chair',.14,(0,0,1,3),.05),('Bucket',.27,(1,2,3),.03),('Tap',.18,(1,2,3),.01),('Dustbin',.12,(0,1,3),.05),('GasPair',.085,(2,3,1),.02),('SandHeap',.032,(1,2,3,0),.35),('Laterite',.028,(1,2,3),.2),('TileStack',.032,(1,2,3),.12),('Bicycle',.065,(0,1,3),.08),('Broom',.09,(1,2,3),.0))):
        if R_[14+j]<p: ground(h,i,nm,order(*sides),gap=gap)
    if R_[30]<.3: ground(h,i,'ClothesA' if alt else 'ClothesB',order(1,2,3),gap=.55)
say('asked for',len(ROWS))
# ================================================================ checks: roads, other houses, compound walls, ground
names=list(PR); NM=np.array([names.index(r[0]) for r in ROWS]); X=np.array([r[1] for r in ROWS]); Y=np.array([r[2] for r in ROWS]); Zp=np.array([r[3] for r in ROWS]); YW=np.array([r[4] for r in ROWS]); HI=np.array([r[5] for r in ROWS]); KD=np.array([r[6] for r in ROWS]); RR=np.array([r[7] for r in ROWS]); n=len(ROWS)
def sample_pts(X,Y,YW,NM,KD):
    """five points of each thing's footprint: middle and the ends"""
    w=np.array([PR[k]['w'] for k in names])[NM]/2; d=np.array([PR[k]['d'] for k in names])[NM]/2; wall=np.array([PR[k]['wall'] for k in names])[NM]
    c,s=np.cos(YW),np.sin(YW); U=np.stack([0*w,-w,w,-w,w],1); V=np.stack([0*d,-d,-d,d,d],1); V=np.where(wall[:,None],np.stack([-2*d,-2*d,-2*d,-.08+0*d,-.08+0*d],1),V)
    return X[:,None]+U*c[:,None]-V*s[:,None], Y[:,None]+U*s[:,None]+V*c[:,None]
PX,PY=sample_pts(X,Y,YW,NM,KD)
def in_house(PX,PY,own,margin=0.):
    T=cKDTree(np.stack([HX,HY],1)); R=np.hypot(HW_,HD_)/2; q=np.stack([PX.ravel(),PY.ravel()],1); _,J=T.query(q,k=12,workers=-1,distance_upper_bound=60.); J=np.where(J<nH,J,0); du=q[:,0,None]-HX[J]; dv=q[:,1,None]-HY[J]; u=du*HC[J]+dv*HS[J]; v=-du*HS[J]+dv*HC[J]
    return ((np.abs(u)<HW_[J]/2+margin)&(np.abs(v)<HD_[J]/2+margin)&(J!=np.repeat(own,PX.shape[1])[:,None])).any(1).reshape(PX.shape)
bad_house=in_house(PX,PY,HI).any(1)
from roadfield import Roads; RD=Roads(); RL=Roads(rails=True)
def road_de(px,py,R_=RD):
    o=np.empty(px.size); a=px.ravel(); b=py.ravel()
    for k in range(0,len(a),400000): o[k:k+400000]=R_.near(a[k:k+400000],b[k:k+400000],10,14.)[4].min(1)
    return o.reshape(px.shape)
DE=road_de(PX,PY).min(1); wallm=np.array([PR[k]['wall'] for k in names])[NM]
bad_road=np.where(wallm|(KD==2),DE<.3,DE<.32); bad_road|=road_de(X,Y,RL)<.5; say('roads checked')
WP=np.load(OUT+'wall_pieces.npz'); wpx,wpy,wqx,wqy=WP['px'],WP['py'],WP['qx'],WP['qy']; t=np.linspace(0,1,9); WT=cKDTree(np.stack([(wpx[:,None]+(wqx-wpx)[:,None]*t).ravel(),(wpy[:,None]+(wqy-wpy)[:,None]*t).ravel()],1).astype(np.float32),balanced_tree=False,compact_nodes=False)
dW=WT.query(np.stack([PX.ravel(),PY.ravel()],1),workers=-1,distance_upper_bound=3.)[0].reshape(PX.shape).min(1); dW0=WT.query(np.stack([X,Y],1),workers=-1,distance_upper_bound=3.)[0]
thin=np.array([min(PR[k]['w'],PR[k]['d']) for k in names])[NM]/2
bad_cw=(KD==1)&((dW<.13)|(dW0<thin+.12)); say('compound walls checked')
CM=np.load(OUT+'compound.npy',mmap_mode='r'); WET=np.unpackbits(np.load(OUT+'wetmask.npy'),count=N*N).reshape(N,N).astype(bool); Z=np.load(OUT+'ground.npy')
gi=((E-Y)/ST).round().astype(int).clip(0,N-1); gj=((X+E)/ST).round().astype(int).clip(0,N-1); gz=map_coordinates(Z,[(E-Y)/ST,(X+E)/ST],order=1,mode='nearest',prefilter=False)
bad_g=((KD==1)&((np.abs(gz-HZ[HI])>1.1)|WET[gi,gj]))|np.asarray(CM[gi,gj])
keep=~(bad_house|bad_road|bad_cw|bad_g)
# a rain shoe and its pipes live and die together
pk=np.flatnonzero((NM==names.index('RainShoe'))|(NM==names.index('RainPipe'))); key=np.round(np.stack([X[pk],Y[pk]],1)*100).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); deadg=np.zeros(inv.max()+1,bool); np.logical_or.at(deadg,inv,~keep[pk]); keep[pk]=~deadg[inv]
say('dropped: in another house',bad_house.sum(),'on a road',(bad_road&~bad_house).sum(),'in a compound wall',bad_cw.sum(),'ground',bad_g.sum())
Zp=np.where(np.isnan(Zp),gz-.008,Zp)
# ================================================================ the fruit stalls
ST_rows=[]
for k in range(6):
    A=np.fromfile(OUT+f'inst/stall_{k}.bin','<f4').reshape(-1,10).astype(float); g=np.random.default_rng(200+k); w,d=g.uniform(1.6,2.4),g.uniform(.9,1.2)
    for a in A:
        sx,sy,sz=a[0]/100,-a[1]/100,a[2]/100; yaw=-2*math.atan2(a[5],a[6]); c,s=math.cos(yaw),math.sin(yaw)
        def add(nm,u,v,z=0.,turn=0.): ST_rows.append((nm,sx+u*c-v*s,sy+u*s+v*c,sz+z,yaw+turn))
        add('BaseStone',0,.1); add('Scale',w/2+.3,0,.42,rg.uniform(-.2,.2)); su=rg.uniform(-.5,.5); sv=d/2+.34; add('Stool',su,sv,0,rg.uniform(-.4,.4)); add('CashTin',su,sv,.45,rg.uniform(-.5,.5))
        add('FruitCrate',-w/2-.34,-.12,0,rg.uniform(-.15,.15))
        if rg.random()<.75: add('FruitCrate',-w/2-.33,-.12,.25,rg.uniform(-.2,.2))
        if rg.random()<.6: add('FruitCrate',-w/2-.36,.34,0,rg.uniform(-.25,.25))
        if rg.random()<.45: add('Sacks',w/2+.45,d/2+.1,0,rg.uniform(-.5,.5))
# ================================================================ save
L=[]
for k,nm in enumerate(names):
    j=np.flatnonzero((NM==k)&keep); S=[r for r in ST_rows if r[0]==nm]
    x=np.concatenate([X[j],[r[1] for r in S]]); y=np.concatenate([Y[j],[r[2] for r in S]]); z=np.concatenate([Zp[j],[r[3] for r in S]]); yw=np.concatenate([YW[j],[r[4] for r in S]])
    if not len(x): continue
    p=PR[nm]; L.append(save('dt_'+nm,'Details/SM_D_'+nm,x,y,z,quat(yw),1.,coll=p['coll'],shadow=p['shadow'],far=p['far'],df=0))
json.dump(L,open(OUT+'inst/pending_Details.json','w'),indent=0)
tot=sum(q['n'] for q in L); say('copies',tot,'of which at stalls',len(ST_rows),{q['file'][3:]:q['n'] for q in L})
# ---------------- numbers on what was kept
k=keep
ih=in_house(PX[k],PY[k],HI[k],-.02).any(1).sum(); rd=(DE[k]<.3).sum()
# wall things over a window or door of their own house: the wall test above is by construction; re-test a sample against the depth pictures
say('CHECK kept things reaching into another house:',ih,' within 0.3 m of a road edge:',rd)
np.savez(sys.argv[1]+'/../details_rows.npz',nm=NM[k],x=X[k],y=Y[k],z=Zp[k],yaw=YW[k],h=HI[k],kind=KD[k],names=np.array(names))
np.save(sys.argv[1]+'/../details_houses.npy',H)
# wall things against glass, grills, doors and shutters of their own house (independent of the depth pictures)
OPEN=['H_Glass','H_Grill','H_Shutter','H_Dark','H_Goods']; TR={}
for f in range((len(AR)+35)//36):
    for nm_,prs in glb_load(OUT+f'glb/house_{f:02d}.glb').items():
        q=[np.stack([P[:,0],-P[:,2],P[:,1]],1)[F] for mat,P,F in prs if mat in OPEN]; TR[int(nm_[5:])]=np.concatenate(q) if q else np.zeros((0,3,3))
WJ=np.flatnonzero(keep&(KD==0)&~np.isin(NM,[names.index('RainPipe'),names.index('RainShoe')])); WJ=rg.choice(WJ,min(8000,len(WJ)),replace=False); hit=0; BY=collections.Counter()
for j in WJ:
    h=HI[j]; i=HA[h]; du,dv=X[j]-HX[h],Y[j]-HY[h]; u=(du*HC[h]+dv*HS[h])/HSX[h]; v=(-du*HS[h]+dv*HC[h])/HSY[h]; a_=YW[j]-HYAW[h]-PI/2; nx=round(math.cos(a_))*math.copysign(1,HSX[h]); ny=round(math.sin(a_))*math.copysign(1,HSY[h]); p=PR[names[NM[j]]]
    q=TR[i]
    if not len(q): continue
    s=q[:,:,0]*-ny+q[:,:,1]*nx; o=q[:,:,0]*nx+q[:,:,1]*ny; s_=u*-ny+v*nx; o_=u*nx+v*ny; z=(Zp[j]-HZ[h])/HSZ[h]; hw=p['w']/2/abs(HSX[h] if ny else HSY[h]); zl=z+(p['lo'][2] if names[NM[j]] not in('MeterBox',) else 0); zh=z+(p['hi'][2] if names[NM[j]]!='MeterBox' else .4)
    if names[NM[j]]=='ACUnit': zl=z+.05
    if names[NM[j]]=='Dish': zl=z
    m_=(s.max(1)>s_-hw)&(s.min(1)<s_+hw)&(q[:,:,2].max(1)>zl+.01)&(q[:,:,2].min(1)<zh-.01)&(o.max(1)>o_-.12)&(o.min(1)<o_+.12)
    if m_.any(): hit+=1; BY[names[NM[j]]]+=1
say('CHECK wall things over a window, door or grill:',hit,'of',len(WJ),'sampled',dict(BY))
say('done')
