"""Helpers: mesh builder and materials for the NorthernSky City model."""
import bpy, math
from mathutils import Vector, Matrix

class MB:
    """Collects boxes / quads in a working frame and bakes them into one mesh."""
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.mats=[]; s.M=Matrix.Identity(4); s.flip=False
    def frame(s,O,S,D,mir=1):
        S=Vector((S[0]*mir,S[1]*mir,0)); D=Vector((D[0],D[1],0))
        s.M=Matrix(((S.x,D.x,0,O[0]),(S.y,D.y,0,O[1]),(0,0,1,0),(0,0,0,1))); s.flip=s.M.to_3x3().determinant()<0; return s
    def mi(s,mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def poly(s,pts,mat,rev=False):
        n=len(s.v); s.v+=[tuple(s.M@Vector(p)) for p in pts]; idx=list(range(n,n+len(pts)))
        if s.flip!=rev: idx.reverse()
        s.f.append(idx); s.m.append(s.mi(mat))
    def box(s,x0,x1,y0,y1,z0,z1,mat,skip=''):
        if x0>x1:x0,x1=x1,x0
        if y0>y1:y0,y1=y1,y0
        if z0>z1:z0,z1=z1,z0
        n=len(s.v); s.v+=[tuple(s.M@Vector(p)) for p in ((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
        F={'b':(3,2,1,0),'t':(4,5,6,7),'f':(0,1,5,4),'k':(2,3,7,6),'l':(3,0,4,7),'r':(1,2,6,5)}; k=s.mi(mat)
        for key,q in F.items():
            if key in skip: continue
            q=[n+i for i in q]
            if s.flip:q.reverse()
            s.f.append(q); s.m.append(k)
    def prism(s,pts,z0,z1,mat,top=None,bot=None):
        """extrude XY polygon (counter clockwise) between z0 and z1"""
        s.poly([(x,y,z1) for x,y in pts],top or mat); s.poly([(x,y,z0) for x,y in reversed(pts)],bot or mat)
        for a,b in zip(pts,pts[1:]+pts[:1]): s.poly([(a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1],z1),(a[0],a[1],z1)],mat)
    def bar(s,a,b,w,y0,y1,mat):
        """flat bar in the x-z plane from a=(x,z) to b, width w, depth y0..y1"""
        dx,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dz)
        if L<1e-4:return
        ex,ez=dx/L*w*.28,dz/L*w*.28; a=(a[0]-ex,a[1]-ez); b=(b[0]+ex,b[1]+ez); nx,nz=-dz/L*w/2,dx/L*w/2
        q=[(a[0]-nx,a[1]-nz),(b[0]-nx,b[1]-nz),(b[0]+nx,b[1]+nz),(a[0]+nx,a[1]+nz)]
        s.poly([(x,y0,z) for x,z in q],mat); s.poly([(x,y1,z) for x,z in reversed(q)],mat)
        for i in(0,2): p,r=q[i],q[(i+1)%4]; s.poly([(p[0],y0,p[1]),(p[0],y1,p[1]),(r[0],y1,r[1]),(r[0],y0,r[1])],mat,rev=False)
    def cyl(s,x,y,z0,z1,r,mat,n=16,cap=True,r2=None):
        r2=r if r2 is None else r2; A=[(math.cos(i*2*math.pi/n),math.sin(i*2*math.pi/n)) for i in range(n)]
        for i in range(n):
            a,b=A[i],A[(i+1)%n]; s.poly([(x+a[0]*r,y+a[1]*r,z0),(x+b[0]*r,y+b[1]*r,z0),(x+b[0]*r2,y+b[1]*r2,z1),(x+a[0]*r2,y+a[1]*r2,z1)],mat)
        if cap: s.poly([(x+a*r2,y+b*r2,z1) for a,b in A],mat); s.poly([(x+a*r,y+b*r,z0) for a,b in reversed(A)],mat)
    def wall(s,x0,x1,y0,y1,z0,z1,hole,mat):
        """wall slab with one rectangular hole (hx0,hx1,hz0,hz1)"""
        if not hole: s.box(x0,x1,y0,y1,z0,z1,mat); return
        a,b,c,d=hole
        if a>x0+.001: s.box(x0,a,y0,y1,z0,z1,mat)
        if b<x1-.001: s.box(b,x1,y0,y1,z0,z1,mat)
        if c>z0+.001: s.box(a,b,y0,y1,z0,c,mat)
        if d<z1-.001: s.box(a,b,y0,y1,d,z1,mat)
    def mesh(s,name,smooth=False):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); me.polygons.foreach_set('material_index',s.m)
        for m in s.mats: me.materials.append(bpy.data.materials[m])
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(s.f))
        me.validate(); me.update(); return me

