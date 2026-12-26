# Corrections found in real photos and videos (Dec 2026): courts, fences, second play area, name sign, red walls, roof garden
import bmesh
say('fixes outside')
def rod(b,p,q,w,h,mat):
    """straight bar from p to q"""
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); s=d.cross(Vector((0,0,1))); s=s.normalized() if s.length>1e-4 else Vector((1,0,0)); u=s.cross(d).normalized(); s*=w/2; u*=h/2
    A=[p-s-u,p+s-u,p+s+u,p-s+u]; B=[v+(q-p) for v in A]; b.poly([tuple(v) for v in A],mat); b.poly([tuple(v) for v in reversed(B)],mat)
    for i in range(4): j=(i+1)%4; b.poly([tuple(A[i]),tuple(B[i]),tuple(B[j]),tuple(A[j])],mat)
def PLB(): b=MB(); b.frame((0,0),(COS40,SIN40),(-SIN40,COS40)); return b          # builder in the plan frame (same numbers as the master plan)
C25,C26,C27=[next(c for c in bpy.data.collections if c.name.startswith(k)) for k in('2.5 ','2.6 ','2.7 ')]
def acrylic(name,col,rough=.62):
    """painted sports floor: soft colour changes, dust, faint water stains"""
    g=mat(name); c=g.v('SCALE',tuple(col[:3]),s=g.rng(g.noise(.35,5),.3,.7,.88,1.10)); st=g.mul(g.rng(g.noise(.8,6,.62),.55,.70),.28); c=g.mix(st,c,tuple(v*1.35+.02 for v in col[:3])); dst=g.mul(g.rng(g.noise(.17,4),.52,.70),.16); c=g.mix(dst,c,(.30,.22,.15,1))
    return g.surf(g.bsdf(Base_Color=c,Roughness=g.rng(g.noise(1.4,4),.3,.7,rough-.08,rough+.10),Specular_IOR_Level=.35,Normal=g.bump(g.noise(240.,2),.22,.0012)),avg=tuple(col[:3]))
acrylic('Court Grey Green',srgb(106,120,99)); acrylic('Court Mint',srgb(126,194,148)); acrylic('Court Mint Band',srgb(92,148,110)); acrylic('Play Maroon',srgb(150,58,50),.8); acrylic('Play Light Blue',srgb(56,164,190),.8); acrylic('Play Dark Blue',srgb(44,62,128),.8); acrylic('Play Yellow',srgb(232,170,48),.8)
def steelpaint(name,col,rough=.42):
    g=mat(name); c=g.v('SCALE',tuple(col[:3]),s=g.rng(g.noise(1.2,4),.3,.7,.88,1.1)); rust=g.mul(g.rng(g.noise(7.,6,.7),.66,.74),.55); c=g.mix(rust,c,(.13,.055,.025,1)); return g.surf(g.bsdf(Base_Color=c,Roughness=g.m('ADD',g.mul(rust,.4),rough,True),Specular_IOR_Level=.45),avg=tuple(col[:3]))
steelpaint('Fence Blue',srgb(58,92,142)); steelpaint('Fence Navy',srgb(32,46,74)); steelpaint('Pergola Blue',srgb(66,98,138))
def netting(name,col,cover,mesh=None):
    """thin net: almost clear when you look straight through, thicker at flat angles"""
    g=mat(name); nn=g.n('ShaderNodeNewGeometry').outputs; cs=g.m('ABSOLUTE',g.v('DOT_PRODUCT',nn['Normal'],nn['Incoming'])); f=g.m('MINIMUM',g.m('DIVIDE',cover,g.m('MAXIMUM',cs,.02)),.82); d=g.n('ShaderNodeMixShader',{0:.4,1:g.n('ShaderNodeBsdfDiffuse',{'Color':(*col[:3],1)}).outputs[0],2:g.n('ShaderNodeBsdfTranslucent',{'Color':(*col[:3],1)}).outputs[0]}).outputs[0]
    return g.surf(g.n('ShaderNodeMixShader',{0:f,1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:d}).outputs[0])
