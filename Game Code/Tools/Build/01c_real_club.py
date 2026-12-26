"""Used by 01_export_shapes.py after 01b_openings.py. The clubhouse inside, rebuilt after the owner's own videos (22 Dec):
hall over two floors between the buildings (lift, stairs up to the pool level, half wall, red corridor with windows), foosball hall with frosted glass,
gym + yoga side by side upstairs, table tennis + squash side by side downstairs, washrooms. Frames: FRO front building, BAK back building, PLN plan metres."""
import bpy,bmesh,math,re,json
from mathutils import Matrix,Vector
from mathutils.geometry import tessellate_polygon
F0,F1,RF=-6.42,-2.95,.5; LT=[]                                                   # LT = real lights for Unreal
for n in('Club Orange','Sign_Clubhouse','Sign_Pool','Club Red Gloss','Club Blue Grey','Club Cream','Club Hall White','Wainscot Dark','Skirting Dark','Stair Charcoal','Yoga Floor','Lift Marble','Column Brown','Gypsum Grid','Wash Tile Cream','Cubicle Grey','Machine Black','Machine Grey','Pad Black','TT Table Blue','Foos Green','Fan Green','Cream Plastic','Extinguisher Red','Cove Glow','Dome White','Track Black','Downlight','Panel Light','Club Glass','Club Frost','Counter Cream','Dumbbell Red',*['Sign_'+q for q in('Gym','Yoga','Squash','TableTennis','Snooker','Ladies','Gents','GymTiming','PULL','PUSH','CCTV','Emblem','Soccer','FireAlarm')]): n in bpy.data.materials or bpy.data.materials.new(n)
class RC(Build):
    def __init__(s): super().__init__(); s.uv={}
    def face(s,M,P,m,uv=None):
        if M.determinant()<0: P=P[::-1]; uv=uv[::-1] if uv else None
        o=len(s.v); s.v+=[tuple(M@Vector(p)) for p in P]
        if uv: s.uv[len(s.f)]=uv
        s.f.append(list(range(o,o+len(P)))); s.m.append(s.mat(m))
    def box(s,M,x0,x1,y0,y1,z0,z1,m):
        p=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6),(3,0,4,7),(1,2,6,5)): s.face(M,[p[i] for i in q],m)
    def wall(s,M,ax,c0,c1,a0,a1,z0,z1,m,holes=()):
        """wall or thin lining along x or y with openings (from,to,bottom,top)"""
        X=sorted({a0,a1,*[min(max(v,a0),a1) for h in holes for v in h[:2]]})
        for p,q in zip(X,X[1:]):
            Z=[(max(z0,h[2]),min(z1,h[3])) for h in holes if h[0]<(p+q)/2<h[1]]; z=z0
            for u,w in sorted(Z)+[(z1,z1)]:
                if u-z>.002: s.box(M,p,q,c0,c1,z,u,m) if ax=='x' else s.box(M,c0,c1,p,q,z,u,m)
                z=max(z,w)
    def tube(s,M,p,q,r,m,n=12,cap=True):
        p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); A=[u*math.cos(2*math.pi*k/n)+v*math.sin(2*math.pi*k/n) for k in range(n)]
        for k in range(n): a,b=A[k]*r,A[(k+1)%n]*r; s.face(M,[p+a,p+b,q+b,q+a],m)
        if cap: s.face(M,[p+a*r for a in A][::-1],m); s.face(M,[q+a*r for a in A],m)
    def cone(s,M,x,y,z0,z1,r0,r1,m,n=24):
        for k in range(n): a,b=2*math.pi*k/n,2*math.pi*(k+1)/n; s.face(M,[(x+r0*math.cos(a),y+r0*math.sin(a),z0),(x+r0*math.cos(b),y+r0*math.sin(b),z0),(x+r1*math.cos(b),y+r1*math.sin(b),z1),(x+r1*math.cos(a),y+r1*math.sin(a),z1)],m)
    def disc(s,M,x,y,z,rx,ry,m,up,n=40): L=[(x+rx*math.cos(2*math.pi*k/n),y+ry*math.sin(2*math.pi*k/n),z) for k in range(n)]; s.face(M,L if up else L[::-1],m)
    def ceiling(s,M,P,z,ovals,m,depth=.24):
        """false ceiling with sunk oval domes and a hidden glow, as in the gym and the yoga room"""
        n=48; H=[[(x+rx*math.cos(2*math.pi*k/n),y+ry*math.sin(2*math.pi*k/n)) for k in range(n)] for x,y,rx,ry in ovals]; Q=[p for l in [P]+H for p in l]
        for t in tessellate_polygon([[Vector((*p,0)) for p in l] for l in [P]+H]):
            q=[Q[i] for i in t]; a=(q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0]); s.face(M,[(*p,z) for p in (q if a<0 else q[::-1])],m)
        for (x,y,rx,ry),L in zip(ovals,H):
            B_=[(x+(p-x)*1.13,y+(q-y)*1.17) for p,q in L]
            for k in range(n):
                a,b,c,d=L[k],L[(k+1)%n],B_[(k+1)%n],B_[k]; s.face(M,[(*b,z),(*a,z),(*a,z+.09),(*b,z+.09)],'Dome White'); s.face(M,[(*a,z+.09),(*d,z+.09),(*c,z+.09),(*b,z+.09)][::-1],'Cove Glow'); s.face(M,[(*c,z+.09),(*d,z+.09),(*d,z+depth),(*c,z+depth)],'Cove Glow')
            s.face(M,[(*p,z+depth-.004) for p in B_][::-1],'Dome White')
    def pic(s,M,o,u,v,w,h,name):
        """flat picture: o = middle, u = to the right, v = up"""
        o,u,v=Vector(o),Vector(u),Vector(v); s.face(M,[o-u*w/2-v*h/2,o+u*w/2-v*h/2,o+u*w/2+v*h/2,o-u*w/2+v*h/2],name,[(0,0),(1,0),(1,1),(0,1)])
    def hexsign(s,M,o,u,n,name,r=.17):
        """black hexagon plate; n = out of the wall"""
        o,u,n=Vector(o),Vector(u),Vector(n); v=Vector((0,0,1)); A=[(math.cos(math.radians(60*k+30)),math.sin(math.radians(60*k+30))) for k in range(6)]; P=[o+n*.016+u*r*a+v*r*b for a,b in A]; s.face(M,P,name,[(.5+a*.47,.5+b*.47) for a,b in A])
        for k in range(6): a,b=P[k],P[(k+1)%6]; s.face(M,[a-n*.016,b-n*.016,b,a],'Track Black')
    def done(s,name,coll):
        o=super().done(name,coll); me=o.data
        if s.uv:
            L=me.uv_layers.new(name='UVMap').data
            for p in me.polygons:
                q=s.uv.get(p.index)
                if q: [setattr(L[l],'uv',c) for l,c in zip(p.loop_indices,q)]
        return o
