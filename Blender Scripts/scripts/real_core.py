"""Shared tools for the realistic version. Used by build_real.py"""
import bpy,sys,os,math,random,json,time,re,glob
import numpy as np
from mathutils import Vector,Matrix,Euler
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE).replace('\\','/'); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
from lib import *
AST=ROOT+'/assets/'; PHT=AST+'polyhaven/textures/'; MD=ROOT+'/mapdata/'
T_START=time.time()
def say(*a): print('>>',*a,f'({time.time()-T_START:.0f} s)',flush=True)
SC={k:next(s for s in bpy.data.scenes if k in s.name) for k in('SUNSET','DAY','NIGHT')}
def col_(name): return bpy.data.collections.get(name)
def newcol(name,parent,tag='NONE'):
    c=bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in parent.children: parent.children.link(c)
    c.color_tag=tag; return c
CITY=col_('NORTHERNSKY CITY'); LIBC=next(c for c in bpy.data.collections if c.name.startswith('9 PARTS'))
def put(me,c,name=None): o=bpy.data.objects.new(name or me.name,me); c.objects.link(o); return o
def drop(o):
    me=o.data if o.type=='MESH' else None; bpy.data.objects.remove(o)
    if me and me.users==0: bpy.data.meshes.remove(me)
def find(p): return [o for o in bpy.data.objects if re.search(p,o.name)]
# ------------------------------------------------------------------ pictures
def pic(path,noncol=False,name=None):
    name=name or os.path.basename(path)+('' if not noncol else ' (data)'); i=bpy.data.images.get(name)
    if not i: i=bpy.data.images.load(path); i.name=name
    if noncol: i.colorspace_settings.name='Non-Color'
    return i
def timg(t,k): return pic(f'{PHT}{t}/{t}_{k}_2k.jpg',k!='Diffuse',f'{t} {k}')
_MEAN={}
def tmean(t):
    if t not in _MEAN:
        i=timg(t,'Diffuse'); a=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(-1,4)[::53,:3]; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); _MEAN[t]=a.mean(0)
    return _MEAN[t]