netting('Net Dark',srgb(34,44,62),.17); netting('Net Blue',srgb(64,158,226),.16); netting('Net Roof',srgb(58,152,226),.055)
for n in('Basketball Court','Basketball Fence','Football Fence'):
    for o in find('^'+n+'$'): drop(o)
# ------------------------------------------------------------------ basketball: grey-green, mint keys, mint band
def ln_(b,x0,y0,x1,y1,z,w=.05,m='White Paint Line'):
    if abs(x1-x0)>abs(y1-y0): b.box(min(x0,x1),max(x0,x1),y0-w/2,y0+w/2,z,z+.003,m,skip='b')
    else: b.box(x0-w/2,x0+w/2,min(y0,y1),max(y0,y1),z,z+.003,m,skip='b')
def arc_(b,cx,cy,r,a0,a1,z,w=.05,n=40,m='White Paint Line'):
    P=[(math.cos(a0+(a1-a0)*i/n),math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    for p,q in zip(P,P[1:]): b.poly([(cx+p[0]*(r-w/2),cy+p[1]*(r-w/2),z),(cx+p[0]*(r+w/2),cy+p[1]*(r+w/2),z),(cx+q[0]*(r+w/2),cy+q[1]*(r+w/2),z),(cx+q[0]*(r-w/2),cy+q[1]*(r-w/2),z)],m)
b=PLB(); x0,x1,y0,y1=68.6,94.9,-70.,-54.8; cx,cy=(x0+x1)/2,(y0+y1)/2; b.box(x0,x1,y0,y1,0,.02,'Court Grey Green',skip='b'); X0,X1,Y0,Y1=x0+.9,x1-.9,y0+.7,y1-1.9; cy=(Y0+Y1)/2
for a,c in((X0,X0+5.2),(X1-5.2,X1)): b.box(a,c,cy-2.25,cy+2.25,.02,.0215,'Court Mint',skip='b')
n=48; b.poly([(cx+math.cos(i*2*math.pi/n)*1.8,cy+math.sin(i*2*math.pi/n)*1.8,.0215) for i in range(n)],'Court Mint'); b.box(x0+.1,x1-.1,Y1-.02,Y1+.93,.02,.0215,'Court Mint Band',skip='b')
for a in((X0,Y0,X1,Y0),(X0,Y1,X1,Y1),(X0,Y0,X0,Y1),(X1,Y0,X1,Y1),(cx,Y0,cx,Y1),(X0,cy-2.25,X0+5.2,cy-2.25),(X0,cy+2.25,X0+5.2,cy+2.25),(X0+5.2,cy-2.25,X0+5.2,cy+2.25),(X1-5.2,cy-2.25,X1,cy-2.25),(X1-5.2,cy+2.25,X1,cy+2.25),(X1-5.2,cy-2.25,X1-5.2,cy+2.25)): ln_(b,*a,.0225)
arc_(b,cx,cy,1.8,0,6.2832,.0245); arc_(b,X0+1.3,cy,5.9,-1.32,1.32,.0245); arc_(b,X1-1.3,cy,5.9,math.pi-1.32,math.pi+1.32,.0245); arc_(b,X0+5.2,cy,1.8,-math.pi/2,math.pi/2,.0245); arc_(b,X1-5.2,cy,1.8,math.pi/2,1.5*math.pi,.0245)
for s,x in((1,X0-.45),(-1,X1+.45)):                                         # black posts, clear boards with dark frames
    K='Black Trim'; b.box(x-.45,x+.45,cy-.35,cy+.35,0,.12,'Concrete Plain',skip='b'); b.cyl(x,cy,.1,3.25,.085,K,14); rod(b,(x,cy,3.15),(x+s*1.35,cy,3.4),.1,.1,K); rod(b,(x,cy,2.5),(x+s*1.3,cy,3.1),.06,.06,K); bx=x+s*1.42; b.box(bx-.012,bx+.012,cy-.86,cy+.86,2.94,3.92,'Rail Glass')
    for q in((cy-.9,cy-.84,2.9,3.96),(cy+.84,cy+.9,2.9,3.96),(cy-.9,cy+.9,2.9,2.96),(cy-.9,cy+.9,3.9,3.96)): b.box(bx-.03,bx+.03,*q,K)
    for q in((cy-.3,cy-.26,3.05,3.5),(cy+.26,cy+.3,3.05,3.5),(cy-.3,cy+.3,3.05,3.09),(cy-.3,cy+.3,3.46,3.5)): b.box(bx+s*.014,bx+s*.02,*q,'Goal White')
    n=20; rx=x+s*1.72; b.box(min(bx,bx+s*.12),max(bx,bx+s*.12),cy-.08,cy+.08,3.02,3.08,'Boom Orange')
    for i in range(n):
        a,c=[(math.cos(t),math.sin(t)) for t in(i*2*math.pi/n,(i+1)*2*math.pi/n)]; rod(b,(rx+a[0]*.23,cy+a[1]*.23,3.05),(rx+c[0]*.23,cy+c[1]*.23,3.05),.022,.022,'Boom Orange')
        for t,(r1,z1,r2,z2) in enumerate(((.23,3.05,.19,2.88),(.19,2.88,.15,2.72),(.15,2.72,.13,2.6))):
            for dr in(1,-1): f=(i+t*.5)*2*math.pi/n; h=f+dr*math.pi/n; rod(b,(rx+math.cos(f)*r1,cy+math.sin(f)*r1,z1),(rx+math.cos(h)*r2,cy+math.sin(h)*r2,z2),.006,.006,'Goal White')
put(b.mesh('Basketball Court'),C25)
def court_fence(name,x0,x1,y0,y1,h,post,net,wall=.0,step=3.05,rails=(.5,1.),gate=None):
    b=PLB(); C_=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for p,q in zip(C_,C_[1:]+C_[:1]):
        l=math.dist(p,q); n=round(l/step); ux,uy=(q[0]-p[0])/l,(q[1]-p[1])/l
        for i in range(n):
            a=(p[0]+ux*l*i/n,p[1]+uy*l*i/n); c=(p[0]+ux*l*(i+1)/n,p[1]+uy*l*(i+1)/n); isgate=gate and p==C_[gate[0]] and i==gate[1]; z0=wall
            if wall and not isgate: b.box(min(a[0],c[0])-abs(uy)*.1,max(a[0],c[0])+abs(uy)*.1,min(a[1],c[1])-abs(ux)*.1,max(a[1],c[1])+abs(ux)*.1,0,wall,'Sage Wall',skip='b')
            b.box(a[0]-.045,a[0]+.045,a[1]-.045,a[1]+.045,0 if isgate else z0,h,post)
            if isgate: rod(b,(*a,2.25),(*c,2.25),.05,.05,post); z0=2.25
            for f in rails: z=z0+(h-z0)*f; rod(b,(*a,z),(*c,z),.045,.045,post)
            if not isgate: rod(b,(*a,z0+.09),(*c,z0+.09),.04,.04,post)
            b.poly([(*a,z0+.09),(*c,z0+.09),(*c,h),(*a,h)],net)
    return put(b.mesh(name),C25)
court_fence('Basketball Fence',68.35,95.15,-70.2,-54.55,3.7,'Fence Blue','Net Dark',wall=.45,rails=(.36,.68,1.),gate=(2,3))
grassy('Turf',0.,(.062,.112,.020),1.2,.0,(50,2.4))
# ------------------------------------------------------------------ football: navy cage, blue net roof, drain along the side
court_fence('Football Fence',101.4,124.3,-61.6,-29.6,5.2,'Fence Navy','Net Dark',rails=(.33,.66,1.),gate=(3,5))
b=PLB(); x0,x1,y0,y1=101.4,124.3,-61.6,-29.6; nx,ny=12,16; H=lambda u,v:5.2-.55*(math.sin(math.pi*((u*3)%1))*.35+math.sin(math.pi*u)*.35)*math.sin(math.pi*min(1.,max(0.,v)))-.12*abs(math.sin(math.pi*v*4)); pt=lambda i,j:(x0+(x1-x0)*i/36,y0+(y1-y0)*j/32,H(i/36,j/32))
for i in range(36):
    for j in range(32): b.poly([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],'Net Roof')
for i in range(37):
    if i%12==0 and 0<i<36: [rod(b,pt(i,j),pt(i,j+1),.012,.012,'Black Trim') for j in range(32)]
for j in(8,16,24): [rod(b,pt(i,j),pt(i+1,j),.012,.012,'Black Trim') for i in range(36)]
for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): b.poly([(*p,4.35),(*q,4.35),(*q,5.2),(*p,5.2)],'Net Blue')      # blue net hangs down over the top of the cage
nr=b.mesh('Football Net Roof',True); put(nr,C25)
b=PLB(); b.box(123.62,124.1,-61.,-30.2,.0,.016,'Bench Stone',skip='b')
for i in range(440): y=-60.9+i*.069; b.box(123.70,124.02,y,y+.026,.012,.018,'Shaft Dark',skip='b')
put(b.mesh('Football Drain'),C25)
# ------------------------------------------------------------------ second play area beside basketball: maroon, light blue, yellow squares, blue pergola
def cut_plan(o,x0,x1,y0,y1,points=False):
    """remove everything of an object that stands inside a rectangle of the master plan"""
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); M=np.array(o.matrix_basis if not o.parent else o.parent.matrix_basis@o.matrix_basis); v=np.array([u.co for u in bm.verts]); w=v@M[:3,:3].T+M[:3,3]; px,py=W2P(w[:,0],w[:,1]); k=(px>x0)&(px<x1)&(py>y0)&(py<y1); n=int(k.sum())
    if n and points: bmesh.ops.delete(bm,geom=[u for u,i in zip(bm.verts,k) if i],context='VERTS')
    elif n: f=[q for q in bm.faces if all(k[u.index] for u in q.verts)]; bmesh.ops.delete(bm,geom=f,context='FACES')
    if n: bm.to_mesh(o.data); o.data.update()
    bm.free(); return n