def fill(M,x,y,z,cd,reach): p=M@Vector((x,y,z)); LT.append(dict(t='point',k='Club Fill',p=[round(p.x*100,1),round(-p.y*100,1),round(p.z*100,1)],d=[0,0,-1],cd=cd,reach=reach,cone=0,col=(255,240,222)))
def light(M,x,y,z,k,cd,reach,cone=70,d=(0,0,-1),col=(255,226,190)): col=tuple(round(c*.4+w*.6) for c,w in zip(col,(255,246,234))); cd=round(cd*2.1,1); p=M@Vector((x,y,z)); e=M.to_3x3()@Vector(d); LT.append(dict(k=k,p=[round(p.x*100,1),round(-p.y*100,1),round(p.z*100,1)],d=[round(e.x,3),round(-e.y,3),round(e.z,3)],cd=cd,reach=reach,cone=cone,col=col))
COL=next(c for c in bpy.data.collections if c.name.startswith('2.8.1')); R1=next(c for c in bpy.data.collections if c.name.startswith('2.8.6')); SQ=BLN-10.2
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.data.name in('Table Tennis Hall','Table Tennis Room','Yoga Room','Gym')]: bpy.data.objects.remove(o)
def spot(b,M,x,y,z,cd=0,reach=520,cone=46,col=(255,224,186),d=(0,0,-1),r=.05):
    b.cone(M,x,y,z-.006,z,r*1.35,r*1.35,'Frame White',16); b.disc(M,x,y,z-.007,r*1.35,r*1.35,'Frame White',False,16); b.disc(M,x,y,z-.009,r,r,'Downlight',False,16); cd and light(M,x,y,z-.05,'Club Real',cd,reach,cone,d,col)
def track(b,M,x,y,z,L,al,cd):
    """black slot in the ceiling with small lamps"""
    h=.075; b.box(M,*((x-L/2,x+L/2,y-h,y+h) if al=='x' else (x-h,x+h,y-L/2,y+L/2)),z-.012,z,'Track Black'); n=max(3,round(L/.3))
    for k in range(n): t=-L/2+(k+.5)*L/n; b.disc(M,*((x+t,y) if al=='x' else (x,y+t)),z-.014,.032,.032,'Downlight',False,12)
    for t in(-L/4,L/4): light(M,*((x+t,y) if al=='x' else (x,y+t)),z-.06,'Club Real',cd,620,62)
def ext(b,M,x,y,z,n):
    """fire extinguisher on a wall"""
    q=Vector((x,y,z))+Vector(n)*.09; b.tube(M,q,q+Vector((0,0,.42)),.062,'Extinguisher Red',16); b.tube(M,q+Vector((0,0,.42)),q+Vector((0,0,.50)),.022,'Track Black'); b.tube(M,q+Vector((0,0,.49)),q+Vector(n)*.10+Vector((0,0,.52)),.010,'Track Black',8); b.tube(M,q+Vector(n)*.05+Vector((0,0,.46)),q+Vector(n)*.09+Vector((0,0,.10)),.011,'Track Black',8); b.box(M,*sorted((q.x-.045,q.x+.045)),*sorted((q.y-.045,q.y+.045)),q.z+.14,q.z+.30,'Frame White') if 0 else None
def ac(b,M,x,y,z,n):
    """split air conditioner on a wall, n = direction into the room (x or y)"""
    n=Vector(n); t=Vector((-n.y,n.x,0)); A=[Vector((x,y,z))+t*a+n*c for a,c in((-.44,0),(.44,0),(.44,.21),(-.44,.21))]; xs=[p.x for p in A]; ys=[p.y for p in A]; b.box(M,min(xs),max(xs),min(ys),max(ys),z,z+.29,'Cream Plastic'); q=[Vector((x,y,z))+t*a+n*c for a,c in((-.40,.212),(.40,.212),(.40,.214),(-.40,.214))]; b.box(M,min(p.x for p in q),max(p.x for p in q),min(p.y for p in q),max(p.y for p in q),z+.03,z+.055,'Skirting Dark')
def gdoor(b,M,hx,hy,w,ang,z0,h=2.3):
    """frameless glass door with a frosted band and long steel handles"""
    D=M@Matrix.Translation((hx,hy,z0))@Matrix.Rotation(math.radians(ang),4,'Z'); b.box(D,0,w,-.006,.006,.01,h,'Club Glass'); b.box(D,0,w,-.008,.008,.88,1.18,'Club Frost'); [b.box(D,a,a+.14,-.02,.02,z,z+.055,'Steel') for a in(0,) for z in(.01,h-.055)]
    for s in(-1,1): b.tube(D,(w-.10,s*.055,.72),(w-.10,s*.055,1.42),.016,'Steel'); [b.tube(D,(w-.10,0,z),(w-.10,s*.055,z),.010,'Steel',8) for z in(.82,1.32)]
    return D
