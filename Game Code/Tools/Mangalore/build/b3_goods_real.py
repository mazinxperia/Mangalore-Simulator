"""Shop back walls rendered from real 3D shelves (replaces the flat painting of b2_goods.py).
blender -b --factory-startup -P b3_goods_real.py -- 0 1 ...   renders those tiles (0..7)
blender -b --factory-startup -P b3_goods_real.py -- join      packs them into tex/T_MG_Goods2_D/N/M.png
Optional work=<folder> for the single tiles (default: temp folder).
Scene: x 0..2.5 (repeats), z 0..2.5, shelf front y=0, back wall y=0.45, camera looks to +y.
Normal map is DirectX style (green points DOWN), as Unreal wants it. M: R=AO, G=roughness, B=depth."""
import bpy,bmesh,sys,os,math,zlib,struct,tempfile,time
import numpy as np
from mathutils import Vector,Matrix,noise

ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
WORK=next((a[5:] for a in ARGS if a.startswith('work=')),os.path.join(tempfile.gettempdir(),'mg_goods2'))
OUT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','SourceFiles','Mangalore','tex'))
os.makedirs(WORK,exist_ok=True)
W=2.5; RES=1024; BACK=0.45
rg=np.random.default_rng(1)
U=lambda a,b:float(rg.uniform(a,b))
def pick(seq): return seq[int(rg.integers(len(seq)))]

def write_png(path,a):
    h,w,_=a.shape
    raw=b''.join(b'\0'+a[y].tobytes() for y in range(h))
    ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
def read_png(path):
    im=bpy.data.images.load(path); w,h=im.size
    a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return (a.reshape(h,w,4)[::-1,:,:3]*255+.5).astype(np.uint8)

# ---------------------------------------------------------------- invented labels
FONT=dict(A='01110 10001 10001 11111 10001 10001 10001',E='11111 10000 10000 11110 10000 10000 11111',
 I='11111 00100 00100 00100 00100 00100 11111',O='01110 10001 10001 10001 10001 10001 01110',
 U='10001 10001 10001 10001 10001 10001 01110',K='10001 10010 10100 11000 10100 10010 10001',
 M='10001 11011 10101 10101 10001 10001 10001',N='10001 11001 11001 10101 10011 10011 10001',
 R='11110 10001 10001 11110 10100 10010 10001',S='01111 10000 10000 01110 00001 00001 11110',
 T='11111 00100 00100 00100 00100 00100 00100',L='10000 10000 10000 10000 10000 10000 11111',
 V='10001 10001 10001 10001 01010 01010 00100',D='11110 10001 10001 10001 10001 10001 11110',
 P='11110 10001 10001 11110 10000 10000 10000',H='10001 10001 10001 11111 10001 10001 10001')
FONT={k:np.array([[int(c) for c in r] for r in v.split()],bool) for k,v in FONT.items()}
def word():
    n=int(rg.integers(3,7)); v='AEIOU'; c='KMNRSTLVDPH'; s=int(rg.integers(2))
    return ''.join(pick(v if (i+s)%2 else c) for i in range(n))
# muted printed inks (sRGB)
INK=[(224,220,208),(232,228,214),(170,44,38),(150,34,40),(214,168,40),(222,186,70),(38,70,128),(52,96,150),
     (46,108,62),(92,128,52),(196,104,36),(112,52,42),(40,44,52),(128,60,104),(60,128,128),(208,200,180)]
LIGHT=[c for c in INK if sum(c)>430]; DARK=[c for c in INK if sum(c)<=430]
def blk(a,x0,y0,x1,y1,c):
    a[max(0,int(y0)):max(0,int(y1)),max(0,int(x0)):max(0,int(x1))]=c
def text(a,s,x,y,w,h,c):
    g=np.concatenate([np.pad(FONT[ch],((0,0),(0,1))) for ch in s],1)[:,:-1]
    hh,ww=g.shape; w=min(w,h*ww/hh*1.25); W_,H_=int(w),int(h)
    if W_<4 or H_<4: return
    gp=np.pad(g.astype(np.float32),1)
    fy=(np.arange(H_)+.5)*hh/H_+.5; fx=(np.arange(W_)+.5)*ww/W_+.5
    iy=np.minimum(fy.astype(int),hh); ix=np.minimum(fx.astype(int),ww); ty=(fy-iy)[:,None]; tx=fx-ix
    m=((gp[iy][:,ix]*(1-tx)+gp[iy][:,ix+1]*tx)*(1-ty)+(gp[iy+1][:,ix]*(1-tx)+gp[iy+1][:,ix+1]*tx)*ty)>.47
    x=int(x-W_/2); y=int(y); sub=a[y:y+H_,x:x+W_]
    if sub.shape[:2]==m.shape: sub[m]=c
def disc(a,cx,cy,rx,ry,c):
    yy,xx=np.ogrid[:a.shape[0],:a.shape[1]]
    a[((xx-cx)/rx)**2+((yy-cy)/ry)**2<=1]=c
CELL=256; NC=8
def make_label(kind):
    a=np.zeros((CELL,CELL,3),np.uint8)
    bg=pick(INK); a[:]=bg
    light=sum(bg)>430; fg=pick(DARK if light else LIGHT); ac=pick([c for c in INK if c!=bg and c!=fg])
    st=int(rg.integers(5))
    if kind=='med':
        bg=(204,202,190); a[:]=bg; fg=pick([(38,70,128),(46,108,62),(150,34,40),(40,44,52),(60,128,128)]); ac=pick([(52,96,150),(170,44,38),(46,108,62),(214,168,40),(128,60,104),(60,128,128)])
        blk(a,0,U(150,190),CELL,U(196,225),ac); text(a,word(),128,48,210,44,fg); text(a,word()+' '.replace(' ',''),128,108,130,20,(90,90,90))
        for i in range(2): blk(a,40,232+i*9,U(120,210),236+i*9,(120,120,120))
        return a
    if st==0: blk(a,0,0,CELL,78,ac)
    elif st==1:
        yy,xx=np.ogrid[:CELL,:CELL]; a[(yy+np.sin(xx/40+U(0,6))*26)>U(150,185)]=ac
    elif st==2: disc(a,128,150,U(95,125),U(70,90),ac)
    elif st==3:
        for i in range(0,CELL,48): blk(a,i,0,i+20,CELL,ac)
        blk(a,18,30,238,130,bg)
    # brand word on a plate
    plate=pick(LIGHT) if rg.random()<.6 else pick(DARK); tc=pick(DARK) if sum(plate)>430 else pick(LIGHT)
    py=U(26,52); blk(a,26,py,230,py+66,plate); text(a,word(),128,py+10,188,46,tc)
    text(a,word(),128,py+80,120,18,fg if st!=3 else tc)
    # simple picture
    pk=int(rg.integers(4)); cx=U(100,156); cy=U(178,200)
    if pk==0:
        for i in range(9): disc(a,cx+U(-55,55),cy+U(-18,20),U(16,27),U(14,24),pick([(196,120,40),(214,168,40),(150,60,34),(110,130,50)]))
    elif pk==1: disc(a,cx,cy,52,40,(228,222,204)); disc(a,cx,cy,40,30,ac); disc(a,cx-12,cy-9,13,9,(232,230,216))
    elif pk==2:
        for i in range(-2,3): disc(a,cx+i*24,cy-abs(i)*9,11,34,(78,122,58))
    else:
        for i in range(3): blk(a,cx-62,cy-22+i*18,cx+62-i*24,cy-12+i*18,fg)
    for i in range(2): blk(a,30,232+i*8,U(100,200),235+i*8,fg)
    blk(a,190,224,232,248,(228,226,216))
    for i in range(194,228,5): blk(a,i,228,i+int(rg.integers(1,4)),244,(30,30,30))
    return a
