"""Blender: the drinks fridge of the shops gets a clear door, a lit inside and cold drinks on every shelf (invented brands, only colours). The first model is kept as free/glb/fridge_drinks.first.glb.
blender -b --factory-startup -P fill_fridge.py -- <check picture>   -> SourceFiles/Mangalore/free/glb/fridge_drinks.glb (slots fridge_drinks_main and fridge_goods; colours in the points, alpha = how much it shines)"""
import sys,os; A_=sys.argv[sys.argv.index('--')+1:]; D_=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])).replace('\\','/'); F=D_+'/../../../SourceFiles/Mangalore/free/glb/fridge_drinks'
import bpy,math,struct,json,shutil,numpy as np
src=open(D_+'/mlib.py',encoding='utf-8').read(); i=src.index('class GLB:'); e=min(x for x in(src.find('\nclass ',i+10),src.find('\ndef ',i+10),len(src)) if x>0); exec(src[i:e])
if not os.path.exists(F+'.first.glb'): shutil.copy(F+'.glb',F+'.first.glb')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F+'.first.glb'); o=next(q for q in bpy.data.objects if q.type=='MESH'); m=o.data; m.calc_loop_triangles(); nl=len(m.loops)
V=np.array([o.matrix_world@v.co for v in m.vertices]); L=np.empty(nl,int); m.loops.foreach_get('vertex_index',L); NN=np.empty(nl*3,np.float32); m.corner_normals.foreach_get('vector',NN); NN=NN.reshape(-1,3); U=np.empty(nl*2,np.float32); m.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2); T=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3); K=np.array([t.material_index for t in m.loop_triangles]); gl=[i for i,x in enumerate(m.materials) if 'glass' in x.name][0]
P=V[L[T]]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1)/2; pane=a>.5; lo,hi=P.min(1),P.max(1); ins=(lo[:,0]>-.366)&(hi[:,0]<.366)&(lo[:,1]>-.302)&(hi[:,1]<.236)&(lo[:,2]>.370)&(hi[:,2]<1.915)&~pane&(K!=gl); led=(K==gl)
def piece(mat,sel,col):
    t=T[sel].ravel(); u,iv=np.unique(t,return_inverse=True); c=np.repeat(np.array([col],np.float32),len(u),0) if len(np.shape(col))==1 else col[u]; return dict(mat=mat,P=V[L[u]],F=iv.reshape(-1,3),N=NN[u],UV=[np.c_[U[u][:,0],1-U[u][:,1]]],C=c)
prims=[piece('fridge_drinks_main',~ins&~pane&~led,(1,1,1,1)),piece('fridge_goods',ins,(.74,.77,.79,.22)),piece('fridge_goods',led,(.95,.97,1.,1.))]
# ---- drinks: a turned outline (radius, height, colour) each
cola,orange,lemon,water,mango,jeera=(.030,.010,.006),(.62,.19,.012),(.42,.50,.10),(.42,.55,.60),(.60,.30,.02),(.20,.09,.03); red,blue,green,yel,wh,sil=(.50,.018,.016),(.020,.060,.30),(.016,.20,.050),(.62,.42,.03),(.74,.74,.70),(.52,.53,.55)
def pet(liq,lab,band,cap,k=1.): t=tuple(min(1,v*1.7+.05) for v in liq); return [(0,0,liq),(.030,.0,liq),(.034,.008,liq),(.034,.058,liq),(.0342,.060,band),(.0342,.068,band),(.0342,.069,lab),(.0342,.128,lab),(.0342,.129,band),(.0342,.137,band),(.0335,.139,liq),(.031,.165,liq),(.022,.190,liq),(.0145,.204,t),(.0135,.212,t),(.0155,.2125,cap),(.0155,.228,cap),(0,.229,cap)]
def can(b1,b2): return [(0,0,sil),(.026,.0,sil),(.033,.010,b1),(.033,.045,b1),(.033,.046,b2),(.033,.072,b2),(.033,.073,b1),(.033,.108,b1),(.027,.120,sil),(.027,.122,sil),(.024,.119,sil),(0,.119,sil)]
def glas(liq,lab,cap): return [(0,0,liq),(.028,0,liq),(.030,.006,liq),(.030,.050,liq),(.0303,.052,lab),(.0303,.088,lab),(.030,.090,liq),(.028,.115,liq),(.016,.150,liq),(.0125,.175,liq),(.0125,.196,liq),(.0145,.197,cap),(.0145,.205,cap),(0,.206,cap)]
def big(liq,lab,band,cap): return [(r*1.17,z*1.20,c) for r,z,c in pet(liq,lab,band,cap)]
SH=[(.385,[big(water,blue,wh,blue),big(water,wh,blue,blue),big(water,blue,wh,wh),big(orange,orange,wh,orange)],.085),(.715,[pet(cola,red,wh,red),pet(orange,orange,green,orange),pet(lemon,green,yel,green),pet(cola,blue,wh,blue)],.076),(.995,[pet(mango,yel,red,red),pet(jeera,yel,green,yel),pet(cola,red,wh,red),pet(lemon,wh,green,green)],.076),(1.275,[can(red,wh),can(blue,sil),can(green,yel),can(orange,wh)],.071),(1.565,[glas(cola,red,sil),glas(orange,wh,orange),glas(mango,green,yel),glas(water,blue,sil)],.066)]
rg=np.random.default_rng(8); S=12; an=np.arange(S)*2*math.pi/S
def turn(prof,x,y,z,rot):
    r=np.array([p[0] for p in prof]); h=np.array([p[1] for p in prof]); c=np.array([p[2] for p in prof],np.float32); k=len(prof); pts=np.stack([np.outer(r,np.cos(an+rot))+x,np.outer(r,np.sin(an+rot))+y,np.repeat((h+z)[:,None],S,1)],-1); dr,dh=np.gradient(r),np.gradient(h); nz=-dr; nr=dh; q=np.hypot(nz,nr)+1e-9; N=np.stack([np.outer(nr/q,np.cos(an+rot)),np.outer(nr/q,np.sin(an+rot)),np.repeat((nz/q)[:,None],S,1)],-1); N[0]=(0,0,-1); N[-1]=(0,0,1)
    i=np.arange(k-1)[:,None]*S; j=np.arange(S); a0,b0=(i+j).ravel(),(i+(j+1)%S).ravel(); f=np.concatenate([np.stack([a0,b0,b0+S],1),np.stack([a0,b0+S,a0+S],1)]); C=np.c_[np.repeat(c,S,0),np.full(k*S,.13)]; return pts.reshape(-1,3),f,N.reshape(-1,3),C