R2=(57.15,68.3,-62.9,-52.9); print('   cleared for play area 2:',[(o.name,cut_plan(o,*R2,points=bool(o.modifiers))) for c in(C26,C27) for o in list(c.objects) if o.type=='MESH'],flush=True)
[cut_plan(o,66.1,68.05,-65.05,-53.3,points=bool(o.modifiers)) for c in(C26,C27) for o in list(c.objects) if o.type=='MESH']       # the long planter that stood there
b=PLB(); xa,xb,ya,yb=61.3,68.1,-62.7,-53.7; N_=36; U=lambda i:xa+(xb-xa)*i/N_; w1=lambda x:yb-1.1-1.5*math.sin((x-xa)/(xb-xa)*2.6+.4); w2=lambda x:yb-4.9-1.0*math.sin((x-xa)/(xb-xa)*3.4-1.2); w3=lambda x:yb-6.9-.9*math.sin((x-xa)/(xb-xa)*2.9+1.3)
for i in range(N_):
    p,q=U(i),U(i+1)
    for lo,hi,m in((w1,lambda x:yb,'Play Maroon'),(w2,w1,'Play Light Blue'),(w3,w2,'Play Dark Blue'),(lambda x:ya,w3,'Play Maroon')): b.poly([(p,lo(p),.035),(q,lo(q),.035),(q,hi(q),.035),(p,hi(p),.035)],m)
