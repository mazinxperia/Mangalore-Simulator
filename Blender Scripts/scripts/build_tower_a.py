"""NorthernSky City, Tower A.  Run:  blender -b --factory-startup -P scripts/build_tower_a.py
Local frame: X = long axis (true bearing 130), Y = bearing 40, Z = 0 at podium deck. Metres."""
import bpy, sys, os, math, json, random
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
from lib import *
random.seed(7); R=random.random
ROOT=os.path.dirname(HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
FH=3.05; NF=29; HX,HY=20.6,17.4; CX,CY=12.05,11.55; ROOF=NF*FH; PAR=1.2
OB,OT=.10,FH-.50            # facade opening: bottom / top above floor level
# ------------------------------------------------------------ materials
W=paint('White Paint',srgb(236,233,226),srgb(120,114,104),.42)
paint('Red Paint',srgb(146,44,38),srgb(78,24,22),.35,bumps=.18)
paint('Balcony White',srgb(233,229,221),srgb(170,162,150),.22,bumps=.12,streak=.6)
paint('Olive Paint',srgb(112,118,100),srgb(62,64,56),.45)
paint('Soffit',srgb(214,205,188),srgb(120,112,98),.25,bumps=.1,bevel=False)
plain('Room Wall',srgb(226,219,205),.85); plain('Room Tile',srgb(214,206,192),.18); plain('Deck Tile',srgb(150,140,126),.5,bump=.1,var=.15)
plain('Frame White',srgb(232,232,230),.32); plain('Metal Cap',srgb(120,124,126),.28,1); plain('Dark Metal',srgb(46,54,60),.45,.4); plain('Steel',srgb(190,192,194),.25,1)
plain('Louvre',srgb(206,205,198),.42,.25); plain('Shaft Dark',srgb(24,24,26),.9); plain('Core',srgb(120,118,112),.9)
plain('Screen White',srgb(240,238,232),.45); plain('AC White',srgb(226,226,222),.42); plain('AC Dark',srgb(30,31,33),.5); plain('Roof Tile',srgb(150,152,150),.6,bump=.12,var=.12)
plain('Wood',srgb(112,66,40),.5,var=.2); plain('Terracotta',srgb(168,88,56),.75,var=.15); plain('Pot White',srgb(214,212,206),.5); plain('Soil',srgb(70,48,34),.95,bump=.4)
plain('Sofa',srgb(92,96,108),.9); plain('Bed Linen',srgb(216,210,200),.9); plain('Screen Black',srgb(8,8,10),.12); plain('Canopy Sheet',srgb(196,172,122),.6,var=.1); plain('Solar',srgb(14,20,42),.12,.3)
plain('Shop Green',srgb(20,132,62),.4); plain('Granite',srgb(58,56,56),.2,var=.2); plain('Sign Blue',srgb(38,72,168),.35); plain('Plastic Blue',srgb(32,92,168),.5)
glass('Rail Glass',srgb(196,224,220),milky=.13,milk=(.70,.86,.84,1),boost=1.15)
glass('Window Glass',srgb(196,208,208),boost=1.6); glass('Frosted Glass',srgb(180,204,200),milky=.72,milk=(.74,.88,.85,1),boost=1.0,rough=.12)
leaf('Leaf Dark',srgb(38,74,26),srgb(84,118,42)); leaf('Leaf Light',srgb(82,124,40),srgb(150,168,66)); leaf('Flower Pink',srgb(196,40,96),srgb(222,96,140)); plain('Bark',srgb(96,82,66),.9,bump=.4)
cloth('Curtain',[srgb(*c) for c in((226,216,196),(206,190,164),(178,152,120),(232,228,220),(150,120,96),(196,176,160),(120,60,52),(128,138,150),(214,200,170),(236,232,226))],.45)
cloth('Laundry',[srgb(*c) for c in((196,42,44),(236,236,232),(38,80,150),(222,178,52),(60,130,96),(220,120,150),(70,70,80),(232,140,60),(140,190,214),(110,50,120))],.25)
light('Lamp Warm',(1,.62,.30,1),15,'window_lights'); light('Lamp Neutral',(1,.80,.58,1),15,'window_lights'); light('Lamp Cool',(.82,.92,1,1),14,'window_lights'); light('Lamp TV',(.45,.65,1,1),5,'window_lights')
light('Stair Lamp',(1,.86,.62,1),16,'stair_lights'); light('LED Line',(1,.78,.48,1),15,'facade_lights',base=srgb(230,228,222)); light('Lobby Lamp',(1,.76,.48,1),16,'lobby_lights'); light('Balcony Lamp',(1,.74,.44,1),10,'window_lights'); light('Sign Light',(.80,.88,1,1),4,'facade_lights',base=srgb(30,66,170))
# ------------------------------------------------------------ frames
L=math.hypot(HX-CX,HY-CY)
def ch(sx,sy):
    p0=(sx*CX,sy*HY); S=(sx*(HX-CX)/L,-sy*(HY-CY)/L); D=(-sx*(HY-CY)/L,-sy*(HX-CX)/L); return (p0,S,D)
FACES={'NE':((0,HY),(1,0),(0,-1)),'SW':((0,-HY),(1,0),(0,1)),'SE':((HX,0),(0,1),(-1,0)),'NW':((-HX,0),(0,1),(1,0))}
CORN={'N':ch(-1,1),'E':ch(1,1),'S':ch(1,-1),'W':ch(-1,-1)}
VX,VY=CX,12.27             # inner corner of the red voids
# -------- bays: (name,s0,s1,depth,kind,hole)
BAY2=[('liv',1.75,4.85,1.8,'door',(1.98,4.62,OB,2.36)),('win',5.05,8.0,1.0,'win',(6.35,7.75,.98,2.34)),('mas',8.2,11.1,1.2,'door',(8.4,10.9,OB,2.36))]
BAY3=[('liv',.10,3.4,1.8,'door',(.35,3.15,OB,2.36)),('win',3.6,6.75,1.2,'win',(4.95,6.45,.88,2.34)),('toi',6.95,8.4,1.2,'vent',(7.35,7.98,1.55,2.32)),('mas',8.6,11.08,1.5,'door',(8.75,10.93,OB,2.36))]
def slider(b,a0,a1,z0,z1,d,n):
    """aluminium sliding door / window with n panels"""
    f='Frame White'; t=.055
    b.box(a0,a1,d-.02,d+.10,z0,z0+t,f); b.box(a0,a1,d-.02,d+.10,z1-t,z1,f); b.box(a0,a0+t,d-.02,d+.10,z0,z1,f); b.box(a1-t,a1,d-.02,d+.10,z0,z1,f)
    w=(a1-a0-2*t)/n
    for i in range(n):
        x0=a0+t+i*w-(.02 if i else 0); x1=a0+t+(i+1)*w+(.02 if i<n-1 else 0); y=d+(.012 if i%2 else .055); s=.045
        b.box(x0,x0+s,y,y+.035,z0+t,z1-t,f); b.box(x1-s,x1,y,y+.035,z0+t,z1-t,f); b.box(x0+s,x1-s,y,y+.035,z0+t,z0+t+s,f); b.box(x0+s,x1-s,y,y+.035,z1-t-s,z1-t,f)
        b.poly([(x0+s,y+.018,z0+t+s),(x1-s,y+.018,z0+t+s),(x1-s,y+.018,z1-t-s),(x0+s,y+.018,z1-t-s)],'Window Glass')
def rail(b,s0,s1,joints,d=.05):
    z0,z1=OB+.05,1.20; b.box(s0,s1,d-.03,d+.03,OB,z0,'Metal Cap'); b.box(s0,s1,d-.025,d+.025,z1,z1+.035,'Metal Cap')
    c=[s0]+[j for j in joints if s0<j<s1]+[s1]
    for a,e in zip(c,c[1:]):
        n=max(1,round((e-a)/1.55)); w=(e-a)/n
        for i in range(n): b.poly([(a+i*w+.006,d,z0),(a+(i+1)*w-.006,d,z0),(a+(i+1)*w-.006,d,z1),(a+i*w+.006,d,z1)],'Rail Glass')
SHELL=True; SHOWF=globals().get('SHOWF',-1)
def bay_half(b,bays,end,first,typical=True):
    for k,(nm,s0,s1,dp,kind,ho) in enumerate(bays):
        rd={'liv':7.0,'win':4.7,'mas':5.0,'toi':3.0}[nm]
        b.wall(s0,s1,dp,dp+.14,0,FH-.15,ho,'Balcony White')                       # back wall
        slider(b,*ho,dp+.02,3 if kind=='door' else 2)
        if kind=='win': b.box(ho[0]-.08,ho[1]+.08,dp-.07,dp,ho[2]-.06,ho[2],'Balcony White')
        b.box(s0,s1,.2,dp,-.02,.02,'Deck Tile')                                  # balcony floor
        # room shell (faces looking inward)
        z1=FH-.15; y0=dp+.14
        if not SHELL: continue
        b.poly([(s0,rd,0),(s1,rd,0),(s1,rd,z1),(s0,rd,z1)],'Room Wall'); b.poly([(s0,y0,0),(s0,rd,0),(s0,rd,z1),(s0,y0,z1)],'Room Wall'); b.poly([(s1,rd,0),(s1,y0,0),(s1,y0,z1),(s1,rd,z1)],'Room Wall')
        b.poly([(s0,y0,.012),(s1,y0,.012),(s1,rd,.012),(s0,rd,.012)],'Room Tile')
def face2(b,mir):   # 2 BHK half: stair fin, living, window bay, master, pier
    W='White Paint'
    b.box(1.15,1.75,-.10,1.8,-.5,OT,W); b.box(1.5,1.75,1.8,7 if SHELL else 5.2,0,FH-.15,W)
    b.box(1.75,CX,0,.2,-.5,OB,W)                                                # floor band
    for a,e,dd in((4.85,5.05,1.8),(8.0,8.2,1.2)): b.box(a,e,.07,dd,OB,FH-.15,'Balcony White')
    b.box(7.62,8.0,.55,1.0,0,FH-.15,'Balcony White')
    b.box(11.1,CX,-.05,1.35,-.5,OT,W); b.box(11.0,11.1,.0,.12,-.5,OT,W)
    rail(b,1.75,11.02,[4.95,8.1]); bay_half(b,BAY2,11.1,1.75)
def face3(b,mir):   # 3 BHK half: living, bedroom window, toilet, master, pier
    W='White Paint'
    b.box(0,.10,-.04,1.8,-.5,OT,W); b.box(.10,CY,0,.2,-.5,OB,W)
    for a,e,dd in((3.4,3.6,1.8),(6.75,6.95,1.2),(8.4,8.6,1.5)): b.box(a,e,.07,dd,OB,FH-.15,'Balcony White')
    B_='Balcony White'; b.box(3.6,4.0,.6,1.2,0,FH-.15,B_); b.box(6.3,6.75,.75,1.2,0,FH-.15,B_); b.box(6.95,7.3,.6,1.2,0,FH-.15,B_)
    b.box(11.08,CY,-.05,1.65,-.5,OT,W)
    rail(b,.10,11.08,[3.5,6.85,8.5]); bay_half(b,BAY3,11.08,.1)
def octa(i=0,void=True):
    o=[]
    for sx,sy in((1,-1),(1,1),(-1,1),(-1,-1)):
        q=[(sx*(HX-i),sy*(CY-.0)),(sx*19.45,sy*VY),(sx*VX,sy*VY),(sx*VX,sy*(HY-i))] if void else [(sx*(HX-i),sy*(CY-.1)),(sx*(CX-.1),sy*(HY-i))]
        if sx*sy<0:q.reverse()
        o+=q
    return o
def redwin(b,a0,a1,z0,z1,door=False):
    """projecting white window box on the red wall, frame: x along wall, y into wall"""
    W='Frame White'; p=.28
    b.box(a0-.16,a0,-p,.14,z0-.16,z1+.16,W); b.box(a1,a1+.16,-p,.14,z0-.16,z1+.16,W); b.box(a0,a1,-p,.14,z1,z1+.16,W); b.box(a0,a1,-p,.14,z0-.16,z0,W)
    slider(b,a0,a1,z0,z1,.02,2); SHELL and b.poly([(a0,.55,z0),(a1,.55,z0),(a1,.55,z1),(a0,.55,z1)],'Room Wall')
def void_walls(b,sx,sy,H=FH):
    # long wall (y=VY) then short wall (x=VX); outside of wall faces the void
    b.frame((sx*VX,sy*VY),(sx,0),(0,-sy)); w=19.45-VX
    ws=[(1.85,3.05,.95,2.3),(3.45,4.65,.95,2.3)]; x=0
    for q in ws: b.wall(x,(q[1]+3.45)/2 if q is ws[0] else w,0,.14,0,H,q,'Red Paint'); x=(q[1]+3.45)/2; redwin(b,*q)
    b.frame((sx*VX,sy*VY),(0,sy),(-sx,0)); q=(1.4,2.6,.95,2.3); b.wall(0,HY-VY-.1,0,.14,0,H,q,'Red Paint'); redwin(b,*q)
def stairs(b,z=0):
    W='Soffit'
    b.box(-1.5,1.5,.55,1.9,FH/2-.15,FH/2,W); n=9; rz=FH/2/n; tr=2.3/n
    for i in range(n):
        b.box(-1.45,-.08,1.9+(n-1-i)*tr,1.9+(n-i)*tr,max(0,(i-1)*rz),(i+1)*rz,W); b.box(.08,1.45,1.9+i*tr,1.9+(i+1)*tr,FH/2+max(0,(i-1)*rz),FH/2+(i+1)*rz,W)
    b.box(-1.5,1.5,4.2,5.4,-.15,0,W); SHELL and b.poly([(-1.5,5.4,0),(1.5,5.4,0),(1.5,5.4,FH),(-1.5,5.4,FH)],'Core')
    for s in(-.08,.05): b.box(s,s+.03,1.9,4.2,FH/2+.9,FH/2+.94,'Steel')
    b.box(-.6,.6,.9,1.0,FH/2-.2,FH/2-.16,'Stair Lamp')
def stairglass(b,z0,z1):
    """curtain wall in front of the stair, repeating per floor, half a floor out of step"""
    d=.34; x=1.15
    for a in(-x,-.025,x-.05): b.box(a,a+.05,d-.05,d+.05,z0,z1,'Frame White')
    k=0; z=z0
    rows=[(.62,'Frosted Glass'),(1.215,'Window Glass'),(1.215,'Window Glass')]
    while z<z1-.05:
        h,m=rows[k%3]; e=min(z+h,z1); b.box(-x,x,d-.05,d+.05,z,z+.05,'Frame White')
        for a,c in((-x+.05,-.025),(.025,x-.05)): b.poly([(a,d,z+.05),(c,d,z+.05),(c,d,e),(a,d,e)],m)
        z=e;k+=1
def typical():
    b=MB(); b.frame((0,0),(1,0),(0,1)); b.prism(octa(.2),-.15,0,'Core',bot='Soffit')
    for f,(O,S,D) in FACES.items():
        for m in(1,-1): b.frame(O,S,D,m); (face2 if f in('NE','SW') else face3)(b,m)
        if f in('NE','SW'): b.frame(O,S,D); stairs(b)
    for sx in(1,-1):
        for sy in(1,-1): void_walls(b,sx,sy)
    return b.mesh('Floor Typical' if SHELL else 'Floor Show Flats')
# ------------------------------------------------------------ honeycomb corners
HEX=json.load(open(os.path.join(HERE,'hex_layouts.json')))
S0,S1=.35,8.55
def clip(a,b):
    (x0,y0),(x1,y1)=a,b; t0,t1=0,1; dx,dy=x1-x0,y1-y0
    for p,q in((-dx,x0),(dx,1-x0),(-dy,y0),(dy,1-y0)):
        if abs(p)<1e-9:
            if q<0:return None
        else:
            r=q/p
            if p<0:t0=max(t0,r)
            else:t1=min(t1,r)
    return None if t0>=t1 else ((x0+t0*dx,y0+t0*dy),(x0+t1*dx,y0+t1*dy))
def polyclip(P):
    for ax,lim,sg in((0,0,1),(0,1,-1),(1,0,1),(1,1,-1)):
        o=[]
        for a,b in zip(P,P[1:]+P[:1]):
            ia,ib=sg*(a[ax]-lim)>=0,sg*(b[ax]-lim)>=0
            if ia:o.append(a)
            if ia!=ib: t=(lim-a[ax])/(b[ax]-a[ax]); o.append(tuple(a[i]+t*(b[i]-a[i]) for i in(0,1)))
        P=o
        if not P:break
    return P
def corner(name,kind,lay=0):
    """one storey of a cut corner.  kind J=screen, G=garden lower floor, H=garden upper floor"""
    b=MB(); O,S,D=CORN[name]; b.frame(O,S,D); W='White Paint'; e=L
    b.box(-.16,.04,.05,.45,-.5,OT,W); b.box(e-.04,e+.16,.05,.3,-.5,OT,W); b.box(0,S0,-.05,.45,-.5,OT,W); b.box(S1,9.25,-.05,.45,-.5,OT,W); b.box(10.05,e,-.05,.3,-.5,OT,W)
    for i in range(27): z=-.5+i*FH/27; b.poly([(9.25,.02,z),(10.05,.02,z),(10.05,.11,z+.075),(9.25,.11,z+.075)],'Louvre'); b.box(9.25,10.05,.0,.02,z-.004,z+.02,'Louvre')
    b.poly([(9.25,.30,-.5),(10.05,.30,-.5),(10.05,.30,OT),(9.25,.30,OT)],'Shaft Dark')
    if kind=='J':
        b.box(S0,S1,0,.25,-.5,OB,W); h=OT-OB; w=S1-S0; q=HEX[lay]; X=lambda u:S0+u*w; Z=lambda v:OT-v*h
        for u0,v0,u1,v1 in q['edges']:
            c=clip((u0,v0),(u1,v1))
            if c: b.bar((X(c[0][0]),Z(c[0][1])),(X(c[1][0]),Z(c[1][1])),.040,.08,.145,'Screen White')
        p,hh=q['pw'],q['hh']; s=p/1.5
        for cx,cy in q['fill']:
            P=polyclip([(cx+s,cy),(cx+s/2,cy+hh/2),(cx-s/2,cy+hh/2),(cx-s,cy),(cx-s/2,cy-hh/2),(cx+s/2,cy-hh/2)])
            if len(P)>2: b.poly([(X(u),.078,Z(v)) for u,v in reversed(P)],'Screen White'); b.poly([(X(u),.147,Z(v)) for u,v in P],'Screen White')
        for a in(S0,S1-.04): b.box(a,a+.04,.08,.145,OB,OT,'Screen White')
        for z in(OB,OT-.04): b.box(S0,S1,.08,.145,z,z+.04,'Screen White')
    elif kind=='G':
        b.box(S0,S1,0,.25,-.5,1.24,W); b.box(S0,S1,-.02,.30,1.24,1.29,W)
        for z in(1.50,1.68): b.box(S0,S1,.12,.15,z,z+.03,'Steel')
        for i in range(8): x=S0+.3+i*(w_:=(S1-S0-.6)/7); b.box(x-.012,x+.012,.12,.15,1.29,1.71,'Steel')
        b.frame((0,0),(1,0),(0,1)); sx,sy=(1 if name in'ES' else -1),(1 if name in'NE' else -1)
        P=[(sx*VX,sy*VY),(sx*19.3,sy*VY),(sx*VX,sy*17.15)]
        if sx*sy<0:P.reverse()
        b.prism(P,-.2,0,'Soffit'); P2=[(sx*(VX+.02),sy*(VY+.02)),(sx*18.7,sy*(VY+.02)),(sx*(VX+.02),sy*16.8)]
        if sx*sy<0:P2.reverse()
        b.poly([(x,y,.72) for x,y in P2],'Soil')
    return b.mesh(f'Corner {name} {kind}{lay if kind=="J" else ""}')
def stack(name):
    if name in'NS': g=['J0','J1','J2','H','G']; seq=(g*6)[:29]; seq[25:]=['J0','J1','J2','J0']
    else: seq=['J2','H','G']+['J0','J1','J2','H','G']*4+['J0','J1','H','G','J0','J1']
    assert len(seq)==29,(name,len(seq)); return seq[::-1]     # index 0 = ground
# ------------------------------------------------------------ scene plumbing
sc=bpy.context.scene; sc.name='1 SUNSET'
def newcol(name,parent,tag='NONE'):
    c=bpy.data.collections.new(name); parent.children.link(c); c.color_tag=tag; return c
city=newcol('NORTHERNSKY CITY',sc.collection); root=newcol('TOWER A',city,'COLOR_01')
cS=newcol('A1 Floors and Balconies',root,'COLOR_05'); cG=newcol('A2 Red Corners and Honeycomb',root,'COLOR_01'); cR=newcol('A3 Roof',root,'COLOR_05'); cSg=newcol('A4 Name Sign',root,'COLOR_05')
cI=newcol('A5 Inside the Rooms',root,'COLOR_03'); cL=newcol('A6 Lights',root,'COLOR_02'); cP=newcol('A7 Balcony Items',root,'COLOR_07'); cN=newcol('A8 Plants',root,'COLOR_04')
SUB={}
def sub(par,name):
    k=(par.name,name)
    if k not in SUB: SUB[k]=newcol(par.name[:2]+' - '+name,par,par.color_tag)
    return SUB[k]
NICE={'Curtain 0':'Curtain','Curtain 1':'Curtain','Curtain 2':'Curtain','Lamp Warm':'Room Light (warm)','Lamp Neutral':'Room Light (soft white)','Lamp Cool':'Room Light (cool white)','TV glow':'TV Light','Balcony lamp':'Balcony Light','Chair Plastic Blue':'Chair (blue plastic)','Chair Wood':'Chair (wood)','Chair Pot White':'Chair (white)'}
SIDE={'NE':'NE side','SW':'SW side','SE':'SE side','NW':'NW side','N':'North corner','E':'East corner','S':'South corner','W':'West corner'}
def route(c,n):
    if c is cI: return sub(c,'Curtains' if n.startswith('Curtain') else 'Furniture')
    if c is cL: return sub(c,'Outside Edge Lights' if 'LED' in n else 'Balcony Lights' if n=='Balcony lamp' else 'Room Lights')
    if c is cP: return sub(c,'AC Units' if n=='AC Unit' else 'Chairs and Tables' if n.startswith(('Chair','Balcony Table')) else 'Laundry')
    if c is cN: return sub(c,'Balcony Pots' if n.startswith('Pot') else PLACE)
    return c
COUNT={}
CTX=''; PLACE='Sky Garden Plants'
E=bpy.data.objects.new('TOWER A - MOVE ME (moves whole tower)',None); E.empty_display_size=6; E.empty_display_type='ARROWS'; E.rotation_euler=(0,0,math.radians(-40)); root.objects.link(E)
def add(me,c,M=None,name=None):
    nm=name
    if not nm:
        base=NICE.get(me.name,me.name); COUNT[(base,CTX)]=COUNT.get((base,CTX),0)+1; nm=f'{base} {COUNT[(base,CTX)]}'+(' - '+CTX if CTX else '')
    o=bpy.data.objects.new(nm,me); o.parent=E
    if M is not None:o.matrix_basis=M
    route(c,me.name).objects.link(o); return o
def at(face,s,d,z,rz=0,mir=1,sc_=(1,1,1)):
    O,S,D=FACES[face] if face in FACES else CORN[face]; S=(S[0]*mir,S[1]*mir)
    M=Matrix(((S[0],D[0],0,O[0]),(S[1],D[1],0,O[1]),(0,0,1,0),(0,0,0,1)))
    return M@Matrix.Translation((s,d,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((*sc_,1))
T=Matrix.Translation
print('>> structure',flush=True)
fl=typical(); SHELL=False; fls=typical() if SHOWF>0 else fl; SHELL=True
for k in range(1,NF): add(fls if k==SHOWF else fl,cS,T((0,0,k*FH)),f'Floor {k:02d}'+(' (real flats inside)' if k==SHOWF else ''))
for n in CORN:
    cache={}
    for k,t in enumerate(stack(n)):
        if t not in cache: cache[t]=corner(n,t[0],int(t[1]) if len(t)>1 else 0)
        add(cache[t],cG,T((0,0,k*FH)),f"{SIDE[n]} - Floor {k:02d} - {'Honeycomb Screen' if t[0]=='J' else 'Sky Garden (lower)' if t=='G' else 'Sky Garden (upper)'}")
exec(open(os.path.join(HERE,'tower_parts.py'),encoding='utf-8').read())
if not globals().get('MASTER'):
    exec(open(os.path.join(HERE,'looks.py'),encoding='utf-8').read())
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'NorthernSky_TowerA.blend'),compress=True)
    print('>> saved; objects',len(bpy.data.objects),'meshes',len(bpy.data.meshes),'unique faces',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