def skirt(b,M,ax,c0,c1,a0,a1,z,holes=(),m='Skirting Dark'): b.wall(M,ax,c0,c1,a0,a1,z,z+.09,m,[(h[0],h[1],z-1,z+1) for h in holes if h[2]<z+.08])
# ================================================================== hall between the two buildings (plan metres)
YF,XW,XE=38.2,-65.2,-48.0; back=lambda x,o=0.: 50.2-.61429*(x+72)-o/.8521                          # o = distance from the back building
cutbox('Courtyard',PLN,XW-.05,-43,30,53,F0-.1,F0+.2); cutbox(FB,FRO,19.9,27.4,3.5,3.85,F0+.0165,F1-.35); cutbox(FB,FRO,19.9,27.4,3.5,3.85,F1+.0165,-.335)
cutbox(FB,FRO,19.33,19.62,.55,3.3,F0+.0165,F0+2.6); cutbox(FB,FRO,19.33,19.62,.55,6.4,F1+.0165,F1+2.75); cutbox(FB,FRO,11.95,13.75,7.93,8.22,F1+.0165,F1+2.35); cutbox(FB,FRO,9.58,9.77,.27,7.93,F1+.0165,RF-.372)
b=RC(); HP=[(XW,YF),(-57.,YF),(-57.,33.8),(XE,33.8),(XE,back(XE)),(XW,back(XW))]; V0,V1,V2=(-62.8,YF),(-62.8,back(-62.8,2.3)),(-57.0,back(-57.,2.3))
b.prism(PLN,HP,F0-.2,F0+.012,'Club Tile Grey'); b.prism(PLN,[(XW,YF),V0,V1,V2,(-57.,33.8),(XE,33.8),(XE,back(XE)),(XW,back(XW))],F1-.30,F1+.003,'Club Tile Grey'); b.prism(PLN,[(XW+.1,YF+.02),(V0[0]-.02,YF+.02),(V1[0]-.02,V1[1]+.02),(V2[0]+.02,V2[1]+.02),(-56.98,33.8),(XE,33.8),(XE,back(XE,.07)),(XW+.1,back(XW+.1,.07))],F1-.345,F1-.302,'Club Hall White')
b.prism(PLN,[(XW-.1,YF-.02),(-57.,YF-.02),(-57.,33.75),(-45.45,33.75),(-45.45,back(-45.45)+.02),(XW-.1,back(XW-.1)+.02)],-.33,-.05,'Clubhouse White')
b.wall(PLN,'y',V0[0]-.03,V0[0]+.03,YF,V1[1],F1-.34,F1+.02,'Club Hall White')
E_=(Vector(V2)-Vector(V1)); L_=E_.length; EM=PLN@Matrix.Translation((*V1,0))@Matrix.Rotation(math.atan2(E_.y,E_.x),4,'Z'); b.box(EM,0,L_,-.03,.03,F1-.34,F1+.02,'Club Hall White'); b.rail(PLN,(V0[0],YF+.1),V1,F1+.01,'Steel',True); b.rail(PLN,V1,(V2[0]-.05,V2[1]+.03),F1+.01,'Steel',True)
# west side: garden door below, red corridor wall with a band of windows above
WL,WH=back(XW),[(41.2,43.0,F0,F0+2.35),(43.7,45.5,F0+.9,F0+2.35),(38.7,40.5,F0+.9,F0+2.35)]; b.wall(PLN,'y',XW-.1,XW+.08,YF-.02,WL+.05,F0-.2,F1-.30,'Clubhouse White',WH); b.wall(PLN,'y',XW+.08,XW+.10,YF,WL,F0+.012,F1-.34,'Club Hall White',WH); skirt(b,PLN,'y',XW+.10,XW+.115,YF,WL,F0+.012,WH)
for a0,a1,z0,z1 in WH[1:]: b.box(PLN,XW-.01,XW+.0,a0,a1,z0,z1,'Club Glass'); [b.box(PLN,XW-.05,XW+.05,y-.025,y+.025,z0,z1,'Frame White') for y in(a0+.025,(a0+a1)/2,a1-.025)]; [b.box(PLN,XW-.05,XW+.05,a0,a1,z,z+.05,'Frame White') for z in(z0,z1-.05)]
gdoor(b,PLN,XW+.0,41.2,.88,8,F0+.02); gdoor(b,PLN,XW+.0,43.0,.88,-8,F0+.02)
UW=[(YF+.45,WL-.45,F1+1.06,F1+2.16)]; b.wall(PLN,'y',XW-.1,XW+.08,YF-.02,WL+.05,F1-.30,-.33,'Clubhouse White',UW); b.wall(PLN,'y',XW+.08,XW+.105,YF,WL,F1+.003,F1+1.06,'Club Red Gloss'); b.wall(PLN,'y',XW+.08,XW+.10,YF,WL,F1+1.06,-.33,'Club Hall White',UW); skirt(b,PLN,'y',XW+.105,XW+.115,YF,WL,F1+.003,m='Frame White')
a0,a1,z0,z1=UW[0]; b.box(PLN,XW-.01,XW,a0,a1,z0,z1,'Club Glass'); [b.box(PLN,XW-.05,XW+.10,y-.03,y+.03,z0,z1,'Frame White') for y in[a0+(a1-a0)*k/6 for k in range(7)]]; [b.box(PLN,XW-.05,XW+.13,a0-.03,a1+.03,z,z+.06,'Frame White') for z in(z0-.03,z1-.03)]; b.box(PLN,XW+.08,XW+.36,WL-1.02,WL-.55,F1+.003,-.34,'Club Red Gloss')
# side of the front building: white below, white with the door to the foosball hall above
b.wall(FRO,'x',8.2,8.225,11.42,19.6,F0+.012,F1-.34,'Club Hall White'); b.wall(FRO,'x',8.2,8.225,11.42,19.6,F1+.003,-.33,'Club Hall White',[(11.95,13.75,F1,F1+2.35)]); b.wall(FRO,'y',19.6,19.625,3.8,8.2,F0+.012,F1-.34,'Club Hall White'); b.wall(FRO,'y',19.6,19.625,3.8,8.2,F1+.003,-.33,'Club Hall White',[(3.8,6.4,F1,F1+2.75)])
b.box(FRO,19.30,19.66,3.42,3.86,F0+.012,F1-.34,'Club Hall White'); b.box(FRO,19.30,19.66,3.42,3.86,F1+.003,-.33,'Club Hall White'); b.box(FRO,27.36,27.6,3.5,3.86,F0,-.33,'Club Hall White')
# side of the back building: orange wall with the table tennis door, squash, white; upstairs the gym door and a red wall
S0=BAK.inverted()@PLN@Vector((XW,WL,0)); s0=S0.x; s1=(BAK.inverted()@PLN@Vector((XE,back(XE),0))).x; TTD=(20.2,21.95,F0,F0+2.35); SQD=(SQ+.35,SQ+1.75,F0,F0+2.15); GD=(s0+.75,s0+2.55,F1,F1+2.35); WD=(18.9,20.7,F1,F1+2.35)
b.wall(BAK,'x',-.03,0,s0,14.0,F0+.012,F1-.34,'Club Hall White'); b.wall(BAK,'x',-.03,0,14.0,22.05,F0+.012,F1-.34,'Club Orange',[TTD]); b.wall(BAK,'x',-.03,0,22.05,s1,F0+.012,F1-.34,'Club Hall White',[SQD]); b.wall(BAK,'x',-.03,0,s0,GD[1]+.12,F1+.003,-.33,'Club Red Gloss',[GD]); b.wall(BAK,'x',-.03,0,GD[1]+.12,16.6,F1+.003,-.33,'Club Hall White'); b.wall(BAK,'x',-.03,0,16.6,s1,F1+.003,-.33,'Club Orange',[WD])
skirt(b,BAK,'x',-.045,-.03,s0,s1,F0+.012,[TTD,SQD],'Frame White'); skirt(b,BAK,'x',-.045,-.03,s0,s1,F1+.003,[GD,WD]); cutbox(BB,BAK,WD[0],WD[1],-.02,.27,F1+.0165,WD[3]); b.lining(BAK,WD[0],WD[1],0,.25,F1+.004,WD[3],'Frame White'); cutbox(BB,BAK,TTD[0],TTD[1],-.02,.27,F0+.0015,TTD[3]); cutbox(BB,BAK,GD[0],GD[1],-.02,.27,F1+.0165,GD[3])
b.lining(BAK,TTD[0],TTD[1],0,.25,F0+.004,TTD[3],'Frame White'); b.lining(BAK,GD[0],GD[1],0,.25,F1+.004,GD[3],'Frame White')
gdoor(b,BAK,TTD[0]+.03,.20,.84,84,F0+.02); gdoor(b,BAK,TTD[1]-.03,.20,.84,96,F0+.02); gdoor(b,BAK,GD[0]+.03,.02,.86,-96,F1+.02); b.hexsign(BAK,(TTD[0]-.42,-.03,F0+1.78),(1,0,0),(0,-1,0),'Sign_TableTennis'); b.box(BAK,TTD[0]-.47,TTD[0]-.38,-.055,-.03,F0+1.28,F0+1.44,'Steel')
b.hexsign(BAK,(SQ-.05,-.03,F0+1.72),(1,0,0),(0,-1,0),'Sign_Squash'); ext(b,BAK,22.3,-.03,F0+.95,(0,-1,0)); b.pic(BAK,(19.6,-.031,F0+1.55),(1,0,0),(0,0,1),.13,.26,'Sign_FireAlarm'); b.pic(BAK,(15.6,-.031,F1+1.6),(1,0,0),(0,0,1),.13,.26,'Sign_FireAlarm')
# squash: white aluminium door, one leaf open
b.glassdoor(BAK,SQD[0]+.07,.12,.64,89,F0+.016,2.05); b.glassdoor(BAK,SQD[1]-.07,.12,.64,91,F0+.016,2.05); b.pic(BAK,(SQD[0]-.0,-.032,F0+1.2),(1,0,0),(0,0,1),.07,.21,'Sign_PUSH') if 0 else None
for x in(SQD[0]+.03,SQD[1]-.03): b.box(BAK,x-.03,x+.03,.02,.10,F0+.014,SQD[3],'Frame White')
b.box(BAK,SQD[0],SQD[1],.02,.10,SQD[3]-.07,SQD[3],'Frame White'); b.box(BAK,SQD[0]+.03,(SQD[0]+SQD[1])/2,.055,.062,F0+.03,SQD[3]-.05,'Club Glass') if 0 else None
# east end: lift in a beige stone frame, dark glass door beside it
LY=32.0; EH=[(LY-.47,LY+.47,F0-1,F0+2.10),(LY-.47,LY+.47,F1+.0,F1+2.10),(34.35,35.25,F0+.01,F0+2.2)]
for z0,z1,h in((F0-.02,F1-.34,EH[:1]+EH[2:]),(F1-.34,-.33,EH[1:2])): b.wall(PLN,'y',XE,XE+.15,30.2,back(XE)+.1,z0,z1,'Club Hall White',h)
b.box(PLN,XE+.05,XE+.07,34.35,35.25,F0+.012,F0+2.2,'Window Glass')
for z in(F0,F1):
    for y0,y1,z0,z1 in((LY-.80,LY-.47,z,z+2.42),(LY+.47,LY+.80,z,z+2.42),(LY-.47,LY+.47,z+2.10,z+2.42)): b.box(PLN,XE-.05,XE+.17,y0,y1,z0,z1,'Lift Marble')
    b.box(PLN,XE-.065,XE-.05,LY+.58,LY+.68,z+1.05,z+1.30,'Steel'); b.box(PLN,XE-.075,XE-.05,LY-.3,LY+.3,z+2.18,z+2.30,'Track Black'); b.box(PLN,XE-1.2,XE-.25,LY-.6,LY+.6,z+.013,z+.022,'Pad Black')