for x,y,a in((62.6,-56.7,.2),(64.4,-57.6,-.3),(66.3,-56.6,.5),(65.2,-59.5,.1),(63.2,-61.4,.3),(64.6,-61.7,-.2),(66.,-61.3,.6),(67.,-61.8,0.)): c_,s_=math.cos(a)*.27,math.sin(a)*.27; b.poly([(x-c_+s_,y-s_-c_,.038),(x+c_+s_,y+s_-c_,.038),(x+c_-s_,y+s_+c_,.038),(x-c_-s_,y-s_+c_,.038)],'Play Yellow')
b.box(xa-.12,xa,ya,yb,0,.05,'Coping Stone',skip='b'); b.box(xa,xb+.15,ya-.18,ya,0,.42,'Sage Wall',skip='b'); b.box(xa-.02,xb+.17,ya-.2,ya+.02,.42,.47,'Coping Stone',skip='b'); b.box(xb,xb+.18,ya,yb+.1,0,.42,'Sage Wall',skip='b'); b.box(xb-.02,xb+.2,ya,yb+.12,.42,.47,'Coping Stone',skip='b')
b.box(57.3,xa-.12,ya,yb,0,.03,'Path Cream',skip='b')                                                           # pale floor below the pergola
px0,px1=57.7,60.7; n=5
for i in range(n):
    y=ya+.35+(yb-ya-.7)*i/(n-1)
    for x in(px0,px1): b.box(x-.06,x+.06,y-.06,y+.06,0,2.75,'Pergola Blue',skip='b')
    b.box(px0-.35,px1+.35,y-.04,y+.04,2.75,2.9,'Pergola Blue')