# ------------------------------------------------------------------ node helper
class G:
    def __init__(g,m,clear=False):
        g.mat=m; m.use_nodes=True; g.t=m.node_tree; g.x=0
        if clear: g.t.nodes.clear(); g.out=g.t.nodes.new('ShaderNodeOutputMaterial'); g.out.location=(3000,0)
        g._p=None
    def n(g,typ,ins=None,**kw):
        nd=g.t.nodes.new(typ); g.x+=40; nd.location=(g.x,-(g.x*7)%900)
        for k,v in kw.items(): setattr(nd,k,v)
        for k,v in (ins or {}).items():
            if v is None: continue
            s=nd.inputs[k]
            if hasattr(v,'is_output'): g.t.links.new(v,s)
            else: s.default_value=v
        return nd
    def m(g,op,a,b=0.,c=False,d=0.): return g.n('ShaderNodeMath',{0:a,1:b,2:d},operation=op,use_clamp=c).outputs[0]
    def mul(g,a,b): return g.m('MULTIPLY',a,b)
    def add(g,a,b): return g.m('ADD',a,b)
    def v(g,op,a,b=(0,0,0),s=None):
        d={0:a}
        if s is not None: d['Scale']=s
        else: d[1]=b
        r=g.n('ShaderNodeVectorMath',d,operation=op); return r.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else r.outputs[0]
    def mix(g,f,a,b,mode='MIX'):
        x=g.n('ShaderNodeMix',data_type='RGBA',blend_type=mode)
        for i,v in((0,f),(6,a),(7,b)):
            if hasattr(v,'is_output'): g.t.links.new(v,x.inputs[i])
            else: x.inputs[i].default_value=v if i==0 or len(v)==4 else (*v,1)
        return x.outputs[2]
    def fmix(g,f,a,b): return g.n('ShaderNodeMix',{0:f,2:a,3:b}).outputs[0]
    def pos(g):
        if g._p is None: g._p=g.n('ShaderNodeNewGeometry').outputs['Position']
        return g._p
    def sc(g,k,rot=0.,off=(0,0,0),src=None): return g.n('ShaderNodeMapping',{'Vector':src or g.pos(),'Scale':(k,)*3 if not hasattr(k,'__len__') else k,'Rotation':(0,0,rot),'Location':off}).outputs[0]
    def noise(g,scale,det=4,rough=.55,dist=0.,vec=None,col=False): return g.n('ShaderNodeTexNoise',{'Vector':vec or g.pos(),'Scale':scale,'Detail':det,'Roughness':rough,'Distortion':dist}).outputs[1 if col else 0]
    def rng(g,v,a,b,c=0.,d=1.,smooth=False): return g.n('ShaderNodeMapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR').outputs[0]
    def tex(g,t,k,vec,box=True): return g.n('ShaderNodeTexImage',{'Vector':vec},image=timg(t,k),**(dict(projection='BOX',projection_blend=.3) if box else {})).outputs[0]
    def hsv(g,c,h=.5,s=1.,v=1.): return g.n('ShaderNodeHueSaturation',{'Hue':h,'Saturation':s,'Value':v,'Color':c}).outputs[0]
    def sep(g,v): return g.n('ShaderNodeSeparateXYZ',{0:v}).outputs
    def bump(g,h,s,d,nrm=None): return g.n('ShaderNodeBump',{'Height':h,'Strength':s,'Distance':d,'Normal':nrm}).outputs[0]
    def ao(g,d,inside=False,samples=6): return g.n('ShaderNodeAmbientOcclusion',{'Distance':d},samples=samples,inside=inside).outputs['AO']
    def attr(g,name,out='Fac'): return g.n('ShaderNodeAttribute',attribute_name=name).outputs[out]
    def rand(g): return g.n('ShaderNodeObjectInfo').outputs['Random']
    def ramp(g,f,stops,mode='LINEAR'):
        r=g.n('ShaderNodeValToRGB',{'Fac':f}); e=r.color_ramp; e.interpolation=mode
        while len(e.elements)<len(stops): e.elements.new(.5)
        for i,(p,c) in enumerate(stops): e.elements[i].position=p; e.elements[i].color=c if len(c)==4 else (*c,1)
        return r.outputs[0]
    def bsdf(g,**k): return g.n('ShaderNodeBsdfPrincipled',{a.replace('_',' '):b for a,b in k.items()}).outputs[0]
    def cheap(g,s,avg,alpha=None,trans=0.):
        """full detail for everything the eye can see (also through glass, water and in mirrors); a simple surface for bounced light and shadows (much faster)"""
        d=g.n('ShaderNodeBsdfDiffuse',{'Color':avg if hasattr(avg,'is_output') else (*tuple(avg)[:3],1)}).outputs[0]
        if trans: d=g.n('ShaderNodeMixShader',{0:trans,1:d,2:g.n('ShaderNodeBsdfTranslucent',{'Color':(*[min(1,v*q) for v,q in zip(tuple(avg)[:3],(1.28,1.25,.72))],1)}).outputs[0]}).outputs[0]
        if alpha is not None: d=g.n('ShaderNodeMixShader',{0:alpha,1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:d}).outputs[0]
        lp=g.n('ShaderNodeLightPath').outputs; return g.n('ShaderNodeMixShader',{0:g.m('MAXIMUM',lp['Is Camera Ray'],g.m('MAXIMUM',lp['Is Singular Ray'],lp['Is Transmission Ray'])),1:d,2:s}).outputs[0]
    def surf(g,s,avg=None):
        if avg is not None: s=g.cheap(s,avg)
        g.t.links.new(s,g.out.inputs['Surface']); return g.mat
    def two(g,t,k,size,rot=1.2,ratio=2.37,nscale=None):
        """same picture at two sizes, blended by noise, so it never looks repeated"""
        f=g.rng(g.noise(nscale or .9/size,3),.42,.58); return g.mix(f,g.tex(t,k,g.sc(1/size)),g.tex(t,k,g.sc(1/(size*ratio),rot))) if k=='Diffuse' else g.fmix(f,g.tex(t,k,g.sc(1/size)),g.tex(t,k,g.sc(1/(size*ratio),rot)))