b.box(PLN,XE+.15,-45.8,LY-1.02,LY-.97,F0,F1+2.6,'Old Concrete'); b.box(PLN,XE+.15,-45.8,LY+.97,LY+1.02,F0,F1+2.6,'Old Concrete'); cutbox(FB,PLN,XE+.15,-45.80,LY-.96,LY+.96,F1-.36,F1+.02)
# half wall and column in front of the squash door
b.box(BAK,18.9,22.6,-2.35,-2.2,F0+.012,F0+1.12,'Club Hall White'); b.box(BAK,22.6,22.95,-2.45,-2.1,F0+.012,F1-.34,'Club Hall White'); ext(b,BAK,22.78,-2.45,F0+.95,(0,-1,0))
# ================================================================== stairs from the upper floor to the wooden deck (17 steps)
XA,G,N=26.6,.28,17; RR=(.035-F1)/N; XZ=XA-(N-1)*G; cutbox(FB,FRO,XZ,25.8,1.93,3.37,-.34,.06)
for i in range(N-1): z=F1+(i+1)*RR; x=XA-(i+1)*G; b.box(FRO,x-(.02 if i==N-2 else 0),x+G,1.95,3.35,max(F1,z-RR-.17),z-.004,'Club Hall White'); b.box(FRO,x-(.02 if i==N-2 else 0),x+G+.012,1.95,3.35,z-.012 if 0 else z-.03,z,'Stair Charcoal'); b.box(FRO,x+G,x+G+.008,1.95,3.35,z-RR,z-.03,'Stair Charcoal')
b.rail(FRO,(XA-.05,3.40),(XZ+.1,3.40),(F1,-.10),'Steel',True); b.rail(FRO,(XA-.05,1.90),(XZ+.1,1.90),(F1,-.10),'Steel',True)
for q in((XZ,25.8,1.87,1.93),(XZ,25.8,3.37,3.43),(25.8,25.86,1.87,3.43)): b.box(FRO,*q,-.34,.10,'Clubhouse White')
b.rail(FRO,(XZ+.05,1.90),(25.83,1.90),.05,'Steel',True); b.rail(FRO,(25.83,1.90),(25.83,3.40),.05,'Steel',True); b.rail(FRO,(XZ+.05,3.40),(25.83,3.40),.05,'Steel',True)
# things in the hall: round card tables, one leaning on the wall
def cards(b,M): b.cone(M,0,0,.70,.77,.66,.66,'Track Black',36); b.disc(M,0,0,.775,.66,.66,'Track Black',True); b.disc(M,0,0,.778,.54,.54,'Dumbbell Red',True); b.disc(M,0,0,.781,.48,.48,'Track Black',True); b.cone(M,0,0,.03,.70,.13,.13,'Track Black',20); b.disc(M,0,0,.70,.66,.66,'Track Black',False); b.cone(M,0,0,0,.035,.34,.32,'Track Black',24); b.disc(M,0,0,.035,.32,.32,'Track Black',True)
cards(b,BAK@Matrix.Translation((15.6,-2.9,F0+.012))); LM=BAK@Matrix.Translation((14.45,-.12,F0+.68))@Matrix.Rotation(math.radians(80),4,'X'); b.cone(LM,0,0,-.05,0,.66,.66,'Track Black',36); b.disc(LM,0,0,0,.66,.66,'Track Black',True); b.disc(LM,0,0,.004,.56,.56,'Dumbbell Red',True); b.disc(LM,0,0,.008,.50,.50,'Track Black',True); b.disc(LM,0,0,-.05,.66,.66,'Track Black',False)
# hall lights
for x,y in((-64,39.6),(-64,42.2),(-64,44.6),(-61.6,43.0),(-58.8,41.2),(-56.0,39.6),(-53.4,38.0),(-50.8,36.4),(-55.2,36.6),(-52.2,34.9)): spot(b,PLN,x,y,-.33,11,560,64)
for t in(15.2,16.8,18.4): spot(b,BAK,t,-.45,F1-.345,16,430,34)
track(b,BAK,17.2,-1.7,F1-.345,2.6,'x',15); track(b,BAK,17.2,-3.3,F1-.345,2.6,'x',15) if back(-58)-YF>99 else None; track(b,PLN,-55.6,36.2,F1-.345,2.4,'y',16); track(b,PLN,-51.6,34.6,F1-.345,2.2,'y',14)
for x,y in((-64.0,40.0),(-64.0,43.4),(-61.5,43.6)): spot(b,PLN,x,y,F1-.345,12,520,60)
spot(b,BAK,SQ+1.0,-1.2,F1-.345,11,520,60); spot(b,PLN,XE-.8,LY,F1-.345,9,480,56); spot(b,PLN,XE-.8,LY,-.33,9,480,56)
b.done('Club Hall',COL)
# ================================================================== foosball hall upstairs in the front building
b=RC(); IW=lambda z0,z1:None; Z0,ZC=F1+.0165,RF-.372; DO=[(11.95,13.75,F1,F1+2.35)]
b.wall(FRO,'x',7.925,7.95,9.78,19.35,Z0,ZC,'Club Hall White',DO); b.wall(FRO,'x',.25,.27,9.78,19.35,Z0,ZC,'Club Hall White',[(11,12.2,F1-.35+1.3,F1-.35+2.5),(14.4,15.6,F1-.35+1.3,F1-.35+2.5),(17.4,18.6,F1-.35+1.3,F1-.35+2.5)]); skirt(b,FRO,'x',7.91,7.925,9.78,19.35,Z0,DO); skirt(b,FRO,'x',.27,.285,9.78,19.35,Z0)
b.lining(FRO,11.95,13.75,7.95,8.2,F1+.004,F1+2.35,'Frame White')
# frosted glass wall to the snooker room, door in it stands open
for a,c in((.27,1.35),(3.25,4.85),(4.87,6.4),(6.42,7.92)): b.box(FRO,9.68,9.692,a,c,Z0+.01,ZC,'Club Glass'); b.box(FRO,9.678,9.694,a,c,Z0+.02,Z0+1.28,'Club Frost')
b.box(FRO,9.67,9.70,1.35,3.25,Z0+2.32,ZC,'Club Glass'); gdoor(b,FRO,9.69,1.38,.92,170,Z0); gdoor(b,FRO,9.69,3.22,.92,190,Z0)
CM=FRO@Matrix.Translation((9.705,5.6,F1+1.95)); b.face(CM,[(0,.27*math.cos(2*math.pi*k/40),.27*math.sin(2*math.pi*k/40)) for k in range(40)],'Sign_Emblem',[(.5+.49*math.cos(2*math.pi*k/40),.5+.49*math.sin(2*math.pi*k/40)) for k in range(40)]); b.pic(FRO,(9.706,7.2,F1+1.85),(0,1,0),(0,0,1),.30,.30,'Sign_CCTV'); b.hexsign(FRO,(9.70,4.3,F1+1.8),(0,1,0),(1,0,0),'Sign_Snooker')
def hexring(b,M,y,z,r,x=9.70):
    for k in range(6): a0,a1=math.radians(60*k+30),math.radians(60*k+90); b.tube(M,(x,y+r*math.cos(a0),z+r*math.sin(a0)),(x,y+r*math.cos(a1),z+r*math.sin(a1)),.008,'Track Black',6)