def make_atlas(kind,name):
    A=np.zeros((CELL*NC,CELL*NC,3),np.uint8)
    for j in range(NC):
        for i in range(NC): A[j*CELL:(j+1)*CELL,i*CELL:(i+1)*CELL]=make_label(kind)
    p=os.path.join(WORK,name+'.png'); write_png(p,A)
    return bpy.data.images.load(p)
def cell_uv(k,u,v):
    """label cell k, u left..right, v bottom..top, both 0..1"""
    i,j=k%NC,(k//NC)%NC
    return ((i+.004+u*.992)/NC, 1-(j+1-.004-v*.992)/NC)

# ---------------------------------------------------------------- materials
MATS={}; PASS=[]          # PASS: (material, shader output, roughness)
def srgb(c): return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in c)
def mat(key,color=(128,128,128),rough=.6,metal=0.,img=None,mott=0.,mscale=30.,bump=0.,bscale=200.,dust=0.,alpha=1.,spec=.5,coat=0.):
    if key in MATS: return MATS[key]
    m=bpy.data.materials.new(key); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); o=next(n for n in N if n.type=='OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat
    def math_(op,a,c):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,c)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def mix(a,c,f,blend='MIX'):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=blend
        for sock,v in ((n.inputs[0],f),(n.inputs[6],a),(n.inputs[7],c)):
            if isinstance(v,(int,float)): sock.default_value=v
            elif isinstance(v,tuple): sock.default_value=(*v,1)
            else: L.new(v,sock)
        return n.outputs[2]
    if img:
        t=N.new('ShaderNodeTexImage'); t.image=img; t.extension='EXTEND'; col=t.outputs[0]
    else:
        col=srgb(color)
    # world noise that repeats every W in x
    geo=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sx.inputs[0])
    ang=math_('MULTIPLY',sx.outputs[0],2*math.pi/W); cx=N.new('ShaderNodeCombineXYZ')
    L.new(math_('MULTIPLY',math_('COSINE',ang,0),W/(2*math.pi)),cx.inputs[0])
    L.new(math_('ADD',math_('MULTIPLY',math_('SINE',ang,0),W/(2*math.pi)),sx.outputs[1]),cx.inputs[1])
    L.new(sx.outputs[2],cx.inputs[2])
    def nz(scale,detail=4):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
        L.new(cx.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
    if mott>0:
        f=math_('ADD',math_('MULTIPLY',math_('SUBTRACT',nz(mscale),.5),mott*3),1.0)
        v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'
        if isinstance(col,tuple): v.inputs[0].default_value=col
        else: L.new(col,v.inputs[0])
        L.new(f,v.inputs['Scale']); col=v.outputs[0]
    if dust>0:
        f=math_('MULTIPLY',math_('MAXIMUM',math_('SUBTRACT',nz(7,8),.42),0),dust*4)
        col=mix(col,srgb((150,132,108)),math_('MINIMUM',f,.75))
    if isinstance(col,tuple): b.inputs['Base Color'].default_value=(*col,1)
    else: L.new(col,b.inputs['Base Color'])
    if bump>0:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=bump
        L.new(nz(bscale,2),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    surf=b.outputs[0]
    if alpha<1:
        tr=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.45
        L.new(math_('ADD',math_('MULTIPLY',lw.outputs['Facing'],1-alpha),alpha),ms.inputs[0])
        L.new(tr.outputs[0],ms.inputs[1]); L.new(surf,ms.inputs[2]); surf=ms.outputs[0]
    L.new(surf,o.inputs['Surface'])
    MATS[key]=m; PASS.append((m,surf,rough,alpha))
    return m
def paint(c,rough=.55,**k): return mat('p%d_%d_%d_%d'%(*c,int(rough*100))+str(sorted(k.items())),c,rough,**k)

# ---------------------------------------------------------------- mesh helpers
ROOT=[]
def obj(me,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),wrap=True):
    o=bpy.data.objects.new(me.name,me); o.location=loc; o.rotation_euler=rot; o.scale=scale
    bpy.context.scene.collection.objects.link(o); ROOT.append((o,wrap)); return o
def mesh(name,verts,faces,mats,uvs=None,fmat=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces)
    for m in (mats if isinstance(mats,list) else [mats]): me.materials.append(m)
    if fmat: me.polygons.foreach_set('material_index',np.array(fmat,np.int32))
    if uvs:
        l=me.uv_layers.new()
        l.data.foreach_set('uv',np.array([c for f in uvs for p in f for c in p],np.float32))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    me.update(); return me
def box_mesh(w,d,h,m,bev=.004,label=None,seg=2):
    """origin at the bottom middle; front (-y) carries label cell"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*w,v.co.y*d,(v.co.z+.5)*h))
    if bev>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,w*.3,d*.3,h*.3),segments=seg,affect='EDGES',profile=.5)
    bm.normal_update()
    if label is not None:
        uv=bm.loops.layers.uv.new()
        for f in bm.faces:
            n=f.normal
            for lp in f.loops:
                p=lp.vert.co
                if n.y<-.6: q=cell_uv(label,p.x/w+.5,p.z/h)
                elif abs(n.x)>.6: q=cell_uv(label,.02+.09*(p.y/d+.5),p.z/h)
                else: q=cell_uv(label,p.x/w+.5,.01+.03*(p.y/d+.5))
                lp[uv].uv=q
    me=bpy.data.meshes.new('box'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.set_sharp_from_angle(angle=math.radians(50))
    return me
def box(x,y,z,w,d,h,m,rot=(0,0,0),bev=.004,label=None,wrap=True):
    return obj(box_mesh(w,d,h,m,bev,label),(x,y,z),rot,wrap=wrap)
def lathe(prof,mats,seg=28,label=None,lz=(0,1),ribs=0,jit=0.):
    """prof: list of (r,z,material index). label: atlas cell wrapped on faces of material 1 (front = -y)"""
    V=[];F=[];FM=[];UV=[]
    for r,z,_ in prof:
        for s in range(seg):
            a=-math.pi/2+2*math.pi*s/seg-math.pi
            rr=r*(1+(ribs*(s%2)))*(1+jit*math.sin(a*3+z*40))
            V.append((rr*math.cos(a),rr*math.sin(a),z))
    for i in range(len(prof)-1):
        for s in range(seg):
            a,b=i*seg+s,i*seg+(s+1)%seg
            F.append((a,b,b+seg,a+seg)); FM.append(prof[i][2])
            if label is not None:
                # front half of the turn shows the label once
                u0=(s/seg-.25)*2; u1=((s+1)/seg-.25)*2
                f=lambda u: min(1,max(0,u))
                v0=(prof[i][1]-lz[0])/(lz[1]-lz[0]); v1=(prof[i+1][1]-lz[0])/(lz[1]-lz[0])
                UV.append([cell_uv(label,f(u0),f(v0)),cell_uv(label,f(u1),f(v0)),cell_uv(label,f(u1),f(v1)),cell_uv(label,f(u0),f(v1))])
    F.append(tuple(range(seg))[::-1]); FM.append(prof[0][2]); F.append(tuple(range((len(prof)-1)*seg,len(prof)*seg))); FM.append(prof[-1][2])
    if label is not None: UV+= [[(0,0)]*seg]*2
    me=mesh('lathe',V,F,mats,UV if label is not None else None,FM,smooth=True)
    me.set_sharp_from_angle(angle=math.radians(40))
    return me
def grid_mesh(name,nx,nz,fn,m,uvfn=None,smooth=True):
    V=[fn(i/nx,j/nz) for j in range(nz+1) for i in range(nx+1)]
    F=[];UV=[]
    for j in range(nz):
        for i in range(nx):
            a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
            if uvfn: UV.append([uvfn(i/nx,j/nz),uvfn((i+1)/nx,j/nz),uvfn((i+1)/nx,(j+1)/nz),uvfn(i/nx,(j+1)/nz)])
    return mesh(name,V,F,m,UV if uvfn else None,smooth=smooth)
def tube(pts,r,m,seg=8,wrap=True):
    V=[];F=[];n=len(pts)
    for i,p in enumerate(pts):
        p=Vector(p); t=(Vector(pts[min(i+1,n-1)])-Vector(pts[max(i-1,0)])).normalized()
        a=t.orthogonal().normalized() if i==0 else (a-t*a.dot(t)).normalized(); b=t.cross(a)
        V+=[p+(a*math.cos(2*math.pi*s/seg)+b*math.sin(2*math.pi*s/seg))*r for s in range(seg)]
    for i in range(n-1):
        for s in range(seg): F.append((i*seg+s,i*seg+(s+1)%seg,(i+1)*seg+(s+1)%seg,(i+1)*seg+s))
    return obj(mesh('tube',V,F,m,smooth=True),wrap=wrap)
def blob(rx,ry,rz,m,sub=3,lump=.05,fn=None):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    off=Vector((U(0,50),U(0,50),U(0,50)))
    for v in bm.verts:
        p=v.co.copy(); k=1+lump*noise.noise(p*1.7+off)*2
        if fn: p=fn(p)
        v.co=Vector((p.x*rx*k,p.y*ry*k,p.z*rz*k))
    me=bpy.data.meshes.new('blob'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return me

# ---------------------------------------------------------------- fittings
def backwall(c,dust=.5):
    m=mat('wall',c,.9,mott=.06,mscale=3,bump=.002,bscale=60,dust=dust)
    obj(mesh('wall',[(-3,BACK,-.3),(5.5,BACK,-.3),(5.5,BACK,2.8),(-3,BACK,2.8)],[(0,1,2,3)],m),wrap=False)
def wood(c=(122,92,62)): return mat('wood%d'%c[0],c,.62,mott=.22,mscale=14,bump=.0006,bscale=90,dust=.45)
def steel(c=(150,150,146)): return mat('steel%d'%c[0],c,.45,.75,mott=.08,mscale=9,dust=.5)
def board(z,m,th=.028,y0=0.,y1=BACK-.01):
    """shelf whose TOP is at z"""
    box(1.25,(y0+y1)/2,z-th,8.0,y1-y0,th,m,bev=.004,wrap=False)
POSTS=[]
def uprights(m,xs=(0.0,1.25),w=.032,y=.015):
    POSTS[:]=[(x,w) for x in xs]
    for x in xs: box(x,y-.004,0,w,.03,W,m,bev=.003)
def bays():
    if not POSTS: return [(U(0,.05),W)]
    xs=[p[0] for p in POSTS]+[POSTS[0][0]+W]; h=POSTS[0][1]/2+.008
    return [(xs[i]+h,xs[i+1]-h) for i in range(len(POSTS))]
def fill_row(gen,gap=(.004,.02),miss=.05):
    """gen(x,room) places something whose left edge is x and returns its width; fills each bay between posts."""
    for x,end in bays():
        x+=U(0,.015)
        while end-x>.045:
            if rg.random()<miss: x+=U(.04,.11); continue
            x+=gen(x,end-x)+U(*gap)

# ---------------------------------------------------------------- goods
ATL={}
def lab_mat(kind,rough):
    return mat(f'lab_{kind}_{int(rough*100)}',rough=rough,img=ATL[kind],mott=.05,mscale=11,dust=.12,spec=.35)
def cartons(z,clear,kind='lab',wr=(.07,.17),hr=(.45,.85),stack=.25,depth=(.07,.16)):
    m=lab_mat(kind,.5)
    def g(x,room):
        w=min(U(*wr),room); h=clear*U(*hr); d=U(*depth); k=int(rg.integers(64)); n=int(rg.choice([1,1,2,3]))
        n=max(1,min(n,int(room/(w+.004))))
        me=box_mesh(w,d,h,m,.005,k)
        lying=rg.random()<stack and h<clear*.5
        for i in range(n):
            xx=x+w/2+i*(w+.003); y=U(.012,.05)+d/2
            obj(me,(xx,y,z),(0,0,U(-.07,.07)))
            obj(me,(xx+U(-.01,.01),min(y+d+.03,BACK-d/2),z),(0,0,U(-.1,.1)))
            if h*2<clear*.95 and rg.random()<.6: obj(me,(xx+U(-.008,.008),y+U(0,.02),z+h+.001),(0,0,U(-.12,.12)))
        return n*(w+.003)
    fill_row(g,miss=.04)
def pouch_mesh(w,h,d,m,k,wr=.006):
    off=(U(0,9),U(0,9))
    def fn(u,v):
        e=(math.sin(math.pi*min(max(u,.001),.999)))**.5*(math.sin(math.pi*min(max(v*.9+.05,0),1)))**.6
        n=noise.noise(Vector((u*4+off[0],v*5+off[1],0)))
        return ((u-.5)*w*(1-.07*math.sin(math.pi*v)),-d*e-n*wr*e, v*h)
    return grid_mesh('pouch',10,14,fn,m,lambda u,v:cell_uv(k,u,v))
def pouches(z,clear,wr=(.1,.17),hr=(.5,.8)):
    m=lab_mat('lab',.28)
    def g(x,room):
        w=min(U(*wr),room); h=clear*U(*hr); me=pouch_mesh(w,h,.035,m,int(rg.integers(64)),.012)
        for i in range(int(rg.integers(1,3))):
            obj(me,(x+w/2+U(-.01,.01),.045+i*.075,z),(U(-.1,.04),U(-.05,.05),U(-.15,.15)))
        return w
    fill_row(g,miss=.04)
LIQ=[((168,116,30),.12),((196,150,36),.12),((96,52,24),.12),((44,28,22),.1),((158,52,26),.2),((120,130,40),.2),((214,208,190),.35),
     ((52,110,70),.12),((200,110,30),.15),((60,88,140),.3),((150,40,50),.25),((208,190,120),.3)]
def bottle_mesh(h,r,liq,rough,cap,label,kind='bottle'):
    mats=[paint(liq,rough,coat=.3,mott=.1,mscale=25),lab_mat('lab',.4),paint(cap,.35)]
    if kind=='bottle':
        lz=(h*.18,h*.56)
        p=[(r*.8,0,0),(r,h*.04,0),(r*.96,h*.17,0),(r*1.012,lz[0],1),(r*1.012,lz[1],0),(r*.96,h*.57,0),(r,h*.64,0),(r*.72,h*.74,0),(r*.34,h*.83,0),(r*.33,h*.9,2),(r*.42,h*.905,2),(r*.42,h,2),(r*.3,h*1.004,2)]
    elif kind=='pickle':
        lz=(h*.2,h*.66)
        p=[(r*.85,0,0),(r,h*.05,0),(r*1.012,lz[0],1),(r*1.012,lz[1],0),(r,h*.74,0),(r*.76,h*.84,2),(r*.84,h*.85,2),(r*.84,h*.99,2),(r*.7,h,2)]
    else:   # shampoo: shoulder and flip cap
        lz=(h*.14,h*.66)
        p=[(r*.86,0,0),(r,h*.05,0),(r*1.015,lz[0],1),(r*1.015,lz[1],0),(r*.96,h*.74,0),(r*.6,h*.83,2),(r*.55,h*.85,2),(r*.5,h,2),(r*.3,h*1.005,2)]
    return lathe(p,mats,24,label,lz)
CAPS=[(150,34,40),(214,168,40),(222,220,208),(40,70,126),(46,100,60),(40,40,44)]
def bottles(z,clear,kind,hr=(.6,.88),rr=(.032,.048)):
    def g(x,room):
        r=min(U(*rr),room/2); h=clear*U(*hr); liq,ro=pick(LIQ); k=int(rg.integers(64))
        if kind=='shampoo': liq,ro=pick([((214,210,200),.3),((60,96,140),.3),((150,40,60),.3),((64,128,110),.3),((40,42,48),.25),((214,176,60),.3),((128,70,110),.3)])
        me=bottle_mesh(h,r,liq,ro,pick(CAPS),k,kind); n=max(1,min(int(rg.integers(2,6)),int(room/(2*r+.006))))
        for i in range(n):
            xx=x+r+i*(2*r+.005)
            for row in range(2):
                if rg.random()<(.04 if row==0 else .2): continue
                obj(me,(xx+U(-.006,.006)+row*r*.6,.025+r+row*(2*r+.03)+U(-.008,.02),z),(0,0,U(-.45,.45)))
        return n*(2*r+.005)
    fill_row(g,gap=(.008,.03),miss=.03)

# ---------------- tile 0: grocery
def t_grocery():
    backwall((150,146,126)); w=wood(); uprights(steel((96,96,92)))
    zs=[.03,.45,.87,1.29,1.70,2.11,2.53]
    for z in zs: board(z,w)
    for i,z in enumerate(zs[:-1]):
        clear=zs[i+1]-z-.028
        if i in (1,4): pouches(z,clear)
        elif i==2: cartons(z,clear,wr=(.05,.1),hr=(.35,.62),stack=.6)
        else: cartons(z,clear)
# ---------------- tile 1: bottles and jars
def t_bottles():
    backwall((126,136,132)); s=steel(); uprights(s)
    zs=[.03,.46,.86,1.22,1.62,2.08,2.53]
    for z in zs: board(z,s,.022)
    for i,(z,k) in enumerate(zip(zs[:-1],['bottle','bottle','pickle','shampoo','pickle','bottle'])):
        clear=zs[i+1]-z-.022
        bottles(z,clear,k,(.7,.92) if k=='bottle' else (.5,.82),(.036,.055) if k!='shampoo' else (.027,.038))
# ---------------- tile 2: medicine
def t_medicine():
    backwall((188,194,186),.25); wh=paint((162,158,144),.45,dust=.25,mott=.04)
    uprights(wh,(0.0,.833,1.667),.022,.012)
    zs=[.02+i*.278 for i in range(10)]
    for z in zs: board(z,wh,.018,0,.3); box(1.25,-.002,z-.028,8,.004,.026,paint((74,112,104),.4,dust=.3),wrap=False)
    m=lab_mat('med',.42)
    for i,z in enumerate(zs[:-1]):
        clear=.26
        syrup=i in (1,4)
        def g(x,room):
            k=int(rg.integers(64))
            if syrup:
                r=U(.024,.033); h=U(.14,.2); n=max(1,min(int(rg.integers(3,7)),int(room/(2*r+.004))))
                me=bottle_mesh(h,r,(92,48,20) if rg.random()<.75 else (200,198,186),.2,pick([(222,220,208),(170,44,38),(52,96,150)]),k,'pickle')
                for j in range(n):
                    for row in range(2): obj(me,(x+r+j*(2*r+.003)+row*.012,.02+r+row*.075,z),(0,0,U(-.35,.35)))
                return n*(2*r+.003)
            w=min(U(.035,.11),room); h=clear*U(.3,.8); d=U(.04,.07); me=box_mesh(w,d,h,m,.003,k)
            n=max(1,min(int(rg.integers(1,5)),int(room/(w+.002)))); st=rg.random()<.15 and h<.11
            for j in range(n):
                xx=x+w/2+j*(w+.0022); obj(me,(xx,.012+d/2+U(0,.035),z),(0,0,U(-.05,.05)))
                obj(me,(xx,.19,z),(0,0,U(-.06,.06)))
                if st: obj(me,(xx+U(-.006,.006),.02+d/2+U(0,.02),z+h+.001),(0,0,U(-.1,.1)))
            return n*(w+.0022)
        fill_row(g,gap=(.003,.014),miss=.05)
# ---------------- tile 3: clothes
CLOTH=[(208,200,184),(196,206,214),(120,42,46),(140,56,40),(44,60,94),(72,104,138),(60,98,72),(176,138,60),(112,70,104),(52,54,60),
       (164,92,100),(70,122,124),(158,148,122),(92,76,62),(188,116,56),(218,214,204)]
def cloth(c,stripe=False):
    k='c%d%d%d'%c+('s' if stripe else '')
    return mat(k,c,.88,mott=.1 if not stripe else .2,mscale=60 if not stripe else 45,bump=.0012,bscale=260,spec=.2)
def garment(x,y,ztop,kind,c,turn):
    m=cloth(c,rg.random()<.3); off=U(0,30)
    if kind=='shirt': L_=U(.68,.8); sh=.23; hem=.21
    else: L_=U(.92,1.02); sh=.19; hem=.29
    def half(v):                     # half width from neck (v=0) to hem (v=1)
        if v<.06: return .05+(sh-.05)*(v/.06)**.7
        if kind=='shirt': return sh-.045*min(1,max(0,v-.2)*3)+(hem-(sh-.045))*max(0,v-.5)*2
        return sh-.06*min(1,max(0,v-.15)*4)+(hem-(sh-.06))*max(0,(v-.4)/.6)
    def fn(u,v):
        hw=half(v); s=u*2-1
        fold=math.sin(u*math.pi*U0+off+noise.noise(Vector((u*3,v*2,off))) *2)*(.006+.022*v)
        wr=noise.noise(Vector((u*7+off,v*6,0)))*.012
        edge=math.sqrt(max(0,1-s*s))
        return (s*hw+noise.noise(Vector((v*3,off,u)))*.012*v, -(.028*edge+fold*edge+wr*edge), -v*L_-abs(s)*.04*max(0,1-v*10))
    U0=U(5,8)
    rot=(0,U(-.025,.025),turn)
    parts=[grid_mesh('g',36,40,fn,m)]
    def sleeve(side):
        sl=U(.55,.62) if kind=='shirt' else U(.3,.4)
        def f2(u,v):
            cx=side*(sh-.035+v*.07); hw=.062-.02*v; s=u*2-1
            return (cx+s*hw, -.04*math.sqrt(max(0,1-s*s))-.02-noise.noise(Vector((u*4,v*9,off)))*.01, -.05-v*sl+s*side*.03*(1-v))
        return grid_mesh('sl',10,22,f2,m)
    parts+= [sleeve(-1),sleeve(1)]
    for p in parts: obj(p,(x,y,ztop),rot)
    R=Matrix.Rotation(turn,3,'Z'); P=Vector((x,y,ztop))
    at=lambda lx,ly,lz: P+R@Vector((lx,ly,lz))
    if kind=='shirt':
        for side in (-1,1):   # collar flaps
            obj(mesh('col',[(0,-.034,-.012),(side*.075,-.05,-.005),(side*.055,-.056,-.085),(side*.008,-.05,-.055)],[(0,1,2,3) if side<0 else (3,2,1,0)],m),(x,y,ztop),rot)
        tube([at(0,-.052,-.06),at(0,-.056,-L_*.95)],.006,m,6)
        for i in range(6): obj(blob(.006,.004,.006,paint((200,196,184),.3),2,0),at(0,-.064,-.11-i*.095))
    else:
        tube([at(-.07,-.035,-.01),at(-.03,-.05,-.09),at(0,-.055,-.11),at(.03,-.05,-.09),at(.07,-.035,-.01)],.008,paint((172,136,64),.45,metal=.4),6)
        obj(grid_mesh('hem',36,3,lambda u,v:Vector(fn(u,.9+.06*v))+Vector((0,-.007,0)),paint((168,130,58),.5,metal=.3,mott=.2)),(x,y,ztop),rot)
    hm=paint((104,72,44),.4)
    tube([at(-sh*.9,-.01,-.03),at(0,-.01,.022),at(sh*.9,-.01,-.03)],.008,hm)
    tube([at(0,-.01,.02),at(0,-.01,.07),at(.022,-.01,.088),at(.014,-.01,.11),at(-.012,-.01,.102)],.0035,steel())
def saree(x,ztop,c,border):
    m=cloth(c); g=paint(border,.45,metal=.35,mott=.15,mscale=80); w=U(.17,.23); L_=U(.88,1.04); off=U(0,30)
    y=U(.065,.08)
    def body(u0,u1,v0,v1,mm,dy=0.,nx=24,nz=30):
        def fn(u,v):
            uu=u0+(u1-u0)*u; vv=v0+(v1-v0)*v
            f=math.sin(uu*math.pi*7+off+noise.noise(Vector((uu*2,vv*2,off)))*2.5)*.022*min(1,vv*4)
            top=max(0,.06-vv*L_)/.06
            return ((uu-.5)*w*(.88+.2*vv), y-.05+top*top*.05-f*math.sqrt(max(0,math.sin(math.pi*min(.98,max(.02,uu)))))+dy, -vv*L_+.012)
        obj(grid_mesh('sar',nx,nz,fn,mm),(x,0,ztop),(0,U(-.01,.01),0))
    st=rg.bit_generator.state
    body(0,1,0,1,m)
    body(.04,.19,.01,.99,g,-.011,4,30)
    body(0,1,.86,.93,g,-.01,24,3)
    body(0,1,.95,.975,g,-.01,24,2)
def t_clothes():
    backwall((158,148,130)); s=steel((176,174,168))
    for z in (2.37,1.19):
        tube([(-.3,.14,z),(2.8,.14,z)],.014,s,10,wrap=False)
        for x in (.62,1.87): box(x,.3,z-.015,.02,.33,.03,s)
    board(2.46,wood(),.022,.1,.44)
    # folded stacks on the top shelf
    x=.02
    while x<2.45:
        w=U(.2,.27); z=2.46
        for i in range(2):
            h=U(.022,.03); box(x+w/2+U(-.008,.008),.27,z,w-.01,.28,h,cloth(pick(CLOTH)),bev=.007); z+=h
        x+=w+U(.01,.04)
    x=U(0,.03)
    while x<W-.05:          # shirts above
        garment(x+.12,.14,2.29,'shirt',pick(CLOTH),math.radians(U(24,44)))
        x+=U(.245,.3) if W-x>.55 else (W-x)/2+.01
    x=U(0,.05); i=0
    while x<W-.05:          # churidars and sarees below
        if (i//3)%2==0:
            garment(x+.12,.14,1.11,'kurta',pick(CLOTH),math.radians(U(18,38))); x+=U(.23,.29)
        else:
            saree(x+.1,1.19,pick(CLOTH[2:]),pick([(188,152,70),(196,190,170),(150,40,44),(170,130,56)])); x+=U(.19,.23)
        i+=1
    board(.075,wood(),.03)
    x=0
    while x<2.45:            # folded goods under the lower rail
        w=U(.19,.26); z=.075
        for k in range(int(rg.integers(1,3))):
            h=U(.026,.034); box(x+w/2,.2,z,w-.012,.3,h,cloth(pick(CLOTH)),bev=.01); z+=h
        x+=w+U(.01,.03)
# ---------------- tile 4: cartons, tins, rice sacks
def tin_mesh(r,h,k):
    rim=steel((168,166,158))
    p=[(r*.96,0,0),(r*1.04,.006,0),(r*1.03,.016,1),(r*1.012,h-.016,0),(r*1.04,h-.006,0),(r*.96,h,0),(r*.9,h-.008,0)]
    return lathe(p,[rim,lab_mat('lab',.35),rim],28,k,(.016,h-.016))
def tins(z,clear):
    def g(x,room):
        r=min(U(.045,.082),room/2); h=min(clear*.9,U(.11,.24)); me=tin_mesh(r,h,int(rg.integers(64))); n=max(1,min(int(rg.integers(2,5)),int(room/(2*r+.004))))
        for i in range(n):
            xx=x+r+i*(2*r+.004)
            obj(me,(xx,.02+r+U(0,.02),z),(0,0,U(-.3,.3))); obj(me,(xx+.02,.05+3*r,z),(0,0,U(-.3,.3)))
            if 2*h<clear*.97 and rg.random()<.7: obj(me,(xx+U(-.01,.01),.03+r,z+h),(0,0,U(-.5,.5)))
        return n*(2*r+.004)
    fill_row(g,gap=(.008,.035),miss=.05)
def sack(x,z,w,h,k,c):
    m=mat('sack%d'%c[0],c,.85,mott=.14,mscale=18,bump=.0025,bscale=170,dust=.35); off=U(0,20)
    def shape(u,v,front=True):
        a=max(0,math.sin(math.pi*min(.985,max(.015,u))))**.35; b=max(0,math.sin(math.pi*min(.93,max(.02,v*.92+.04))))**.45
        n=noise.noise(Vector((u*4+off,v*4,0)))
        return (x+(u-.5)*w*(1-.14*v**3+.05*math.sin(math.pi*v)), .1-(.095*a*b+n*.016)+v*v*.03, z+v*h*(1+.03*n-.05*(2*u-1)**2*0))
    obj(grid_mesh('sack',24,28,shape,m))
    obj(grid_mesh('ear',24,3,lambda u,v:(x+(u-.5)*w*.8*(1+.2*v), .13-.01*v+noise.noise(Vector((u*9,off,v)))*.015, z+h*.98+v*.05+noise.noise(Vector((u*6,v,off)))*.015),m))
    lm=lab_mat('lab',.7)
    obj(grid_mesh('plab',12,12,lambda u,v:Vector(shape(.18+.64*u,.2+.55*v))+Vector((0,-.004,0)),lm,lambda u,v:cell_uv(k,u,v)))
def t_hardware():
    backwall((148,138,118),.8); s=steel((118,122,124)); w=wood((104,80,56)); uprights(s,(0.0,1.25),.04)
    zs=[.04,.66,1.07,1.47,1.86,2.2,2.53]
    for z in zs: board(z,w if z<1 else s,.03)
    for i in range(6):
        ww=.4; x=(i//3)*1.25+.025+(i%3)*ww; sack(x+ww/2+U(-.008,.008),.04,ww*U(.93,.98),U(.46,.56),int(rg.integers(64)),pick([(196,188,166),(182,166,130),(204,200,186)]))
    cartons(zs[1],zs[2]-zs[1]-.03,wr=(.11,.24),hr=(.55,.9),depth=(.14,.2))
    tins(zs[2],zs[3]-zs[2]-.03)
    cartons(zs[3],zs[4]-zs[3]-.03,wr=(.06,.16),stack=.7,hr=(.35,.8))
    tins(zs[4],zs[5]-zs[4]-.03)
    cartons(zs[5],zs[6]-zs[5]-.03,wr=(.14,.3),hr=(.5,.85))
# ---------------- tile 5: fruit and vegetables
def skin(c,rough=.42,mott=.22,mscale=45,**k): return mat('f%d_%d_%d'%c,c,rough,mott=mott,mscale=mscale,bump=.0007,bscale=240,spec=.4,**k)
def stalk(m,at,l=.012,r=.0035): return tube([at,(at[0]+.003,at[1],at[2]+l)],r,m,6)
def produce_meshes(kind):
    st=skin((86,96,40),.7); V=[]
    for i in range(5):
        if kind=='tomato': V.append((blob(.037,.037,.032,skin(pick([(168,48,30),(178,62,30),(150,38,30),(186,92,36)]),.3),3,.04),.034))
        elif kind=='onion': V.append((blob(.038,.038,.036,skin(pick([(132,62,80),(148,74,82),(118,52,72)]),.4,.3,90),3,.04,lambda p:p*(1+.35*max(0,p.z-.8)*3)),.035))
        elif kind=='potato': V.append((blob(.05,.038,.036,skin(pick([(166,132,82),(150,116,72),(176,144,94)]),.75,.3,70),3,.12),.037))
        elif kind=='orange': V.append((blob(.04,.04,.038,skin((196,116,34),.45,.14,80),3,.02),.038))
        elif kind=='apple': V.append((blob(.038,.038,.037,skin(pick([(142,36,34),(160,60,40),(170,120,50)]),.28,.3,30),3,.02,lambda p:p*(1-.16*max(0,abs(p.z)-.8)*4)),.037))
        elif kind=='mango': V.append((blob(.062,.042,.043,skin(pick([(108,130,46),(152,142,48),(196,156,46),(92,116,44)]),.4,.3,25),3,.04),.043))
        elif kind=='lime': V.append((blob(.027,.027,.028,skin(pick([(128,144,48),(166,158,50)]),.45),2,.03),.026))
        elif kind=='brinjal': V.append((blob(.072,.031,.031,skin((66,34,62),.2,.15,30),3,.03,lambda p:Vector((p.x,p.y*(.8+.25*p.x),p.z*(.8+.25*p.x)))),.031))
        elif kind=='carrot': V.append((blob(.085,.019,.019,skin((188,100,34),.55,.2,60),3,.05,lambda p:Vector((p.x,p.y*(1+.6*p.x),p.z*(1+.6*p.x)))),.019))
        elif kind=='bean': V.append((blob(.07,.009,.009,skin(pick([(92,124,46),(108,136,52),(74,108,42)]),.55),2,.05,lambda p:Vector((p.x,p.y+p.x*p.x*2.4,p.z))),.01))
        elif kind=='cabbage': V.append((blob(.085,.085,.078,mat('cabb',(136,160,94),.55,mott=.45,mscale=38,bump=.006,bscale=34),4,.1,lambda p:p*(1+.09*abs(noise.noise(p*3.1)))),.078))
        elif kind=='coconut': V.append((blob(.062,.062,.07,mat('coco',(112,78,46),.85,mott=.4,mscale=50,bump=.004,bscale=130),3,.06),.066))
    return V
def crate(cx,w,z,wd):
    m=wood(pick([(150,116,76),(138,106,70),(160,128,86)])); t=.014
    def slat(x,y,zz,sx,sy,sz): box(x,y,z+zz,sx,sy,sz,m,bev=.0025)
    for i in range(2): slat(cx,.02,i*.05,w-.014,t,.038)
    for i in range(3): slat(cx,.3,i*.052,w-.014,t,.04)
    for side in (-1,1):
        for y in (.02,.3): slat(cx+side*(w/2-.014),y-t*.6 if y<.1 else y,0,.02,t,.11 if y<.1 else .165)
        for i in range(2): slat(cx+side*(w/2-.014),.16,i*.052,t,.26,.038)
    slat(cx,.16,-.004,w-.02,.27,.008)
def heap(cx,w,z,kind):
    V=produce_meshes(kind); r=V[0][1]; long=kind in ('brinjal','carrot','bean','mango','potato')
    rx={'brinjal':.07,'carrot':.082,'bean':.065,'mango':.06,'potato':.048}.get(kind,r)
    step=1.65*r
    for layer in range(int(.2/(1.5*r))+2 if kind!='bean' else 9):
        z0=z+r*.95+.008+layer*r*1.45
        y=.03+r*1.12+layer*r*1.15
        while y<.29:
            x=cx-w/2+.03+rx*.8+U(0,.01)
            edge=cx+w/2-.03-rx*.7
            while x<=edge:
                hump=1-((x-cx)/(w/2))**2
                if (z0-z)<.1+.15*hump*min(1,y/.2)+U(-.02,.02):
                    ang=U(-.6,.6) if long else U(0,6.3)
                    obj(V[int(rg.integers(5))][0],(x+U(-.008,.008),y+U(-.012,.012),z0+U(-.007,.009)),(U(-.35,.35),U(-.3,.3),ang))
                    if kind=='tomato' and rg.random()<.35: stalk(skin((86,96,40),.7),(x,y-.012,z0+r*.75))
                x+=(rx*1.75 if long else step)*U(.93,1.1)
            y+=step*.95
def banana(x,ztop):
    m=skin(pick([(196,166,52),(172,160,54),(140,148,52)]),.45,.2,35); tube([(x,.16,2.5),(x,.16,ztop)],.004,paint((150,128,90),.9),6)
    tube([(x,.16,ztop+.02),(x,.15,ztop-.2)],.017,skin((96,86,40),.7))
    turn=U(-.5,.5)
    for tier in range(int(rg.integers(2,5))):
        n=int(rg.integers(4,7))
        for i in range(n):
            a=turn-1.45+2.9*i/(n-1)+U(-.22,.22); z=ztop-.02-tier*.058+U(-.015,.015)
            pts=[]
            for k in range(9):
                t=k/8; rad=.02+.09*math.sin(t*1.9)*(1+.12*math.sin(i*2.3+tier));
                pts.append((x+math.sin(a)*rad*1.25,.16-math.cos(a)*rad,z-.035*math.sin(t*2.2)+.11*t*t))
            for k in (0,):
                o=tube(pts,.0165,m,7)
                for j,v in enumerate(o.data.vertices):
                    t=(j//7)/8; c=Vector(pts[j//7]); v.co=c+(v.co-c)*(1.0 if .1<t<.85 else .55 if t<1 else .25)
def t_fruit():
    backwall((138,130,104),.8); w=wood((112,86,58))
    zs=[.04,.45,.87,1.29,1.71]
    for z in zs: board(z,w,.032)
    uprights(w,(0.0,1.25),.045)
    rows=[['potato','onion','coconut','potato','onion'],['cabbage','brinjal','carrot','cabbage','bean'],
          ['tomato','onion','tomato','lime','bean'],['mango','orange','brinjal','tomato','carrot'],['apple','orange','mango','lime','apple']]
    for z,kinds in zip(zs,rows):
        x=U(0,.1); ws=rg.uniform(.85,1.15,len(kinds)); ws*=W/ws.sum()
        for ww,k in zip(ws,kinds):
            crate(x+ww/2,ww-.02,z,.28); heap(x+ww/2,ww-.02,z,k); x+=ww
    x=.12
    while x<W-.1:
        banana(x,U(2.34,2.4)); x+=.355
    tube([(-.3,.16,2.485),(2.8,.16,2.485)],.012,steel(),8,wrap=False)
# ---------------- tile 6: mobile shop
def screen():
    return mat('screen',(16,20,26),.08,spec=.6,coat=.5)
def phone(x,y,z,w,h,c,tilt):
    body=paint(c,.3,metal=.35)
    o=obj(box_mesh(w,.009,h,body,.004,None,3),(x,y,z),(tilt,0,U(-.05,.05)))
    R=o.rotation_euler.to_matrix(); P=Vector((x,y,z))
    def on(lx,lz,sx,sz,m,dy=-.0052,bev=.0015): obj(box_mesh(sx,.0016,sz,m,bev),P+R@Vector((lx,dy,lz)),tuple(o.rotation_euler))
    if rg.random()<.68:
        on(0,.006,w-.008,h-.012,screen(),bev=.006)
        if rg.random()<.45:
            sc=pick([(46,74,104),(96,64,96),(54,96,92),(150,100,64)])
            on(0,.012,w-.016,h-.028,mat('sc%d'%sc[0],sc,.1,mott=.5,mscale=28,coat=.5),-.0058)
        on(0,h-.012,.018,.004,paint((6,6,8),.2),-.0066)
    else:   # back side with camera bumps
        for i in range(3): on(-w*.22,h*.6+i*.017,.014,.014,screen(),-.006,.006)
        on(0,h*.3,.02,.02,steel(),-.0052,.008)
    box(x,y+.004,z,w*.7,.03,.006,paint((200,200,196),.2,alpha=.45),bev=.001)
    tg=pick([(224,220,208),(214,168,40),(224,220,208)])
    box(x,-.004,z-.04,w*.9,.003,.028,paint(tg,.6))
    box(x,-.0062,z-.024,w*.55,.001,.006,paint((40,40,44),.6),bev=0)
def blister(x,z,w,h,what,c,k):
    y=.3+U(-.012,.012); card=paint(pick([(214,210,200),(214,210,200),(44,70,120),(150,38,40),(40,44,50),(206,164,56)]),.45)
    ry=U(-.035,.035); box(x,y,z-h,w,.006,h,card,rot=(0,ry,0),bev=.002)
    box(x,y-.004,z-.055,w*.94,.003,.048,lab_mat('lab',.35),rot=(0,ry,0),bev=0,label=k)
    zz=z-h+.02; f=y-.012
    if what=='cover':
        box(x,f,zz,w*.66,.012,h*.62,paint(c,.35),bev=.006); box(x-w*.14,f-.008,zz+h*.42,w*.18,.004,h*.14,screen(),bev=.004)
    elif what=='charger':
        box(x,f-.008,zz+h*.3,w*.42,.03,h*.24,paint((218,216,208),.3),bev=.007)
        for s in (-1,1): box(x+s*w*.08,f-.008,zz+h*.54,.006,.008,.02,steel(),bev=.001)
        box(x,f-.001,zz+.01,w*.3,.014,h*.16,paint((218,216,208),.3),bev=.005)
    else:
        cm=paint(pick([(218,216,208),(34,34,38),(150,40,44),(58,88,130)]),.35)
        for j in range(3):
            rr=w*.3-j*.004
            tube([(x+rr*math.cos(t/24*6.2832),f-j*.004,zz+h*.3+rr*1.15*math.sin(t/24*6.2832)) for t in range(25)],.0032,cm,6)
        for s in (-1,1): box(x+s*.012,f-.01,zz+h*.3-w*.36,.014,.008,.028,cm,bev=.002)
    box(x,y-.028,zz-.008,w*.84,.001,h*.74,mat('plast',(230,235,235),.05,alpha=.03),bev=0)
    tube([(x,y-.01,z-.008),(x,BACK,z-.008)],.0035,steel(),6)
def t_phones():
    backwall((150,154,154),.15); al=steel((180,180,176))
    box(1.25,.445,0,8,.008,W,mat('lam',(152,150,140),.5,mott=.05,mscale=5,dust=.2),wrap=False)
    glass=mat('glass',(150,188,178),.06,alpha=.14); edge=paint((126,168,156),.15,alpha=.7)
    for x in (0.0,.833,1.667): box(x,.02,1.12,.018,.02,1.38,al,bev=.003)
    zs=[1.17,1.50,1.83,2.16]
    for z in zs:
        box(1.25,.14,z-.008,8,.28,.008,glass,bev=.001,wrap=False); box(1.25,0,z-.009,8,.004,.01,edge,bev=.001,wrap=False)
    for r,z in enumerate(zs):
        x=U(0,.04); n=18; step=W/n
        for i in range(n):
            if rg.random()<.04: continue
            w=U(.085,.098); phone(x+i*step+step/2,.07,z+.001,w,w*U(2.0,2.2),pick([(30,32,38),(44,62,96),(170,168,162),(52,84,76),(120,50,56),(150,130,100),(206,204,198)]),U(-.16,-.08))
    # boxed phones on the top
    def g(x,room):
        w=min(U(.09,.12),room); obj(box_mesh(w,.06,U(.11,.14),lab_mat('lab',.3),.004,int(rg.integers(64))),(x+w/2,.14,2.34),(0,0,U(-.08,.08))); return w
    board(2.34,al,.016,.05,.3); fill_row(g,gap=(.01,.04),miss=.08)
    # hooks with blister packs
    for z,what in ((1.08,'cover'),(.82,'cover'),(.55,'cable'),(.28,'charger')):
        n=19; step=W/n
        for i in range(n):
            if rg.random()<.05: continue
            blister(i*step+step/2+U(-.008,.008),z+U(-.012,.012),step*.86,.22 if what!='cover' else .23,what,
                    pick([(34,36,42),(52,84,120),(150,48,52),(190,150,70),(214,210,202),(56,100,80),(150,96,130),(100,104,110)]),int(rg.integers(64)))
# ---------------- tile 7: kirana
SWEET=[[(170,110,40),(190,140,60)],[(160,44,34),(196,110,40)],[(214,200,160),(190,160,110)],[(100,60,34),(132,84,44)],[(188,158,54),(130,140,50)],[(222,216,200),(206,190,176)]]
def jar(x,z,r,h):
    g=mat('jarglass',(214,228,226),.03,alpha=.09,spec=1.0)
    prof=[(r*.86,0,0),(r,h*.07,0),(r,h*.74,0),(r*.92,h*.82,0),(r*.68,h*.88,0),(r*.68,h*.93,0)]
    obj(lathe(prof,[g],32),(x,r+.012,z))
    lid=paint(pick([(150,36,34),(150,36,34),(46,96,62),(40,66,120),(170,168,160)]),.32,metal=.2,dust=.2)
    obj(lathe([(r*.74,h*.915,0),(r*.76,h*.99,0),(r*.66,h,0),(r*.2,h*1.012,0)],[lid],48,ribs=.02),(x,r+.012,z))
    cols=pick(SWEET); s=U(.013,.021); kind=int(rg.integers(3))
    V=[(box_mesh(s*2.1,s*1.3,s*1.3,paint(c,.4,mott=.15),s*.4) if kind==1 else blob(s,s,s*(1 if kind==0 else .55),paint(c,.4,mott=.2,mscale=70),2,.1)) for c in cols]
    fill=h*U(.35,.7); zz=s
    while zz<fill:
        rr=r-s*1.25
        for ring in (1.0,.55):
            n=max(3,int(6.28*rr*ring/(s*1.8)))
            a0=U(0,6)
            for i in range(n):
                a=a0+i*6.283/n
                obj(pick(V),(x+rr*ring*math.cos(a),r+.012+rr*ring*math.sin(a),z+zz+U(-.004,.004)),(U(-.6,.6),U(-.6,.6),U(0,6)))
        zz+=s*(1.55 if kind!=2 else 1.0)
    if rg.random()<.45:
        k=int(rg.integers(64)); lm=lab_mat('lab',.45)
        def fn(u,v):
            a=-math.pi/2+(u-.5)*1.3
            return (x+(r+.0015)*math.cos(a), r+.012+(r+.0015)*math.sin(a), z+h*(.42+.2*v))
        obj(grid_mesh('jl',10,1,fn,lm,lambda u,v:cell_uv(k,u,v)))
def strip(x,ztop,n,w,h,k,y):
    m=lab_mat('lab',.2); me=pouch_mesh(w,h*.95,.008,m,k,.006); z=ztop
    sway=U(-.02,.02); ph=U(0,6)
    for i in range(n):
        obj(me,(x+sway*math.sin(i*.45+ph),y+U(-.006,.006),z-h),(U(-.12,.12),sway*U(.2,1.4),U(-.28,.28)))
        box(x+sway*math.sin(i*.45+ph),y,z-h-.004,w*.96,.0012,.008,steel((176,176,170)),bev=0)
        z-=h
def t_kirana():
    backwall((118,128,108),.8); w=wood((108,78,52)); s=steel()
    for z in (.04,.46,.86,1.24): board(z,w,.032)
    uprights(w,(0.0,1.25),.045)
    tube([(-.3,.04,2.475),(2.8,.04,2.475)],.008,s,8,wrap=False)
    n=24; step=W/n; k=0
    for i in range(n):
        if i%2==0 or rg.random()<.35: k=int(rg.integers(64))
        h=U(.092,.115); length=int(U(.72,1.02)/h)
        if rg.random()<.93: strip(i*step+step/2,2.465,length,step*U(.74,.86),h,k,.035+.035*(i%2))
    # packets on a shelf behind the strips
    board(1.96,w,.025,.14,.44); board(1.6,w,.025,.14,.44)
    for z in (1.63-.03,1.96):
        def g(x,room):
            ww=min(U(.09,.18),room); obj(box_mesh(ww,.13,U(.14,.31),lab_mat('lab',.45),.006,int(rg.integers(64))),(x+ww/2,.28,z),(0,0,U(-.1,.1))); return ww
        fill_row(g,miss=.05)
    # big jars
    for z,hh in ((1.24,(.29,.34)),(.86,(.28,.33))):
        n=4; st=1.2/n
        for bx in (.025,1.275):
            for i in range(n): jar(bx+i*st+st/2+U(-.006,.006),z,U(.118,.142),U(*hh))
    tins(.46,.36)
    pouches(.04,.39,(.13,.2),(.6,.85))
TILES=[t_grocery,t_bottles,t_medicine,t_clothes,t_hardware,t_fruit,t_phones,t_kirana]

# ---------------------------------------------------------------- render
def render_tile(t):
    global rg
    T0=time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); PASS.clear(); ROOT.clear(); POSTS.clear()
    rg=np.random.default_rng(100+t)
    ATL['lab']=make_atlas('lab','atlas_lab%d'%t)
    if t==2: ATL['med']=make_atlas('med','atlas_med')
    TILES[t]()
    sc=bpy.context.scene
    for o,wrap in list(ROOT):
        if not wrap: continue
        for dx in (-W,W):
            c=o.copy(); c.location.x+=dx; sc.collection.objects.link(c)
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=W
    co=bpy.data.objects.new('c',cam); co.location=(W/2,-4,W/2); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True
    bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.82,.8,.76,1); bg.inputs[1].default_value=.40
    def strip_light(name,z,y,power,size,color,x0=1.25):
        l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=12; l.size_y=size; l.energy=power; l.color=color
        o=bpy.data.objects.new(name,l); o.location=(x0,y,z); sc.collection.objects.link(o)
        d=Vector((0,.3,z-1.45))-Vector((0,y,z)); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    strip_light('tube',3.0,-.75,175,.07,(.93,.97,1.0))
    strip_light('front',1.7,-2.2,90,1.6,(1.0,.95,.87))
    sc.render.engine='CYCLES'; cy=sc.cycles
    try:     # GPU only when it has room (Unreal may be using it); else the CPU is faster
        import subprocess
        free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).split()[0])
        if free<2500: raise RuntimeError('GPU busy, free MB %d'%free)
        pr=bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type='OPTIX'; pr.get_devices()
        for d in pr.devices: d.use=d.type=='OPTIX'
        if any(d.use for d in pr.devices): cy.device='GPU'
    except Exception as e: print('cpu',e)
    sc.render.resolution_x=sc.render.resolution_y=RES
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.color_depth='8'
    cy.samples=56; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True
    cy.max_bounces=5; cy.transparent_max_bounces=24; cy.filter_width=1.3
    sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0.0
    def shot(tag):
        sc.render.filepath=os.path.join(WORK,f't{t}_{tag}.png'); bpy.ops.render.render(write_still=True)
    shot('D'); print('beauty',time.time()-T0)
    # data passes: every material turned into an emitter
    sc.view_settings.view_transform='Raw'; sc.view_settings.exposure=0
    cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.filter_width=1.2
    em={}
    for m,surf,rough,alpha in PASS:
        nt=m.node_tree; N=nt.nodes; L=nt.links
        e=N.new('ShaderNodeEmission'); o=next(n for n in N if n.type=='OUTPUT_MATERIAL')
        if alpha<1:   # glass and plastic stay see-through in the data maps
            tr=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); ms.inputs[0].default_value=0.0 if alpha<.05 else .25
            L.new(tr.outputs[0],ms.inputs[1]); L.new(e.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],o.inputs['Surface'])
        else: L.new(e.outputs[0],o.inputs['Surface'])
        em[m]=e
    def vm(nt,op,a,b=None,c=None):
        n=nt.nodes.new('ShaderNodeVectorMath'); n.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,tuple): n.inputs[i].default_value=v
            else: nt.links.new(v,n.inputs[i])
        return n.outputs[0]
    # normal (DirectX: R = +x, G = down, B = out of the wall)
    for m,surf,rough,alpha in PASS:
        nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        bump=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else nt.nodes.new('ShaderNodeNewGeometry').outputs['Normal']
        s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(bump,s.inputs[0])
        cb=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(s.outputs[0],cb.inputs[0]); nt.links.new(s.outputs[2],cb.inputs[1]); nt.links.new(s.outputs[1],cb.inputs[2])
        v=vm(nt,'MULTIPLY_ADD',cb.outputs[0],(.5,-.5,-.5),(.5,.5,.5))
        nt.links.new(v,em[m].inputs['Color'])
    cy.samples=12; shot('N')
    # AO, roughness, depth
    for m,surf,rough,alpha in PASS:
        nt=m.node_tree; L=nt.links
        ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.16
        s=nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],s.inputs[0])
        r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=BACK; r.inputs['From Max'].default_value=0
        L.new(s.outputs[1],r.inputs['Value'])
        cb=nt.nodes.new('ShaderNodeCombineXYZ'); L.new(ao.outputs['AO'],cb.inputs[0]); cb.inputs[1].default_value=rough; L.new(r.outputs[0],cb.inputs[2])
        L.new(cb.outputs[0],em[m].inputs['Color'])
    cy.samples=24; shot('M')
    # AO again without glass and clear plastic, else everything behind them turns black
    clear={m for m,surf,rough,alpha in PASS if alpha<1}
    for o in sc.collection.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] in clear: o.hide_render=True
    shot('A')
    a=read_png(os.path.join(WORK,f't{t}_M.png')); a[:,:,0]=read_png(os.path.join(WORK,f't{t}_A.png'))[:,:,0]
    write_png(os.path.join(WORK,f't{t}_M.png'),a)
    print('TILE',t,'done in',round(time.time()-T0,1),'s')

def join():
    for tag in 'DNM':
        A=np.zeros((RES*2,RES*4,3),np.uint8)
        for t in range(8):
            a=read_png(os.path.join(WORK,f't{t}_{tag}.png'))
            if tag=='N':      # unit length again after filtering
                v=a.astype(np.float32)/127.5-1; v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-4); a=((v+1)*127.5+.5).clip(0,255).astype(np.uint8)
            A[(t//4)*RES:(t//4+1)*RES,(t%4)*RES:(t%4+1)*RES]=a
        write_png(os.path.join(OUT,f'T_MG_Goods2_{tag}.png'),A)
    print('JOINED',OUT)

for a in ARGS:
    if a.isdigit(): render_tile(int(a))
    elif a=='join': join()