def mat(name): 
    m=bpy.data.materials.get(name)
    if m: return G(m,True)
    return G(bpy.data.materials.new(name),True)
def lin(r,g_,b): return srgb(r,g_,b)
def pbr(name,t,size,tint=None,amount=1.,rough=(.0,1.),bump=.6,dist=.012,grime=.4,gd=.6,grimecol=(.05,.04,.03),spec=.35,keep=None,var=.12,metal=0.,streak=0.,sat=1.,val=1.):
    """real photo surface. tint = our own colour (photo only gives the detail), None = photo colour"""
    g=mat(name); d=g.two(t,'Diffuse',size); 
    if tint is not None:
        r=g.v('MULTIPLY',d,tuple(1/np.maximum(tmean(t),.01))); c=g.v('MULTIPLY',tint if hasattr(tint,'is_output') else tuple(tint[:3]),g.mix(amount,(1,1,1,1),r))
    else: c=g.hsv(d,s=sat,v=val)
    if var: c=g.v('SCALE',c,s=g.rng(g.noise(.23,5),.3,.7,1-var,1+var))
    if streak: c=g.mix(g.mul(g.rng(g.noise(1.,5,.65,vec=g.v('MULTIPLY',g.pos(),(2.6,2.6,.12))),.5,.74),streak),c,(.07,.06,.05,1))
    if grime: c=g.mix(g.m('MULTIPLY',g.mul(g.m('SUBTRACT',1.,g.ao(gd)),1.6),g.mul(g.noise(2.1,6),grime*1.9),True),c,(*grimecol,1))
    ro=g.m('ADD',g.mul(g.two(t,'Rough',size),rough[1]),rough[0],True)
    return g.surf(g.bsdf(Base_Color=c,Roughness=ro,Metallic=metal,Specular_IOR_Level=spec,Normal=g.bump(g.two(t,'Displacement',size),bump,dist)),avg=tuple(tint[:3]) if tint is not None and not hasattr(tint,'is_output') else tuple(tmean(t)*val))
# ------------------------------------------------------------------ parts library
_LB={}
def part(name):
    """one cleaned model from assets/lib"""
    if name not in _LB:
        f=f'{AST}lib/{name}.blend'
        with bpy.data.libraries.load(f) as (a,b): b.objects=[name]
        o=b.objects[0]; me=o.data; me.name='Part '+name; _LB[name]=me; bpy.data.objects.remove(o)
        for m in me.materials:
            if m and m.node_tree:
                for n in m.node_tree.nodes:
                    if n.type=='TEX_IMAGE' and n.image: n.image.filepath=AST+'lib_tex/'+os.path.basename(n.image.filepath.replace('\\','/'))
    return _LB[name]
def library(name,meshes):
    c=bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in LIBC.children: LIBC.children.link(c)
    for o in list(c.objects): bpy.data.objects.remove(o)
    for i,m in enumerate(meshes): c.objects.link(bpy.data.objects.new(f'{name} {i:03d}',m))
    return c