for x in(px0,px1): b.box(x-.05,x+.05,ya+.05,yb-.05,2.62,2.75,'Pergola Blue')
for i in range(24): y=ya+.2+(yb-ya-.4)*i/23; b.box(px0-.3,px1+.3,y-.018,y+.018,2.9,2.97,'Pergola Blue')
for i in range(3): y=ya+1.3+i*2.9; b.box(58.1,58.62,y,y+1.9,.03,.47,'Bench Stone',skip='b'); b.box(58.05,58.67,y-.04,y+1.94,.44,.50,'Bench Stone')
put(b.mesh('Play Area 2'),C25,'Play Area 2 (blue pergola, benches)')
# ------------------------------------------------------------------ name at the gate: NORTHERNSKY in one line, CITY below SKY
light('Letter Silver Lit',(1,.80,.50,1),6.5,'facade_lights',base=srgb(222,224,226)); light('Letter Blue Lit',(.16,.36,1,1),7.,'facade_lights',base=srgb(30,64,168))
oN,oS=find('^Name Sign - NORTHERN$')[0],find('^Name Sign - SKY$')[0]; o0=oN.matrix_basis.translation.copy(); dx=(oS.matrix_basis.translation-o0)/4.; base_=lambda x,z:o0+dx*(x-24.75)+Vector((0,0,z-2.30)); R_=oN.matrix_basis.to_3x3().normalized()
for o in find('^Name Sign - (NORTHERN|SKY|CITY)$'): drop(o)
def letters(txt,x0,x1,z,cap,m,bold=0.,depth=.06):
    """raised letters that fill x0..x1 and stand on height z"""
    cu=bpy.data.curves.new('t','FONT'); cu.body=txt; cu.size=1.; cu.extrude=depth/2; cu.offset=bold; cu.space_character=1.06; cu.font=bpy.data.fonts.load('C:/Windows/Fonts/bahnschrift.ttf',check_existing=True); to=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(to); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(to); bpy.data.curves.remove(cu)
    v=np.array([p.co for p in me.vertices]); lo,hi=v.min(0),v.max(0); v[:,0]=(v[:,0]-lo[0])/(hi[0]-lo[0])*(x1-x0); v[:,1]=(v[:,1]-lo[1])/(hi[1]-lo[1])*cap; me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.materials.clear(); me.materials.append(bpy.data.materials[m]); me.name='Name '+txt; o=put(me,oC,f'Name Sign - {txt}'); o.matrix_basis=Matrix.Translation(base_(x0,z))@R_.to_4x4(); return o
oC=next(c for c in bpy.data.collections if c.name.startswith('2.3 ')); letters('NORTHERN',23.15,28.25,2.02,.66,'Letter Silver Lit',.012); letters('SKY',28.36,30.05,2.02,.66,'Letter Blue Lit',-.004); letters('CITY',28.36,30.05,1.12,.66,'Letter Blue Lit',-.004)
for o in find('^Name Sign - Logo$'): o.data.materials.clear(); o.data.materials.append(bpy.data.materials['Letter Blue Lit'])
# ------------------------------------------------------------------ sky garden walls: more orange, like the real paint
for n in bpy.data.materials['Red Paint'].node_tree.nodes:
    if n.type=='MIX' and len(n.inputs)>7 and not n.inputs[6].links and abs(n.inputs[6].default_value[0]-srgb(146,44,38)[0])<.01: n.inputs[6].default_value=srgb(158,45,22); print('   red walls recoloured',flush=True)
