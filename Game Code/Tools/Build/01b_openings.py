"""Used by 01_export_shapes.py (Blender, only in memory, the .blend is not changed): opens the clubhouse and the parking so the man can walk in.
Doors, stairs, link bridge between the two club buildings, steps from the wooden deck over the roof garden to the pool, railings, parking entrance."""
import bpy,bmesh,math,re
from mathutils import Matrix,Vector
_c,_s=math.cos(math.radians(-40)),math.sin(math.radians(-40)); PLN=Matrix(((_c,-_s,0,0),(_s,_c,0,0),(0,0,1,0),(0,0,0,1)))
FRO=PLN@Matrix.Translation((-76.6,30.,0)); _u=Vector((28.,-17.2)); BLN=_u.length; _u/=BLN; BAK=PLN@Matrix(((_u.x,-_u.y,0,-72.),(_u.y,_u.x,0,50.2),(0,0,1,0),(0,0,0,1)))
F0,F1,RF=-6.42,-2.95,.5; SQ=BLN-10.2; NCUT=[]
def cutbox(name,M,x0,x1,y0,y1,z0,z1):
    """takes a box-shaped hole out of a mesh: cuts along its six sides, then removes what is inside"""
    me=bpy.data.meshes[name]; bm=bmesh.new(); bm.from_mesh(me); I=M.inverted(); E=.004; R=M.to_3x3()
    def near():
        L=[]
        for f in bm.faces:
            q=[I@v.co for v in f.verts]
            if min(p.x for p in q)<x1-E and max(p.x for p in q)>x0+E and min(p.y for p in q)<y1-E and max(p.y for p in q)>y0+E and min(p.z for p in q)<z1-E and max(p.z for p in q)>z0+E: L.append(f)
        return L
    for p,n in(((x0,0,0),(1,0,0)),((x1,0,0),(1,0,0)),((0,y0,0),(0,1,0)),((0,y1,0),(0,1,0)),((0,0,z0),(0,0,1)),((0,0,z1),(0,0,1))):
        F=near()
        if F: g=list({e for f in F for e in f.edges})+list({v for f in F for v in f.verts})+F; bmesh.ops.bisect_plane(bm,geom=g,dist=.0005,plane_co=M@Vector(p),plane_no=R@Vector(n))
    D=[]
    for f in bm.faces:
        c=I@f.calc_center_median()
        if x0-.0005<=c.x<=x1+.0005 and y0-.0005<=c.y<=y1+.0005 and z0<c.z<z1: D.append(f)
    bmesh.ops.delete(bm,geom=D,context='FACES'); bm.to_mesh(me); bm.free(); me.update(); NCUT.append((name,len(D)))
def movebox(name,M,x0,x1,y0,y1,z0,z1,dx,dy):
    """moves furniture that stands in a doorway (everything inside the box)"""
    me=bpy.data.meshes[name]; I=M.inverted(); d=M.to_3x3()@Vector((dx,dy,0)); n=0
    for v in me.vertices:
        c=I@v.co
        if x0<=c.x<=x1 and y0<=c.y<=y1 and z0<=c.z<=z1: v.co+=d; n+=1
    me.update(); NCUT.append(('moved '+name,n))