# ---------------------------------------------------------------- materials
class N:
    """tiny node helper"""
    def __init__(s,tree): s.t=tree; s.x=0
    def n(s,typ,ins=None,**kw):
        nd=s.t.nodes.new(typ); s.x+=170; nd.location=(s.x,0)
        for k,v in kw.items(): setattr(nd,k,v)
        for k,v in (ins or {}).items():
            i=nd.inputs[k]
            if hasattr(v,'is_output'): s.t.links.new(v,i)
            else: i.default_value=v
        return nd
def newmat(name):
    m=bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); h=N(m.node_tree); h.out=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); h.m=m; h.out.location=(2600,0); return h
def surf(h,sh): h.t.links.new(sh,h.out.inputs['Surface']); return h.m
def srgb(r,g,b): 
    f=lambda c:(c/255/12.92) if c/255<=.04045 else ((c/255+.055)/1.055)**2.4
    return (f(r),f(g),f(b),1)
def plain(name,col,rough=.6,metal=0,bump=0,bscale=60,var=0,**kw):
    h=newmat(name); ins={'Base Color':col,'Roughness':rough,'Metallic':metal}; ins.update(kw)
    pos=h.n('ShaderNodeNewGeometry').outputs['Position'] if (bump or var) else None
    if var:
        nz=h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':1.3,'Detail':4}); hs=h.n('ShaderNodeHueSaturation',{'Color':col,'Value':h.n('ShaderNodeMapRange',{'Value':nz.outputs[0],'From Min':.3,'From Max':.7,'To Min':1-var,'To Max':1+var}).outputs[0]}); ins['Base Color']=hs.outputs[0]
    if bump:
        nz=h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':bscale,'Detail':3}); ins['Normal']=h.n('ShaderNodeBump',{'Height':nz.outputs[0],'Strength':bump,'Distance':.01}).outputs[0]
    return surf(h,h.n('ShaderNodeBsdfPrincipled',ins).outputs[0])