for y,z,r in((5.35,F1+.95,.13),(5.575,F1+.82,.13),(5.35,F1+.69,.13),(7.0,F1+.55,.11),(7.19,F1+.66,.11),(6.05,F1+.42,.10)): hexring(b,FRO,y,z,r)
def foosball(b,M):
    K='Track Black'; b.box(M,-.70,.70,-.37,.37,.47,.89,'Track Black'); [b.pic(M,(0,s*.372,.69),(-s,0,0),(0,0,1),1.38,.38,'Sign_Soccer') for s in(-1,1)]; [b.pic(M,(s*.702,0,.69),(0,s,0),(0,0,1),.72,.38,'Sign_Soccer') for s in(-1,1)]
    for a in((-.72,.72,-.39,-.33),(-.72,.72,.33,.39),(-.72,-.64,-.33,.33),(.64,.72,-.33,.33)): b.box(M,*a,.88,.945,K)
    b.box(M,-.64,.64,-.33,.33,.885,.895,'Foos Green'); [b.box(M,x-.004,x+.004,-.33,.33,.895,.8965,'Goal White') for x in(-.42,0,.42)]
    for z0,z1,ex in((.36,.47,.02),(.0,.10,.03)): b.box(M,-.66-ex,.66+ex,-.36,.36,z0,z1,K)
    [b.box(M,s*.58-.05,s*.58+.05,-.34,.34,.10,.36,K) for s in(-1,0,1)]
    for i in range(8):
        x=-.56+i*.16; s=1 if i in(0,1,3,5) else -1; b.tube(M,(x,-.62,.925),(x,.62,.925),.008,'Steel',8); b.tube(M,(x,s*.52,.925),(x,s*.66,.925),.017,K,10); [b.tube(M,(x,t*.41,.925),(x,t*.43,.925),.018,K,10) for t in(-1,1)]
        for y in((0,) if i in(0,7) else (-.16,.16) if i in(1,6) else (-.2,0,.2)): c='Dumbbell Red' if s>0 else 'Goal White'; b.box(M,x-.012,x+.012,y-.02,y+.02,.905,.985,c); b.tube(M,(x,y,.985),(x,y,1.012),.012,'Goal White',8)
    for s in(-1,1): [b.tube(M,(s*.68,-.2+k*.045,.965),(s*.68,-.165+k*.045,.965),.015,'Goal White',8) for k in range(10)]
foosball(b,FRO@Matrix.Translation((14.6,5.9,Z0))@Matrix.Rotation(math.radians(14),4,'Z'))
track(b,FRO,13.0,4.6,RF-.371,2.8,'x',19); track(b,FRO,16.6,4.6,RF-.371,2.8,'x',19); track(b,FRO,16.6,2.2,RF-.371,2.4,'x',13); spot(b,FRO,12.8,7.3,RF-.371,7,420,50); b.done('Foosball Hall',R1)
# ================================================================== gym and yoga upstairs in the back building
cutbox(BB,BAK,14.78,14.97,.252,8.548,F1+.0165,RF-.372); GX,YX=11.3,17.28; VA,VB,VD=s0+.55,GX,2.75; Z0=F1+.02; ZC=RF-.62; KS=(3.0,8.6)
b=RC(); b.box(BAK,.25,VA,.25,8.55,F1+.001,Z0,'Gym Floor'); b.box(BAK,VA,VB,VD,8.55,F1+.001,Z0,'Gym Floor'); b.box(BAK,VA,VB,.25,VD,F1+.001,Z0-.002,'Club Tile Grey')
SW=[(.8,7.2,F1+.35,F1+2.75),(8.,GX-.15,F1+.35,F1+2.75)]; GDR=(.95,2.25,F1,F1+2.3)
b.wall(BAK,'x',.25,.275,.25,VA,Z0,ZC,'Club Blue Grey'); b.wall(BAK,'x',8.525,8.55,.25,GX,Z0,ZC,'Club Hall White',SW); b.wall(BAK,'y',GX-.06,GX+.06,VD,8.55,Z0,ZC+.3,'Club Blue Grey'); b.wall(BAK,'y',VA-.06,VA+.06,.25,VD+.06,Z0,ZC+.3,'Club Blue Grey',[GDR]); b.wall(BAK,'x',VD-.06,VD+.06,VA,GX+.06,Z0,ZC+.3,'Club Blue Grey')
skirt(b,BAK,'x',.275,.29,.25,VA,Z0,m='Frame White'); skirt(b,BAK,'y',VA-.075,VA-.06,.25,VD+.07,Z0,[GDR],'Frame White'); skirt(b,BAK,'x',VD+.06,VD+.075,VA-.07,GX-.06,Z0,m='Frame White')
OV=[(3.0,4.7,1.75,1.05),(7.1,5.4,1.85,1.10),(9.9,6.6,.75,.45),(4.9,7.4,.60,.36)]; b.ceiling(BAK,[(.25,.25),(VA,.25),(VA,VD),(GX,VD),(GX,8.55),(.25,8.55)],ZC,OV,'Club Hall White')
for x,y,rx,ry in OV[:2]: light(BAK,x,y,ZC+.05,'Club Cove',7,560,80,(0,0,-1),(236,240,170)); light(BAK,x,y,ZC-.15,'Club Cove',3.4,420,86,(0,0,1),(232,244,160))
for x in(1.2,2.6,4.0,5.4,6.8): spot(b,BAK,x,.75,ZC,13,420,30,(255,240,222))
for x,y in((1.0,3.2),(5.1,2.6),(1.0,7.4),(9.4,3.6),(7.6,7.7),(10.4,4.6)): spot(b,BAK,x,y,ZC,8,480,60)
b.tube(BAK,(6.0,3.0,Z0),(6.0,3.0,ZC),.27,'Column Brown',36,False); b.tube(BAK,(6.0,3.0,Z0),(6.0,3.0,Z0+.09),.28,'Skirting Dark',36)
def tower(b,M,h=2.0):
    P=[(-.33,-.20),(-.24,-.29),(.24,-.29),(.33,-.20),(.33,.20),(.24,.29),(-.24,.29),(-.33,.20)]; Q=[(x*.80,y*.80) for x,y in P]
    for k in range(8): a,c,d,e=P[k],P[(k+1)%8],Q[(k+1)%8],Q[k]; b.face(M,[(*a,.04),(*c,.04),(*d,h),(*e,h)],'Machine Black')
    b.face(M,[(*p,h) for p in Q],'Machine Black'); b.face(M,[(x*1.02,y*1.02,h-.10) for x,y in Q][::-1],'Pad Black') if 0 else None; b.box(M,-.30,.30,-.26,.26,0,.05,'Machine Grey'); b.box(M,-.05,.05,-.30,-.262,.35,1.45,'Pad Black'); [b.box(M,-.045,.045,-.302,-.298,.40+k*.085,.46+k*.085,'Machine Grey') for k in range(12)]; b.box(M,-.16,-.03,-.262,-.245,1.55,1.80,'Goal White')