class Build:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.names=[]
    def mat(s,n): 
        if n not in s.names: assert n in bpy.data.materials,n; s.names.append(n)
        return s.names.index(n)
    def box(s,M,x0,x1,y0,y1,z0,z1,m):
        o=len(s.v); s.v+=[tuple(M@Vector(p)) for p in((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]; k=s.mat(m)
        for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6),(3,0,4,7),(1,2,6,5)): s.f.append([o+i for i in q]); s.m.append(k)
    def prism(s,M,P,z0,z1,m):
        a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))); P=P if a>0 else P[::-1]; o=len(s.v); n=len(P); s.v+=[tuple(M@Vector((*p,z))) for z in(z0,z1) for p in P]; k=s.mat(m); s.f+=[[o+i for i in range(n)][::-1],[o+n+i for i in range(n)]]; s.m+=[k,k]
        for i in range(n): j=(i+1)%n; s.f.append([o+i,o+j,o+n+j,o+n+i]); s.m.append(k)
    def bar(s,M,p,q,w,h,m): d=(q[0]-p[0],q[1]-p[1]); L=math.hypot(*d); a=math.atan2(d[1],d[0]); sl=math.atan2(q[2]-p[2],L); s.box(M@Matrix.Translation(p)@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-sl,4,'Y'),0,math.hypot(L,q[2]-p[2]),-w/2,w/2,-h/2,h/2,m)
    def rail(s,M,p,q,z,m='Pergola Steel',glass=False):
        """railing 1.05 m high; z = floor, or (z start, z end) on stairs"""
        za,zb=z if isinstance(z,tuple) else (z,z); L=math.hypot(q[0]-p[0],q[1]-p[1]); n=max(1,round(L/1.5)); at=lambda t,h:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,za+(zb-za)*t+h)
        for k in range(n+1): x,y,zz=at(k/n,0); s.box(M@Matrix.Translation((x,y,zz)),-.02,.02,-.02,.02,0,1.04,m)
        for h in((1.05,) if glass else(.4,.72,1.05)): s.bar(M,at(0,h),at(1,h),.045,.04,m)
        if glass: o=len(s.v); s.v+=[tuple(M@Vector(at(t,h))) for t,h in((0,.08),(1,.08),(1,.98),(0,.98))]; s.f.append([o,o+1,o+2,o+3]); s.m.append(s.mat('Rail Glass'))
    def lining(s,M,x0,x1,y0,y1,z0,z1,m,t=.04,axis='x'):
        """frame round a new doorway, covers the cut wall"""
        if axis=='x': s.box(M,x0-t,x0+.004,y0-.01,y1+.01,z0,z1+t,m); s.box(M,x1-.004,x1+t,y0-.01,y1+.01,z0,z1+t,m); s.box(M,x0-t,x1+t,y0-.01,y1+.01,z1-.004,z1+t,m)
        else: s.box(M,x0-.01,x1+.01,y0-t,y0+.004,z0,z1+t,m); s.box(M,x0-.01,x1+.01,y1-.004,y1+t,z0,z1+t,m); s.box(M,x0-.01,x1+.01,y0-t,y1+t,z1-.004,z1+t,m)
    def glassdoor(s,M,hx,hy,w,ang,z0,h):
        """open glass door leaf standing at an angle"""
        D=M@Matrix.Translation((hx,hy,z0))@Matrix.Rotation(math.radians(ang),4,'Z'); [s.box(D,*q,'Frame White') for q in((0,.05,-.02,.02,.01,h),(w-.05,w,-.02,.02,.01,h),(0,w,-.02,.02,.01,.10),(0,w,-.02,.02,h-.07,h))]; o=len(s.v); s.v+=[tuple(D@Vector(p)) for p in((.05,0,.1),(w-.05,0,.1),(w-.05,0,h-.07),(.05,0,h-.07))]; s.f.append([o,o+1,o+2,o+3]); s.m.append(s.mat('Window Glass')); [s.box(D,w-.10,w-.075,k*.05-.012,k*.05+.012,.85,1.25,'Steel') for k in(-1,1)]
    def done(s,name,coll):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); [me.materials.append(bpy.data.materials[n]) for n in s.names]; me.polygons.foreach_set('material_index',s.m); me.update(); o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
