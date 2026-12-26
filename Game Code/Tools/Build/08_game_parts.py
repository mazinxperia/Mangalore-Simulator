"""Blender -> Unreal: parts that move. Floor 14 with a real lift opening and flat doorway, the flat you can visit, lift car, lift door leaf, flat door.
-- <project>   Writes Models/Game.glb and adds places to Layout/game_places.json"""
import bpy,bmesh,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
ROOT=sys.argv[sys.argv.index('--')+1]; src=open(ROOT+'/Tools/Build/01_export_shapes.py',encoding='utf-8').read(); K=math.sqrt(.5); FZ=14*3.05; C40,S40=math.cos(math.radians(-40)),math.sin(math.radians(-40)); PLAN=np.array([[C40,S40],[-S40,C40]])
# same cutting and surface mapping as all other shapes
env=dict(bpy=bpy,bmesh=bmesh,np=np,math=math,re=re,json=json,Vector=Vector,Matrix=Matrix,PLAN=PLAN,ROOT=ROOT,SH={}); a=src.index('GLASS={'); b=src.index('par={}'); exec(src[a:b],env); a=src.index('def shape('); b=src.index("clean=lambda"); exec(src[a:b],env); shape=env['shape']; clean=lambda s:re.sub(r'_+','_',re.sub(r'[^A-Za-z0-9]+','_',s)).strip('_')
def names(me): return [m.name if m else '' for m in me.materials]
def filt(me,kill,name):
    m=me.copy(); m.name=name; bm=bmesh.new(); bm.from_mesh(m); N=names(m); D=[f for f in bm.faces if kill(f.calc_center_median(),N[min(f.material_index,len(N)-1)],f)]; bmesh.ops.delete(bm,geom=D,context='FACES'); bm.to_mesh(m); bm.free(); print('CUT',name,len(D)); return m