Q=[]; off=0
for z,kinds,st in SH:
    n_=int(.62/st); xs=(np.arange(n_)-(n_-1)/2)*st; two=len(kinds[0])==12
    for ix,x in enumerate(xs):
        k=kinds[min(len(kinds)-1,int(ix/n_*len(kinds)))]; front=rg.choice([0,0,0,1,2],p=[.6,.14,.12,.09,.05])
        for iy in range(int(front),5):
            y=-.255+iy*st*1.02
            if y>.19: continue
            for lv in range(2 if two and rg.random()<.85 else 1): Q.append(turn(k,x+rg.normal(0,.0022),y+rg.normal(0,.003),z+lv*.1225,rg.random()*6.3))
b=np.cumsum([0]+[len(q[0]) for q in Q]); g=dict(mat='fridge_goods',P=np.concatenate([q[0] for q in Q]),F=np.concatenate([q[1]+b[i] for i,q in enumerate(Q)]),N=np.concatenate([q[2] for q in Q]),C=np.concatenate([q[3] for q in Q])); g['UV']=[np.zeros((len(g['P']),2))]
if (np.cross(g['P'][g['F'][:,1]]-g['P'][g['F'][:,0]],g['P'][g['F'][:,2]]-g['P'][g['F'][:,0]])*g['N'][g['F'][:,0]]).sum(1).mean()<0: g['F']=g['F'][:,::-1]
def join(L_): o_=np.cumsum([0]+[len(p['P']) for p in L_]); return dict(mat=L_[0]['mat'],P=np.concatenate([p['P'] for p in L_]),F=np.concatenate([p['F']+o_[i] for i,p in enumerate(L_)]),N=np.concatenate([p['N'] for p in L_]),UV=[np.concatenate([p['UV'][0] for p in L_])],C=np.concatenate([np.asarray(p['C'],np.float32) for p in L_]))
G=GLB(); G.add('fridge_drinks',[prims[0],join([prims[1],prims[2],g])]); G.save(F+'.glb'); print('@@ bottles',len(Q),'triangles',len(g['F']),'inside',int(ins.sum()),'led',int(led.sum()))
# ---- check picture
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F+'.glb'); from mathutils import Vector
for x in bpy.data.materials:
    x.use_nodes=True; t=x.node_tree; t.nodes.clear(); ou=t.nodes.new('ShaderNodeOutputMaterial'); bs=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(bs.outputs[0],ou.inputs[0]); bs.inputs['Roughness'].default_value=.2
    if 'goods' in x.name: c=t.nodes.new('ShaderNodeVertexColor'); c.layer_name=bpy.data.meshes[0].color_attributes[0].name; t.links.new(c.outputs[0],bs.inputs['Base Color'])
    else: c=t.nodes.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(os.path.abspath(F+'/../../tex/fridge_drinks_main_D.png')); t.links.new(c.outputs[0],bs.inputs['Base Color'])
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.6; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.location=(.5,-2.4,1.5); c.rotation_euler=(Vector((0,0,1.1))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.angle=.9; sc.render.resolution_x=800; sc.render.resolution_y=1000; sc.render.filepath=A_[0]; bpy.ops.render.render(write_still=True)