def scatter(name,pts,rot,scl,kind,lib,coll,view=False):
    """thousands of light copies. rot: angle or (n,3); scl: number, (n,) or (n,3)"""
    n=len(pts)
    if not n: return None
    for o in find('^'+re.escape(name)+'$'): drop(o)
    P=np.asarray(pts,np.float32).reshape(n,3); r=np.asarray(rot,np.float32); r=np.c_[np.zeros(n),np.zeros(n),np.broadcast_to(r,(n,))] if r.ndim<2 else r; s=np.asarray(scl,np.float32); s=np.repeat(np.broadcast_to(s,(n,))[:,None],3,1) if s.ndim<2 else s
    me=bpy.data.meshes.new(name+' points'); me.vertices.add(n); me.vertices.foreach_set('co',P.ravel())
    for nm,v in(('rot',r),('scl',s)): a=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(v,np.float32).ravel())
    a=me.attributes.new('kind','INT','POINT'); a.data.foreach_set('value',np.broadcast_to(np.asarray(kind,np.int32),(n,)).astype(np.int32).copy()); me.update(); o=put(me,coll,name)
    ng=bpy.data.node_groups.new('Place '+name,'GeometryNodeTree'); ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N_=ng.nodes; L_=ng.links
    gi=N_.new('NodeGroupInput'); go=N_.new('NodeGroupOutput'); ip=N_.new('GeometryNodeInstanceOnPoints'); ci=N_.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=lib; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    def at_(nm,t): a=N_.new('GeometryNodeInputNamedAttribute'); a.data_type=t; a.inputs['Name'].default_value=nm; return next(q for q in a.outputs if q.enabled and q.name=='Attribute')
    e=N_.new('FunctionNodeEulerToRotation'); L_.new(at_('rot','FLOAT_VECTOR'),e.inputs[0]); L_.new(gi.outputs[0],ip.inputs['Points']); L_.new(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True; L_.new(at_('kind','INT'),ip.inputs['Instance Index']); L_.new(e.outputs[0],ip.inputs['Rotation']); L_.new(at_('scl','FLOAT_VECTOR'),ip.inputs['Scale']); L_.new(ip.outputs[0],go.inputs[0])
    md=o.modifiers.new('Place copies','NODES'); md.node_group=ng; md.show_viewport=view; return o
def fmesh(name,V,F,mats,mi=None,uv=None,attrs=None,smooth=False):
    """fast mesh. F = (n,k) array or list of lists; attrs = {name:(type,domain,array)}"""
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32)
    if isinstance(F,np.ndarray): L=F.ravel(); n=np.full(len(F),F.shape[1],np.int32)
    else: n=np.array([len(f) for f in F],np.int32); L=np.fromiter((i for f in F for i in f),np.int32,int(n.sum()))
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype(np.int32)); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(n)[:-1]].astype(np.int32))
    for m in mats: me.materials.append(bpy.data.materials[m] if isinstance(m,str) else m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is not None: u=me.uv_layers.new(name='UV'); u.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    for k,(t,d,a) in (attrs or {}).items(): x=me.attributes.new(k,t,d); x.data.foreach_set('color' if 'COLOR' in t else 'vector' if 'VECTOR' in t else 'value',np.asarray(a,np.float32 if t!='INT' else np.int32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(n),bool))
    me.update(calc_edges=True); me.validate(); return me
# ------------------------------------------------------------------ land heights and places
def pip(px,py,poly):
    px=np.asarray(px);py=np.asarray(py); c=np.zeros(px.shape,bool); P=np.asarray(poly,float)
    for (x0,y0),(x1,y1) in zip(P,np.roll(P,-1,0)):
        if y0==y1: continue
        m=((y0>py)!=(y1>py)); c^=m&(px<(x1-x0)*(py-y0)/(y1-y0)+x0)
    return c
COS40,SIN40=math.cos(math.radians(-40)),math.sin(math.radians(-40)); P2W=lambda x,y:(x*COS40-y*SIN40,x*SIN40+y*COS40); W2P=lambda x,y:(np.asarray(x)*COS40+np.asarray(y)*SIN40,-np.asarray(x)*SIN40+np.asarray(y)*COS40)
_l=next(o for o in bpy.data.objects if o.name.startswith('Land (real')); _v=np.empty(len(_l.data.vertices)*3,np.float32); _l.data.vertices.foreach_get('co',_v); _v=_v.reshape(-1,3); GXS=np.unique(_v[:,0]); GYS=np.unique(_v[:,1]); LZ=_v[:,2].reshape(len(GYS),len(GXS)).astype(float)
def Tz(x,y):
    """height of the visible land"""
    x=np.asarray(x,float);y=np.asarray(y,float); i=np.clip(np.searchsorted(GXS,x)-1,0,len(GXS)-2); j=np.clip(np.searchsorted(GYS,y)-1,0,len(GYS)-2); f=(x-GXS[i])/(GXS[i+1]-GXS[i]); q=(y-GYS[j])/(GYS[j+1]-GYS[j]); return (LZ[j,i]*(1-f)+LZ[j,i+1]*f)*(1-q)+(LZ[j+1,i]*(1-f)+LZ[j+1,i+1]*f)*q
_g=np.load(MD+'ground.npz'); GRD=_g['z'].astype(float); GE=float(_g['e'])
def Gz(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float); u=np.clip((x+GE)/20,0,GRD.shape[1]-1.001); v=np.clip((y+GE)/20,0,GRD.shape[0]-1.001); i=u.astype(int);j=v.astype(int); f=u-i;q=v-j
    return (GRD[j,i]*(1-f)+GRD[j,i+1]*f)*(1-q)+(GRD[j+1,i]*(1-f)+GRD[j+1,i+1]*f)*q
LN=json.load(open(MD+'lines.json')); BLD=json.load(open(MD+'buildings.json')); NH=np.array(json.load(open(MD+'nh66.json')))
_PL=lambda px,py:((px-981)*.2445,(436-py)*.2445)
SITE=np.array([P2W(*_PL(*p)) for p in [(535,80),(592,150),(700,168),(800,215),(880,268),(1010,285),(1150,340),(1260,362),(1370,430),(1500,500),(1640,575),(1800,612),(1705,862),(1600,838),(1490,765),(1400,728),(1280,738),(1275,772),(1070,768),(1118,680),(1045,618),(935,580),(870,520),(780,482),(690,440),(560,368),(520,300),(462,288)]])
def gsm(a,s): k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2);k/=k.sum(); return np.convolve(np.pad(a,3*s,'edge'),k,'valid')
from numpy import interp
hy=NH[:,0]; _w=gsm(NH[:,1],2); _e=gsm(NH[:,2],2); hc=(_w+_e)/2; hs=gsm(np.clip((_e-_w)/2,4.9,7.5),4)
def onMain(x,y,m=0): return np.abs(np.asarray(x)-interp(y,hy,hc))<interp(y,hy,hs)+5.6+m
_c=[np.array(p,float) for p in [W2P(-243,66),W2P(-234,71),(-216,-56),(-207,-32),(-200,-22),(-188,-18.6),(-165,-18),(-150,-16.4),(-136,-17),(-125,-15.4),(-117.4,-8.4),(-113.6,1.6),(-113.4,10),(-116,18),(-119.4,24.6),(-122,29)]]
ENTW=np.array([P2W(*(a+(b-a)*k/8)) for a,b in zip(_c,_c[1:]) for k in range(8)])
def nearEntry(x,y,d): x=np.asarray(x,float);y=np.asarray(y,float); return np.min(np.hypot(x[...,None]-ENTW[:,0],y[...,None]-ENTW[:,1]),-1)<d
RIVERS=[np.array(a['p']) for a in LN['areas'] if a['v']=='water' and len(a['p'])>300]
def inRiver(x,y):
    r=np.zeros(np.shape(x),bool)
    for a in RIVERS: r|=pip(x,y,a)
    return r
def resample(p,st):
    o=[tuple(p[0])]
    for a,b in zip(p,p[1:]):
        d=math.dist(a,b); n=max(1,int(math.ceil(d/st))); o+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
    return o
def smooth_me(me,ang=40): me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(ang)); return me