def pad(b,M,x0,x1,y0,y1,z0,z1): b.box(M,x0+.02,x1-.02,y0,y1,z0,z1,'Pad Black'); b.box(M,x0,x1,y0+.02,y1-.02,z0+.015,z1-.015,'Pad Black')
def multi(b,M):
    g='Machine Grey'; tower(b,M,2.08); T=b.tube; T(M,(0,-.2,.10),(0,-1.55,.10),.035,g); T(M,(0,-.75,.10),(0,-.75,.52),.035,g); pad(b,M,-.19,.19,-1.0,-.58,.50,.58); pad(b,M,-.17,.17,-.56,-.47,.68,1.45); T(M,(0,-.2,2.02),(0,-1.05,2.12),.035,g); T(M,(-.58,-1.05,2.05),(.58,-1.05,2.05),.016,'Steel'); T(M,(0,-1.05,2.12),(0,-1.05,2.05),.012,'Track Black'); [T(M,(s*.58,-1.05,2.05),(s*.70,-1.05,1.95),.018,'Pad Black') for s in(-1,1)]
    for s in(-1,1): T(M,(s*.30,-.35,1.35),(s*.52,-.80,1.20),.026,g); T(M,(s*.52,-.80,1.32),(s*.52,-.80,1.05),.020,'Pad Black'); T(M,(s*.45,-1.55,.05),(0,-1.55,.10),.032,g)
def legext(b,M):
    g='Machine Grey'; tower(b,M,1.62); T=b.tube
    for s in(-1,1): T(M,(s*.26,-.2,.06),(s*.26,-1.5,.06),.034,g); T(M,(s*.26,-.55,.06),(s*.26,-.62,.50),.032,g); T(M,(s*.30,-.50,.78),(s*.30,-1.12,.70),.028,g); T(M,(s*.30,-.95,.72),(s*.30,-1.22,.80),.022,'Pad Black')
    pad(b,M,-.22,.22,-1.12,-.58,.49,.58); Q=M@Matrix.Translation((0,-.52,.60))@Matrix.Rotation(math.radians(-16),4,'X'); pad(b,Q,-.20,.20,-.05,.05,0,.62); T(M,(0,-1.14,.44),(0,-1.42,.16),.030,g); T(M,(-.26,-1.44,.20),(.26,-1.44,.20),.052,'Pad Black',14); T(M,(-.26,-1.5,.06),(.26,-1.5,.06),.03,g)
def bench(b,M):
    g='Machine Grey'; T=b.tube
    for s in(-1,1): T(M,(s*.42,.62,.03),(s*.42,.62,1.42),.032,g); T(M,(s*.42,.25,.04),(s*.42,1.0,.04),.032,g); T(M,(s*.42,.58,1.05),(s*.42,.50,1.12),.018,'Track Black')
    T(M,(-.42,.62,.32),(.42,.62,.32),.030,g); T(M,(0,.62,.32),(0,-.95,.30),.034,g); T(M,(0,-.95,.30),(0,-.95,.04),.03,g); T(M,(-.3,-.95,.04),(.3,-.95,.04),.03,g); pad(b,M,-.15,.15,-.55,-.02,.40,.47); Q=M@Matrix.Translation((0,.02,.44))@Matrix.Rotation(math.radians(52),4,'X'); pad(b,Q,-.15,.15,0,.86,-.035,.035); T(M,(0,-.62,.40),(0,-1.05,.62),.026,g); [T(M,(-.22,y,z),(.22,y,z),.05,'Pad Black',14) for y,z in((-.80,.52),(-1.05,.30))]
def rack(b,M):
    g='Machine Grey'; r_=[0]
    for s in(-1,1): b.tube(M,(s*.52,.22,0),(s*.52,-.02,1.0),.028,g); b.tube(M,(s*.52,-.26,.03),(s*.52,.26,.03),.028,g)
    for k in range(3):
        z=.30+k*.30; y=.14-k*.06; b.box(M,-.52,.52,y-.16,y-.10,z-.03,z,g); b.box(M,-.52,.52,y+.06,y+.12,z+.02,z+.05,g)
        for i in range(5): x=-.41+i*.205; b.tube(M,(x,y-.14,z+.05),(x,y+.10,z+.09),.013,'Steel',8); [b.tube(M,(x,y+a,z+.05+(a+.14)*.17),(x,y+a+c,z+.05+(a+c+.14)*.17),.055 if k else .065,'Pad Black' if (i+k)%3 else 'Machine Black',6) for a,c in((-.18,.07),(.07,.07))]
def tread(b,M):
    b.box(M,-.40,.40,-.95,.75,.05,.19,'Machine Black'); b.box(M,-.27,.27,-.90,.62,.19,.20,'Pad Black'); [b.box(M,s*.335-.05,s*.335+.05,-.90,.62,.19,.215,'Machine Grey') for s in(-1,1)]; b.box(M,-.42,.42,.50,.98,.05,.32,'Machine Black')
    for s in(-1,1): b.tube(M,(s*.38,.72,.2),(s*.38,.98,1.28),.036,'Machine Grey'); b.tube(M,(s*.38,.93,1.08),(s*.38,.42,1.02),.026,'Pad Black')
    Q=M@Matrix.Translation((0,1.0,1.36))@Matrix.Rotation(math.radians(24),4,'X'); b.box(Q,-.40,.40,-.03,.03,-.14,.28,'Machine Black'); b.box(Q,-.24,.24,-.036,-.03,.0,.22,'Window Glass')