def paint(name,col,grime,amount=.35,bumps=.25,bevel=True,rough=.78,streak=2.4):
    """exterior emulsion: fine texture, vertical rain streaks, soft worn edges"""
    h=newmat(name); pos=h.n('ShaderNodeNewGeometry').outputs['Position']
    st=h.n('ShaderNodeTexNoise',{'Vector':h.n('ShaderNodeVectorMath',{0:pos,1:(streak,streak,streak*.06)},operation='MULTIPLY').outputs[0],'Scale':1,'Detail':5,'Roughness':.65}).outputs[0]
    big=h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':.22,'Detail':3}).outputs[0]
    a=h.n('ShaderNodeMapRange',{'Value':st,'From Min':.48,'From Max':.78,'To Min':0,'To Max':1}).outputs[0]
    b=h.n('ShaderNodeMapRange',{'Value':big,'From Min':.35,'From Max':.7,'To Min':.25,'To Max':1}).outputs[0]
    fac=h.n('ShaderNodeMath',{0:h.n('ShaderNodeMath',{0:a,1:b},operation='MULTIPLY').outputs[0],1:amount},operation='MULTIPLY').outputs[0]
    mx=h.n('ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=col; mx.inputs[7].default_value=grime; h.t.links.new(fac,mx.inputs[0])
    fine=h.n('ShaderNodeTexNoise',{'Vector':h.n('ShaderNodeVectorMath',{0:pos,1:(1,1,2.6)},operation='MULTIPLY').outputs[0],'Scale':26,'Detail':4,'Roughness':.7}).outputs[0]
    bi={'Height':fine,'Strength':bumps,'Distance':.012}
    if bevel: bi['Normal']=h.n('ShaderNodeBevel',{'Radius':.014},samples=3).outputs[0]
    return surf(h,h.n('ShaderNodeBsdfPrincipled',{'Base Color':mx.outputs[2],'Roughness':rough,'Normal':h.n('ShaderNodeBump',bi).outputs[0],'Specular IOR Level':.3}).outputs[0])
def glass(name,tint,milky=0,milk=(.75,.86,.85,1),boost=1.0,rough=0.0):
    """thin architectural glass on single planes: tinted see-through plus mirror reflection"""
    h=newmat(name); fr=h.n('ShaderNodeFresnel',{'IOR':1.5}).outputs[0]; f=h.n('ShaderNodeMath',{0:fr,1:boost},operation='MULTIPLY',use_clamp=True).outputs[0]
    base=h.n('ShaderNodeBsdfTransparent',{'Color':tint}).outputs[0]
    if milky:
        d=h.n('ShaderNodeAddShader',{0:h.n('ShaderNodeBsdfDiffuse',{'Color':[c*.55 for c in milk[:3]]+[1]}).outputs[0],1:h.n('ShaderNodeBsdfTranslucent',{'Color':[c*.45 for c in milk[:3]]+[1]}).outputs[0]}).outputs[0]
        base=h.n('ShaderNodeMixShader',{0:milky,1:base,2:d}).outputs[0]
    return surf(h,h.n('ShaderNodeMixShader',{0:f,1:base,2:h.n('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':rough}).outputs[0]}).outputs[0])
def light(name,col,strength,attr,base=None):
    """emission scaled by a per-scene slider (Scene > Custom Properties)"""
    h=newmat(name); a=h.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name=attr).outputs['Fac']
    st=h.n('ShaderNodeMath',{0:a,1:strength},operation='MULTIPLY').outputs[0]
    if base: return surf(h,h.n('ShaderNodeBsdfPrincipled',{'Base Color':base,'Roughness':.35,'Emission Color':col,'Emission Strength':st}).outputs[0])
    return surf(h,h.n('ShaderNodeEmission',{'Color':col,'Strength':st}).outputs[0])
def leaf(name,c1,c2):
    h=newmat(name); r=h.n('ShaderNodeObjectInfo').outputs['Random']; g=h.n('ShaderNodeNewGeometry')
    nz=h.n('ShaderNodeTexNoise',{'Vector':g.outputs['Position'],'Scale':3.0}).outputs[0]
    mx=h.n('ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=c1; mx.inputs[7].default_value=c2; h.t.links.new(nz,mx.inputs[0])
    p=h.n('ShaderNodeBsdfPrincipled',{'Base Color':mx.outputs[2],'Roughness':.45}).outputs[0]; t=h.n('ShaderNodeBsdfTranslucent',{'Color':mx.outputs[2]}).outputs[0]
    return surf(h,h.n('ShaderNodeMixShader',{0:.35,1:p,2:t}).outputs[0])
def cloth(name,cols,trans=.35):
    """fabric whose colour is picked per object"""
    h=newmat(name); r=h.n('ShaderNodeObjectInfo').outputs['Random']; cr=h.n('ShaderNodeValToRGB',{'Fac':r}); e=cr.color_ramp; e.interpolation='CONSTANT'
    while len(e.elements)<len(cols): e.elements.new(.5)
    for i,c in enumerate(cols): e.elements[i].position=i/len(cols); e.elements[i].color=c
    d=h.n('ShaderNodeBsdfDiffuse',{'Color':cr.outputs[0]}).outputs[0]; t=h.n('ShaderNodeBsdfTranslucent',{'Color':cr.outputs[0]}).outputs[0]
    return surf(h,h.n('ShaderNodeMixShader',{0:trans,1:d,2:t}).outputs[0])