B=Build(); [n in bpy.data.materials or bpy.data.materials.new(n) for n in('Stair Charcoal',)]
FB,BB,E=('Front Building','Back Building',.0015)
movebox('Games Room',FRO,10.6,12.2,1.1,2.7,F0+.02,F0+.8,.3,2.35); movebox('Lobby',FRO,8.1,8.7,7.1,7.7,F0+.016,F0+.45,-1.55,0.)          # card table behind the main door, flower pot at the garden door
# ---- front building: main door, garden door, inner doors on both floors
cutbox(FB,FRO,10.475,12.525,-.02,.27,F0+E,F0+2.65); B.glassdoor(FRO,10.49,.27,1.0,82,F0+.016,2.6); B.glassdoor(FRO,12.51,.27,1.0,98,F0+.016,2.6)
cutbox(FB,FRO,7.425,8.375,7.93,8.22,F0+E,F0+2.35); B.glassdoor(FRO,7.44,8.2,.92,95,F0+.05,2.28)
# ---- stairs in the side wing: 20 steps of 17.35 cm, 1.4 m wide
X0,GO,RI,Y0,Y1=21.,.28,(F1-F0)/20,.27,1.67; XT=X0+19*GO; cutbox(FB,FRO,21.8,XT,.25,1.75,F1-.36,F1+.02)
for i in range(19): B.box(FRO,X0+i*GO,XT+.02,Y0,Y1,max(F0,F0+i*RI-.03),F0+(i+1)*RI-.03,'Clubhouse White'); B.box(FRO,X0+i*GO-.012,X0+(i+1)*GO+.02,Y0,Y1+.012,F0+(i+1)*RI-.03,F0+(i+1)*RI,'Stair Charcoal'); B.box(FRO,X0+i*GO-.008,X0+i*GO,Y0,Y1,F0+i*RI,F0+(i+1)*RI-.03,'Stair Charcoal')
B.box(FRO,21.76,21.8,.25,1.75,F1-.36,F1+.004,'Clubhouse White'); B.box(FRO,21.76,XT,1.75,1.79,F1-.36,F1-.004,'Clubhouse White'); B.box(FRO,XT,XT+.03,.25,1.75,F1-.36,F1-.004,'Clubhouse White')
B.rail(FRO,(X0+.1,1.71),(XT,1.71),(F0+RI,F1),'Steel',glass=True); B.rail(FRO,(21.78,1.77),(XT+.02,1.77),F1,'Steel',glass=True); B.rail(FRO,(21.78,.3),(21.78,1.77),F1,'Steel',glass=True)
# ---- back building: party hall, yoga, squash, and gym to table tennis
cutbox(BB,BAK,3.225,4.375,-.02,.27,F0+E,F0+2.55); B.glassdoor(BAK,3.24,.26,1.1,85,F0+.016,2.5)
cutbox(BB,BAK,SQ+.35,SQ+1.75,-.02,.27,F0+E,F0+2.15); cutbox('Squash Court',BAK,SQ+.35,SQ+1.75,.2,1.22,F0+.016,F0+2.15); B.lining(BAK,SQ+.35,SQ+1.75,0,1.2,F0+.004,F0+2.15,'Club Wall')
# ---- changing rooms under the pool
cutbox('Changing Rooms',PLN,-83.62,-83.3,41.796,43.003,F0+.015,F0+2.65)
# ---- wooden deck -> three steps -> roof garden -> three steps -> pool deck
cutbox(FB,FRO,19.6,19.95,2.2,3.7,RF+E,RF+.5); B.box(FRO,19.64,19.92,2.2,3.7,RF-.03,RF+.003,'Coping Stone'); cutbox(FB,FRO,-.35,0.,4.,5.65,RF+E,RF+.5); B.box(FRO,-.32,-.04,4.,5.65,RF-.03,RF+.003,'Coping Stone')
for t,z in((.6,.19),(.3,.345)): B.box(FRO,19.9,19.9+t,2.2,3.7,.02,z,'Coping Stone')
for t,z in((.6,.208),(.3,.354)): B.box(FRO,-.3-t,-.3,4.,5.65,.04,z,'Coping Stone')
# ground between the two club buildings (there was none below the upper path)
B.prism(PLN,[(-76.75,38.15),(-56.98,38.15),(-56.98,33.78),(-45.4,33.78),(-44.4,33.25),(-72.,50.2),(-73.5,51.1),(-76.75,50.3)],F0-.2,F0+.004,'Slate Strip')
# white bridge: openings with steps where the garden path crosses it, and on the second roof garden
_b=Vector((12.6,22.2)).normalized(); BRI=PLN@Matrix(((_b.x,-_b.y,0,-69.3),(_b.y,_b.x,0,28.6),(0,0,1,0),(0,0,0,1)))
for s0,s1 in((6.2,8.2),(19.6,21.4)):
    for q in(1,-1):
        ya,yb=sorted((q*.70,q*1.0)); cutbox('Roof Bridge',BRI,s0,s1,ya,yb,RF+.4315,RF+.87); ya,yb=sorted((q*.74,q*.95)); B.box(BRI,s0,s1,ya,yb,RF+.40,RF+.433,'Coping Stone')
        for t,z in((.64,RF+.143),(.32,RF+.287)): ya,yb=sorted((q*.94,q*(.95+t))); B.box(BRI,s0,s1,ya,yb,RF-.02,z,'Coping Stone')
        for x in(s0,s1): ya,yb=sorted((q*.75,q*.95)); B.box(BRI,x-.012,x+.012,ya,yb,RF+.42,RF+.852,'Clubhouse White')