at=lambda x,y,a:BAK@Matrix.Translation((x,y,Z0))@Matrix.Rotation(math.radians(a),4,'Z')
multi(b,at(1.5,4.6,-62)); legext(b,at(4.0,3.3,-20)); bench(b,at(3.5,1.35,96)); bench(b,at(6.9,1.55,70)); rack(b,at(5.3,.62,0)); multi(b,at(9.6,5.4,95)); legext(b,at(7.7,4.2,160)); [tread(b,at(1.5+i*1.15,7.35,0)) for i in range(4)]; bench(b,at(9.3,7.4,20))
for x in(5.0,5.6): b.box(BAK,x,x+.35,1.0,1.25,Z0,Z0+.12,'Dumbbell Red')
ac(b,BAK,7.6,8.525,F1+2.05,(0,-1,0)); b.box(BAK,7.25,7.95,8.49,8.525,Z0,F1+2.0,'Mahogany'); ext(b,BAK,VA-.8,.275,F1+1.1,(0,1,0)); b.box(BAK,VA-.26,VA-.22,.275,.30,F1+1.35,ZC,'Goal White') ; b.box(BAK,VA-.30,VA-.18,.275,.32,F1+1.22,F1+1.36,'Goal White')
gdoor(b,BAK,VA-.05,2.23,.62,177,Z0); gdoor(b,BAK,VA-.05,.97,.62,183,Z0); b.lining(BAK,VA-.06,VA+.06,GDR[0],GDR[1],Z0,GDR[3],'Club Blue Grey',.02,'y'); b.done('Gym',R1)
# small lobby in front of gym and yoga
b=RC(); ZV=F1+2.62; YD=(.95,2.25,F1,F1+2.3); b.wall(BAK,'x',.25,.27,VA,VB,Z0,ZV,'Club Cream',[GD]); b.wall(BAK,'y',GX-.07,GX+.06,.25,VD,Z0,ZC+.3,'Club Cream',[YD]); b.face(BAK,[(VA,.25,ZV),(VA,VD,ZV),(GX,VD,ZV),(GX,.25,ZV)],'Club Hall White')
b.hexsign(BAK,(VA+.06,2.52,F1+1.75),(0,-1,0) if 0 else (0,1,0),(1,0,0),'Sign_Gym',.15); b.pic(BAK,(VA+.35,VD-.062,F1+1.75),(1,0,0),(0,0,1),.46,.31,'Sign_GymTiming'); b.hexsign(BAK,(GX-.07,2.52,F1+1.75),(0,-1,0),(-1,0,0),'Sign_Yoga',.15); b.pic(BAK,(GX-.072,.74,F1+1.35),(0,-1,0),(0,0,1),.09,.27,'Sign_PULL'); b.box(BAK,VA+.06,VA+.09,.62,.70,F1+1.3,F1+1.48,'Track Black')
gdoor(b,BAK,GX+.05,2.23,.62,3,Z0); gdoor(b,BAK,GX+.05,.97,.62,-3,Z0)
for k in range(4):
    [b.box(BAK,GD[1]+.10,GX-.09,.27,.62,Z0+.02+q*.26,Z0+.045+q*.26,'Mahogany') for q in range(5)] if k==0 else None
[b.box(BAK,x,x+.03,.27,.62,Z0,Z0+1.09,'Mahogany') for x in(GD[1]+.10,(GD[1]+GX)/2,GX-.12)]; b.box(BAK,(GD[0]+GD[1])/2-.6,(GD[0]+GD[1])/2+.6,-.95,-.25,F1+.004,F1+.014,'Pad Black'); [spot(b,BAK,x,1.5,ZV,9,420,62) for x in(VA+.8,GX-.8)]; b.done('Gym and Yoga Lobby',R1)
# yoga
b=RC(); YW=[(GX+.3,14.6,F1+.35,F1+2.75)]; b.box(BAK,GX+.06,YX+.02,.25,8.55,F1+.001,Z0+.002,'Yoga Floor'); b.wall(BAK,'x',.25,.275,GX+.06,YX,Z0,ZC,'Club Hall White'); b.wall(BAK,'x',8.525,8.55,GX+.06,YX,Z0,ZC,'Club Hall White',YW); b.wall(BAK,'y',YX,YX+.02,.25,8.55,Z0,ZC,'Club Hall White'); b.wall(BAK,'y',GX+.06,GX+.075,.25,8.55,Z0,ZC,'Club Hall White',[YD])
skirt(b,BAK,'x',.275,.29,GX+.06,YX,Z0); skirt(b,BAK,'x',8.51,8.525,GX+.06,YX,Z0); skirt(b,BAK,'y',YX-.015,YX,.25,8.55,Z0); skirt(b,BAK,'y',GX+.075,GX+.09,.25,8.55,Z0,[YD])
OV=[(14.3,2.6,1.85,1.05),(14.3,6.1,1.85,1.05),(12.3,4.35,.55,.32),(16.3,4.35,.55,.32)]; b.ceiling(BAK,[(GX+.06,.25),(YX,.25),(YX,8.55),(GX+.06,8.55)],ZC,OV,'Club Hall White')
for x,y,rx,ry in OV: k=rx>1; light(BAK,x,y,ZC+.05,'Club Cove',9 if k else 4,640 if k else 420,80,(0,0,-1),(232,242,196))
ac(b,BAK,YX,6.6,F1+2.0,(-1,0,0)); FM=at(13.2,2.2,30); b.tube(FM,(0,0,.03),(0,0,1.15),.018,'Steel'); b.cone(FM,0,0,0,.035,.22,.20,'Fan Green',24); b.disc(FM,0,0,.035,.20,.20,'Fan Green',True); b.tube(FM,(0,.24,1.25),(0,-.02,1.25),.085,'Fan Green',20)
for r,y in((.33,-.10),(.33,.0),(.22,-.13),(.11,-.15)):
    [b.tube(FM,(r*math.cos(a),y,1.25+r*math.sin(a)),(r*math.cos(a+math.pi/14),y,1.25+r*math.sin(a+math.pi/14)),.005,'Machine Grey',5,False) for a in[k*math.pi/14 for k in range(28)]]
for k in range(28): a=k*math.pi/14; b.tube(FM,(.05*math.cos(a),-.15,1.25+.05*math.sin(a)),(.33*math.cos(a),-.10,1.25+.33*math.sin(a)),.0045,'Machine Grey',4,False); b.tube(FM,(.33*math.cos(a),-.10,1.25+.33*math.sin(a)),(.33*math.cos(a),.0,1.25+.33*math.sin(a)),.0045,'Machine Grey',4,False)
for k in range(3): a=k*2*math.pi/3; b.face(FM,[(.05*math.cos(a),-.05,1.25+.05*math.sin(a)),(.29*math.cos(a-.25),-.03,1.25+.29*math.sin(a-.25)),(.29*math.cos(a+.45),-.08,1.25+.29*math.sin(a+.45))],'Column Brown'); b.face(FM,[(.05*math.cos(a),-.05,1.25+.05*math.sin(a)),(.29*math.cos(a+.45),-.08,1.25+.29*math.sin(a+.45)),(.29*math.cos(a-.25),-.03,1.25+.29*math.sin(a-.25))],'Column Brown')
b.done('Yoga Room',R1)
# ================================================================== table tennis downstairs
Z0=F0+.014; ZT=F1-.372; TX0,TX1=14.57,SQ-.2; WW=1.0; b=RC(); b.box(BAK,TX0-.02,TX1,.25,8.55,F0+.001,Z0,'Club Tile Grey'); TW=[(15.4,17.1,F0+1.0,F0+2.5),(18.5,20.2,F0+1.0,F0+2.5)]
for z0,z1,m in((Z0,F0+WW,'Wainscot Dark'),(F0+WW,ZT,'Club Hall White')):
    b.wall(BAK,'x',.25,.275,TX0,TX1,z0,z1,m,[TTD]); b.wall(BAK,'x',8.47,8.50,TX0,TX1,z0,z1,m,TW); b.wall(BAK,'y',TX0-.02,TX0,.25,8.55,z0,z1,m); b.wall(BAK,'y',TX1-.03,TX1-.005,.25,8.55,z0,z1,m)