# ------------------------------------------------------------------ roof: beige tiles, planting strip all round, clear corrugated sheets, open light wells
FH_,NF_=3.05,29; ROOF_=NF_*FH_; HX_,HY_,CX_,CY_=20.6,17.4,12.05,11.55; L__=math.hypot(HX_-CX_,HY_-CY_)
def holed(b,outer,holes,z0,z1,top,bot,side):
    """flat slab with openings"""
    from mathutils.geometry import tessellate_polygon
    P=[outer]+holes; A=[p for q in P for p in q]
    for t in tessellate_polygon([[Vector((*p,0)) for p in q] for q in P]):
        a,c,d=[A[i] for i in t]
        if (c[0]-a[0])*(d[1]-a[1])-(c[1]-a[1])*(d[0]-a[0])<0: c,d=d,c
        b.poly([(*a,z1),(*c,z1),(*d,z1)],top); b.poly([(*d,z0),(*c,z0),(*a,z0)],bot)
    for q in holes:
        for p,r in zip(q,q[1:]+q[:1]): b.poly([(*p,z0),(*p,z1),(*r,z1),(*r,z0)],side); 
def quad4(P):
    """the same outline in all four quarters"""
    o=[]
    for sx in(1,-1):
        for sy in(1,-1): q=[(sx*x,sy*y) for x,y in P]; o.append(q if sx*sy>0 else q[::-1])
    return o