cutbox('Clubhouse Rails',BRI,13.0,16.4,-.96,.96,.62,1.2)                                         # a railing of the path below came up through the bridge floor
# paved lane from the drop-off to the lower parking
B.prism(PLN,[(-62.6,23.4),(-46.1,23.4),(-46.1,27.6),(-62.6,27.6)],-6.6,-6.334,'Ramp Concrete')
B.rail(FRO,(20.,-.2),(31.2,-.2),.035); B.rail(FRO,(20.,3.92),(30.9,3.92),.035)
B.done('Clubhouse Doors and Stairs',next(c for c in bpy.data.collections if c.name.startswith('2.8.1')))
# ---- cars and people into the parking: open the low wall across the ramp
cutbox('Podium Edge',PLN,-46.4,-43.9,16.05,22.25,-3.62,-.62)
# ---- basketball court: way in through the flower bed in front of the gap in its wall
cutbox('Garden Walls',PLN,83.6,86.2,-54.3,-51.7,.006,.8); PM=bpy.data.meshes['Garden Walls'].materials; B=Build(); w_=next((m.name for m in PM if m and re.search('wall|concrete|stone|paint|green',m.name,re.I)),PM[0].name)
for x in(83.48,86.2): B.box(PLN,x,x+.12,-54.12,-51.88,-.02,.5,w_); B.box(PLN,x-.02,x+.14,-54.14,-51.86,.5,.55,'Coping Stone')
# ---- one piece of ground under gate plaza, lawn and the space below the pool, so there are no cracks between them
B.prism(PLN,[(-119,47.6),(-105,38),(-96,31.8),(-90,27.5),(-76.5,24.5),(-76.5,50.6),(-72.8,57.8),(-84,61.8),(-98,62.8),(-107,67.8)],-6.9,-6.60,'Lawn')
B.done('Ground under the Gate Lawn',next(c for c in bpy.data.collections if c.name.startswith('2.1 '))); print('WALLMAT',w_,[m.name for m in PM if m])
# ---- lower parking: opening from the drop-off road and a short ramp, 70 cm down over 5 m
for n_ in('Podium Edge','Podium Wall'): cutbox(n_,PLN,-46.7,-43.9,23.,28.,-7.2,-4.1)
B=Build(); o=len(B.v); XA,XB,ZA,ZB=-46.15,-41.2,-6.345,-7.04; B.v+=[tuple(PLN@Vector(p)) for p in((XA,23.,ZA),(XB,23.,ZB),(XB,28.,ZB),(XA,28.,ZA),(XA,23.,-7.3),(XB,23.,-7.3),(XB,28.,-7.3),(XA,28.,-7.3))]; k=B.mat('Ramp Concrete')
for q in((0,1,2,3),(4,5,1,0),(7,3,2,6),(4,0,3,7),(5,6,2,1)): B.f.append([o+i for i in q]); B.m.append(k)
for y in(22.8,28.): B.box(PLN,-46.1,-44.2,y,y+.2,-7.1,-3.95,'Old Concrete')
B.box(PLN,-46.1,-44.2,22.8,28.2,-4.12,-3.95,'Old Concrete'); B.done('Lower Parking Entrance',next(c for c in bpy.data.collections if c.name.startswith('2.1 ')))
for n_ in('Gate Plaza','Clubhouse Drop-off Road'):
    me=bpy.data.meshes[n_]; I=PLN.inverted(); L=[]
    for p in me.polygons:
        if p.normal.z>.9 and me.materials[p.material_index].name=='Slate Strip': q=[I@me.vertices[v].co for v in p.vertices]; L.append([tuple(round(c,1) for c in v[:2]) for v in q]+[round(q[0].z,2)])
    print('STRIPS',n_,L[:12])
# ---- security barrier on the entrance road, 28 m outside the gate
B=Build(); Z=-6.30; RB=PLN@Matrix.Translation((-119.6,-9.,Z)); B.box(RB,-.25,.25,-.2,.2,-.4,1.05,'Traffic Yellow' if 'Traffic Yellow' in bpy.data.materials else 'Clubhouse White'); B.box(RB,11.6,11.72,-.06,.06,-.4,.92,'Pergola Steel')
for i in range(23): B.box(RB,.1+i*.5,.6+i*.5,-.04,.04,.90,1.0,'Pipe Red' if i%2 else 'Goal White')
B.done('Road Barrier',next(c for c in bpy.data.collections if c.name.startswith('2.3 ')))
print('OPENINGS',NCUT,flush=True)