def boxes(me,L):
    """add plain boxes (x0,x1,y0,y1,z0,z1,material)"""
    bm=bmesh.new(); bm.from_mesh(me); N=names(me)
    for x0,x1,y0,y1,z0,z1,m in L:
        if m not in N: me.materials.append(bpy.data.materials[m]); N.append(m)
        v=[bm.verts.new(p) for p in((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
        for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6),(3,0,4,7),(1,2,6,5)): f=bm.faces.new([v[i] for i in q]); f.material_index=N.index(m)
    bm.to_mesh(me); bm.free(); return me
T=bpy.data.meshes['Lift Hall and Corridors']
def kill(c,m,f):
    u,v=(c.x+c.y)*K,(c.x-c.y)*K
    if m=='Lift Steel' and abs(v)<.474 and 2.412<u<2.458 and .01<c.z<2.12 : return True
    if 11.5<c.x<11.68 and .249<c.y<1.091 and c.z<2.09 and m in('Door Walnut','Door Groove','Steel'): return True
    return m=='Lobby White' and 11.645<c.x<11.695 and abs(c.y)<1.38 and all(11.645<w.co.x<11.695 for w in f.verts)
H=filt(T,kill,'Lift Hall 14'); boxes(H,[(11.65,11.69,-1.37,.25,0,2.9,'Lobby White'),(11.65,11.69,1.09,1.37,0,2.9,'Lobby White'),(11.65,11.69,.25,1.09,2.10,2.9,'Lobby White'),(11.58,11.80,.25,1.09,-.002,.013,'Marble Dark Brown')])
F0=bpy.data.meshes['Flat 3 BHK (furnished)']; F=filt(F0,lambda c,m,f:(m=='Walnut' and .28<c.x<1.28 and 8.80<c.y<8.92) or (m=='Gold Line' and .3<c.x<.5 and 8.70<c.y<8.88),'Flat to visit')
def wm(o): return (wm(o.parent)@o.matrix_parent_inverse@o.matrix_basis) if o.parent else o.matrix_basis.copy()
pick=None; allf=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.data==F0:
        t=wm(o)@Vector((.78,8.86,1.)); p=PLAN@np.array((t.x,t.y)); allf.append((o.name,[round(float(v),2) for v in p],round(t.z,2)))
        if abs(p[0]-11.74)<.3 and abs(p[1]-.78)<.3 and 42<t.z<45: pick=o
print('FLATS',allf,'pick',pick.name if pick else None)
new=lambda n:bpy.data.meshes.new(n); S_='Lift Steel'; w,d,h=.86,1.72,2.25; cy=.86; cz=.90
CAR=boxes(new('Lift Car'),[(x0,x1,y0-cy,y1-cy,z0-cz,z1-cz,m) for x0,x1,y0,y1,z0,z1,m in([(-w,w,-.05,d,-.10,0,'Stair Granite'),(-w-.03,-w,0,d,0,h,S_),(w,w+.03,0,d,0,h,S_),(-w-.03,w+.03,d,d+.03,0,h,S_),(-w-.03,w+.03,-.03,d+.03,h,h+.05,'Rail White'),(-w+.05,w-.05,d-.008,d-.003,.95,2.1,'Mirror Clear'),(-w+.05,w-.05,d-.055,d-.03,.88,.92,'Steel'),(-.86,-.47,-.03,.03,0,h,S_),(.47,.86,-.03,.03,0,h,S_),(-.47,.47,-.03,.03,2.10,h,S_),(w-.02,w-.004,.12,.32,.85,1.75,S_),(w-.024,w-.02,.15,.29,1.55,1.68,'Hall Black'),(w-.026,w-.024,.20,.24,1.58,1.65,'Lift Digits')]+[(s*(w-.055),s*(w-.03),.40,d-.12,.88,.92,'Steel') if s>0 else (-(w-.03),-(w-.055),.25,d-.12,.88,.92,'Steel') for s in(1,-1)]+[(x-.12,x+.12,.30,d-.30,h-.012,h-.004,'Lift Lamp') for x in(-w*.55,0,w*.55)]+[(w-.028,w-.02,.155+j*.047,.185+j*.047,.92+i*.057,.95+i*.057,'Rail White') for i in range(10) for j in range(3)])])
LEAF=boxes(new('Lift Leaf'),[(-.235,.235,-.015,.015,.016,2.10,S_)])
DW=.80; DOOR=boxes(new('Flat Door'),[(-.022,.022,-DW,0,.012,2.07,'Door Walnut')]+[(s*.023 if s>0 else -.027,s*.027 if s>0 else -.023,-DW+.05,-DW+.10,.93,1.17,'Steel') for s in(1,-1)]+[(.040 if s>0 else -.058,.058 if s>0 else -.040,-DW+.062,-DW+.195,1.05,1.075,'Steel') for s in(1,-1)]+[(.02 if s>0 else -.05,.05 if s>0 else -.02,-DW+.064,-DW+.084,1.05,1.075,'Steel') for s in(1,-1)]+[(-.0245,.0245,-DW*.62-.004,-DW*.62+.004,.03,2.05,'Door Groove'),(-.0245,.0245,-DW+.02,-.02,1.46,1.468,'Door Groove'),(-.0245,.0245,-DW+.02,-.02,.70,.708,'Door Groove')])
sc=bpy.data.scenes.new('X'); bpy.context.window.scene=sc; PM={}; out={}
def pm(m): return PM.setdefault(m.name,bpy.data.materials.new('MI_'+clean(m.name)))
for me,cell in((H,5),(F,5),(CAR,0),(LEAF,0),(DOOR,0)):
    L=[]
    for suf,m in shape(me,False,cell,0):
        nm='SM_'+clean(me.name)+'_'+suf; [m.materials.__setitem__(i,pm(q)) for i,q in enumerate(m.materials) if q]; m.name=nm; sc.collection.objects.link(bpy.data.objects.new(nm,m)); L.append(nm)
    out[me.name]=L
bpy.ops.export_scene.gltf(filepath=ROOT+'/SourceFiles/Models/Game.glb',export_format='GLB',use_active_scene=True,export_materials='EXPORT',export_yup=True,export_animations=False,export_normals=True)
FL=np.diag([1,-1,1])
def tr(M): R=np.array(M,float)[:3,:3]; t=np.array(M,float)[:3,3]; q=Matrix((FL@R@FL).tolist()).to_quaternion(); return [round(float(v),4) for v in(t[0]*100,-t[1]*100,t[2]*100,q.x,q.y,q.z,q.w)]
PM_=Matrix(((C40,-S40,0,0),(S40,C40,0,0),(0,0,1,0),(0,0,0,1))); D_=Matrix(((K,K,0,0),(-K,K,0,0),(0,0,1,0),(0,0,0,1))); at=lambda u,z:PM_@Matrix.Translation((K*u,K*u,z))@D_
json.dump(dict(parts=out,flat=tr(wm(pick)),hall=tr(PM_@Matrix.Translation((0,0,FZ))),lift=tr(at(2.60+cy,cz)),top=round(FZ*100,1),land=[tr(at(2.435,0)),tr(at(2.435,FZ))],door=tr(PM_@Matrix.Translation((11.625,1.075,FZ))),call=[tr(PM_@Matrix.Translation((2.375*math.cos(math.radians(62.5)),2.375*math.sin(math.radians(62.5)),z+1.1))) for z in(0,FZ)]),open(ROOT+'/SourceFiles/Layout/game_places.json','w')); print('GAME',{k:len(v) for k,v in out.items()}); print('ALLDONE',flush=True); os._exit(0)