ar=lambda r,a0,a1,n=10:[(r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
a1_,a2_=math.asin(3.5/6.25),math.acos(2.8/6.25); WR=[(8.3,3.5),(8.3,6.6),(2.8,6.6)]+ar(6.25,a2_,a1_)
rf=bpy.data.meshes['Roof']; bm=bmesh.new(); bm.from_mesh(rf); ix={m.name:i for i,m in enumerate(rf.materials)}; dl=[f for f in bm.faces if len(f.verts)==8 and f.material_index in(ix['Roof Tile'],ix['Soffit']) and f.calc_area()>500]; print('   old roof slab faces',len(dl)); bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(rf); bm.free()
b=MB(); b.frame((0,0),(1,0),(0,1)); oc=[(HX_-.15,-(CY_-.1)),(HX_-.15,CY_-.1),(CX_-.1,HY_-.15),(-(CX_-.1),HY_-.15),(-(HX_-.15),CY_-.1),(-(HX_-.15),-(CY_-.1)),(-(CX_-.1),-(HY_-.15)),(CX_-.1,-(HY_-.15))]
g=mat('Roof Beige Tile'); d_=g.v('MULTIPLY',srgb(206,180,142)[:3],g.mix(.65,(1,1,1,1),g.v('MULTIPLY',g.two('dirty_concrete','Diffuse',2.6),tuple(1/tmean('dirty_concrete'))))); tl=g.n('ShaderNodeTexBrick',{'Vector':g.sc(1.,math.radians(40)),'Color1':(1,1,1,1),'Color2':(.92,.92,.92,1),'Mortar':(.62,.60,.56,1),'Scale':1.,'Mortar Size':.006,'Brick Width':.4,'Row Height':.4},offset=0.); g.surf(g.bsdf(Base_Color=g.v('MULTIPLY',d_,tl.outputs[0]),Roughness=.72,Normal=g.bump(tl.outputs[1],-.3,.003)),avg=srgb(206,180,142)[:3])
STW=[[(-1.45,13.2),(1.45,13.2),(1.45,16.9),(-1.45,16.9)],[(-1.45,-16.9),(1.45,-16.9),(1.45,-13.2),(-1.45,-13.2)]]                 # stair openings
holed(b,oc,quad4(WR)+STW,ROOF_-.15,ROOF_+.03,'Roof Beige Tile','Soffit','White Paint')
for q in quad4(WR):                                                             # low wall round each light well
    c_=(sum(p[0] for p in q)/len(q),sum(p[1] for p in q)/len(q))
    for p,r in zip(q,q[1:]+q[:1]):
        l=math.dist(p,r); 
        if l<.02: continue
        nx_,ny_=(r[1]-p[1])/l*.12,-(r[0]-p[0])/l*.12; Q=[p,(p[0]+nx_,p[1]+ny_),(r[0]+nx_,r[1]+ny_),r]; b.prism(Q,ROOF_,ROOF_+1.0,'White Paint')
FC={'NE':((0,HY_),(1,0),(0,-1)),'SW':((0,-HY_),(1,0),(0,1)),'SE':((HX_,0),(0,1),(-1,0)),'NW':((-HX_,0),(0,1),(1,0))}; RP=[]; rr=random.Random(12)
def crn(sx,sy): return ((sx*CX_,sy*HY_),(sx*(HX_-CX_)/L__,-sy*(HY_-CY_)/L__),(-sx*(HY_-CY_)/L__,-sy*(HX_-CX_)/L__))
def trough(O,S,D,m,s0,s1):
    b.frame(O,S,D,m); b.box(s0,s1,1.02,1.12,ROOF_,ROOF_+.52,'Olive Paint',skip='b'); b.box(s0,s1,1.0,1.14,ROOF_+.52,ROOF_+.56,'Coping Stone'); b.box(s0,s1,.22,1.02,ROOF_+.02,ROOF_+.47,'Planter Soil',skip='b')
    for e in(s0,s1-.1): b.box(e,e+.1,.22,1.1,ROOF_,ROOF_+.52,'Olive Paint',skip='b')
    s=s0+.3
    while s<s1-.2: p=b.M@Vector((s,rr.uniform(.45,.8),ROOF_+.42)); RP.append((tuple(p),rr.uniform(0,6.28),rr.uniform(.75,1.2),rr.choice((0,0,0,1,1,2)))); s+=rr.uniform(.36,.62)
for f,(O,S,D) in FC.items():
    for m in(1,-1): trough(O,S,D,m,2.2 if f in('NE','SW') else .0,(CX_ if f in('NE','SW') else CY_)-.45)
for sx,sy in((-1,1),(1,1),(1,-1),(-1,-1)): trough(*crn(sx,sy),1,.55,L__-.55)
rs=b.mesh('Roof Garden')
g=mat('Canopy Sheet'); wv=g.m('SINE',g.mul(W_axis(g,-40.),52.)); dirt=g.rng(g.noise(.9,6),.40,.72,.0,.5); c=g.mix(dirt,(.80,.83,.82,1),(.36,.33,.26,1)); s_=g.n('ShaderNodeMixShader',{0:.55,1:g.bsdf(Base_Color=c,Roughness=.35,Normal=g.bump(wv,.8,.015)),2:g.n('ShaderNodeBsdfTranslucent',{'Color':c}).outputs[0]}).outputs[0]; g.surf(g.n('ShaderNodeMixShader',{0:.72,1:g.n('ShaderNodeBsdfTransparent',{'Color':(.9,.94,.93,1)}).outputs[0],2:s_}).outputs[0])
GPL=bpy.data.collections['Garden Plants']; pk=lambda n:next(o.data for o in GPL.objects if o.data.name==n)
def yellowgreen(src,name,t):
    me=pk(src).copy(); me.name=name
    for i,m in enumerate(me.materials):
        if m:
            k=m.copy(); me.materials[i]=k
            if 'leafed' in k: del k['leafed']
    leafmat(me,'^(?!.*[Bb]ark)',t,trans=.45,var=.18,hv=.025); return me
YG=[yellowgreen('Real Hedge Bush Light','Roof Hedge Yellow',(.430,.440,.055)),yellowgreen('Real Shrub A','Roof Shrub Yellow',(.350,.400,.055)),yellowgreen('Real Hedge Bush','Roof Hedge Green',(.190,.270,.050))]; LYG=library('Roof Garden Plants',YG)
TW={}
for q in 'ABC':
    e=next(o for o in bpy.data.objects if o.type=='EMPTY' and o.name.startswith(f'TOWER {q} - MOVE')); c=bpy.data.collections[f'TOWER {q}']; TW[q]=(e,c); rc=next(k for k in c.children if k.name==f'{q}3 Roof'); o=put(rs,rc,('' if q=='A' else f'Tower {q} - ')+'Roof Floor and Planting Strips'); o.parent=e
    o=scatter(f'Tower {q} - Roof Garden Plants',[p for p,_,_,_ in RP],[r for _,r,_,_ in RP],[s for _,_,s,_ in RP],[k for _,_,_,k in RP],LYG,rc,False); o.parent=e
print('   roof plants',len(RP),'x 3',flush=True)