skirt(b,BAK,'x',.275,.285,TX0,TX1,Z0,[TTD],'Frame White'); skirt(b,BAK,'x',8.46,8.47,TX0,TX1,Z0,m='Frame White')
for a0,a1,z0,z1 in TW: b.wall(BAK,'x',8.40,8.55,a0-.04,a1+.04,z0-.04,z1+.04,'Frame White',[(a0+.03,a0+1.05,z0+.03,z1-.03),(a0+1.12,a1-.03,z0+.03,z1-.03)])
def tttable(b,M):
    b.box(M,-1.37,1.37,-.7625,.7625,.74,.762,'TT Table Blue'); [b.box(M,*q,.695,.755,'Extinguisher Red') for q in((-1.38,1.38,-.775,-.7625),(-1.38,1.38,.7625,.775),(-1.383,-1.37,-.775,.775),(1.37,1.383,-.775,.775))]; b.box(M,-1.36,1.36,-.75,.75,.725,.74,'Track Black')
    for q in((-1.37,1.37,-.7625,-.7425),(-1.37,1.37,.7425,.7625),(-1.37,-1.35,-.7625,.7625),(1.35,1.37,-.7625,.7625),(-1.37,1.37,-.002,.002)): b.box(M,*q,.762,.7628,'Goal White')
    b.box(M,-.003,.003,-.90,.90,.775,.905,'Fence Mesh'); b.box(M,-.006,.006,-.90,.90,.900,.918,'Goal White'); [b.box(M,-.03,.03,s*.92-.025,s*.92+.025,.69,.92,'Goal White') for s in(-1,1)]
    for s in(-1,1):
        for t in(-1,1): b.box(M,s*1.12-.022,s*1.12+.022,t*.60-.022,t*.60+.022,0,.725,'Track Black'); b.box(M,s*.28-.022,s*.28+.022,t*.42-.022,t*.42+.022,.13,.725,'Track Black'); [b.tube(M,(s*.28+a*.27,t*.42-.014,.035),(s*.28+a*.27,t*.42+.014,.035),.035,'Track Black',12) for a in(-1,1)]; b.box(M,s*.28-.30,s*.28+.30,t*.42-.025,t*.42+.025,.075,.13,'Extinguisher Red')
        b.box(M,s*1.12-.018,s*1.12+.018,-.60,.60,.36,.40,'Track Black'); b.box(M,s*.28-.02,s*.28+.02,-.42,.42,.28,.33,'Extinguisher Red'); b.tube(M,(s*1.10,0,.38),(s*.30,0,.31),.013,'Extinguisher Red',8)
T_=lambda x,y,a:BAK@Matrix.Translation((x,y,Z0))@Matrix.Rotation(math.radians(a),4,'Z'); tttable(b,T_(16.5,3.0,90)); tttable(b,T_(19.3,4.9,90)); tttable(b,T_(16.4,6.5,3))
ac(b,BAK,17.8,8.47,F0+2.42,(0,-1,0)); ac(b,BAK,21.1,8.47,F0+2.42,(0,-1,0)); ext(b,BAK,TTD[0]-.5,.275,F0+1.2,(0,1,0)); b.box(BAK,19.2,19.5,.275,.30,F0+1.3,F0+1.4,'Goal White')
for x,y in((17.0,4.6),(20.4,2.8),(20.2,6.8)):
    b.tube(BAK,(x,y,ZT-.02),(x,y,ZT-.24),.012,'Cream Plastic',8); b.tube(BAK,(x,y,ZT-.24),(x,y,ZT-.33),.10,'Cream Plastic',20)
    for k in range(3): W_=BAK@Matrix.Translation((x,y,ZT-.29))@Matrix.Rotation(math.radians(120*k+20),4,'Z'); b.box(W_,.09,.62,-.06,.06,-.004,.004,'Cream Plastic')
for y in(1.4,3.0,4.6,6.2,7.6): spot(b,BAK,TX0+.55,y,ZT,13,400,28,(255,228,200)); spot(b,BAK,TX1-.6,y,ZT,11,400,28,(255,228,200)) if y in(1.4,4.6,7.6) else None
for x,y in((16.4,2.6),(19.0,2.6),(16.4,6.2),(19.4,6.2),(21.2,4.6)): spot(b,BAK,x,y,ZT,13,560,64,(255,238,216))
b.done('Table Tennis Hall',R1)
# squash: ceiling of small squares
b=RC(); y0=(8.8-6.4)/2; b.face(BAK,[(SQ,y0,RF-.392),(SQ,y0+6.4,RF-.392),(BLN-.37,y0+6.4,RF-.392),(BLN-.37,y0,RF-.392)],'Gypsum Grid')
for i in range(3):
    for j in range(2): x,y=SQ+1.8+i*3.0,y0+1.8+j*3.; b.box(BAK,x-.3,x+.3,y-.3,y+.3,RF-.402,RF-.393,'Panel Light'); light(BAK,x,y,RF-.46,'Club Real',24,900,74,(0,0,-1),(255,246,236))
b.done('Squash Ceiling',R1)
# ================================================================== entrance on G floor, washrooms (owner's answers, 22 Dec)
exec(open(ROOT_+'/Tools/Build/01d_g_entrance.py',encoding='utf-8').read())
# soft light in every room (light that comes back from the white walls)
for M,z,L in((PLN,F0+1.9,[(-61.5,42.2),(-56.5,38.6),(-52.0,34.6)]),(PLN,F1+1.7,[(-64.0,41.8),(-59.5,42.6),(-55.0,38.4),(-51.0,34.4)]),(FRO,F1+1.8,[(12.4,3.6),(16.6,4.4)]),(BAK,F1+1.6,[(2.6,2.6),(2.8,6.4),(6.4,5.6),(9.8,4.6),(14.2,4.4)]),(BAK,F0+1.7,[(16.6,4.4),(20.4,4.4)])): [fill(M,x,y,z,5.5,620) for x,y in L]
fill(BAK,(s0+.55+GX)/2,1.5,F1+1.7,3,330); fill(PLN,-81.6,42.,F0+1.9,4,700); fill(BAK,SQ+5,4.4,F0+3,7,900)
b=RC(); C_=F1-.353; [b.box(FRO,*q,C_-.004,C_,'Club Hall White') for q in((19.62,21.76,.25,3.8),(21.76,27.55,1.79,3.8),(26.35,27.55,.25,1.79))]; b.done('Hall Ceiling',COL); cutbox('Games Room',FRO,16.0,17.8,1.2,2.95,F0+.02,F0+1.2)          # the football table really stands upstairs
json.dump(LT,open(ROOT_+'/SourceFiles/Layout/club_lights.json','w')); print('REALCLUB lights',len(LT),'door s',[round(v,2) for v in(s0,s1,*GD[:2],*TTD[:2])],NCUT[-22:],flush=True)
