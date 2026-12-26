"""Blender -> Unreal: peaked cap and belt for the security guard, made to fit the man. -- <project>   Writes Models/PeopleParts.glb (origin at the feet, metres)"""
import bpy,bmesh,sys,os,math
import numpy as np
ROOT=sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.fbx_import(filepath=ROOT+'/SourceFiles/Player/SK_Man.fbx')
ob=next(o for o in bpy.data.objects if o.type=='MESH'); me=ob.data; W=np.array(ob.matrix_world); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@W[:3,:3].T+W[:3,3]
MI=np.empty(len(me.polygons),int); me.polygons.foreach_get('material_index',MI); N=[m.name for m in me.materials]; LV=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',LV); LT=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',LT); LM=np.repeat(MI,LT)
part=lambda *k:V[np.unique(LV[np.isin(LM,[i for i,n in enumerate(N) if any(q in n for q in k)])])]
shoe=part('Shoe'); head=part('Skin','Hair'); head=head[(head[:,2]>1.60)&(abs(head[:,0])<.14)]; jean=part('Jeans'); shirt=part('Shirt'); print('SHOE y',shoe[:,1].min().round(3),shoe[:,1].max().round(3),'height',V[:,2].max().round(3))
for z in np.arange(1.62,1.84,.02): s=head[abs(head[:,2]-z)<.012]; len(s) and print('SL',z.round(2),s[:,0].min().round(3),s[:,0].max().round(3),s[:,1].min().round(3),s[:,1].max().round(3))
for z in(1.0,1.02,1.04,1.06,1.08): s=np.r_[jean,shirt]; s=s[abs(s[:,2]-z)<.012]; s=s[abs(s[:,0])<.26]; len(s) and print('WA',round(z,2),s[:,0].min().round(3),s[:,0].max().round(3),s[:,1].min().round(3),s[:,1].max().round(3))
F=-1 if abs(shoe[:,1].min())>abs(shoe[:,1].max()) else 1
def ell(z,g=0.):
    s=head[abs(head[:,2]-z)<.014]; return (s[:,0].max()-s[:,0].min())/2+g,(s[:,1].max()-s[:,1].min())/2+g,(s[:,1].max()+s[:,1].min())/2
M={n:bpy.data.materials.new(n) for n in('MP_Cap','MP_CapPeak','MP_Badge','MP_Belt')}; me2=bpy.data.meshes.new('SM_Guard_Cap'); [me2.materials.append(M[n]) for n in('MP_Cap','MP_CapPeak','MP_Badge')]; bm=bmesh.new(); K=48
zt=head[:,2].max(); zb=zt-.088; a,b,cy=ell(zb+.01,.007); a2,b2,_=ell(zb+.035,.007); a=max(a,a2); b=max(b,b2)
def ring(a,b,z,dy=0.,tilt=0.): return [bm.verts.new((a*math.sin(t),cy+dy+F*b*math.cos(t),z+tilt*math.cos(t))) for t in(2*math.pi*k/K for k in range(K))]
def skin(r,s,mi,flip=F>0):
    for k in range(K): q=(r[k],r[(k+1)%K],s[(k+1)%K],s[k]); f=bm.faces.new(q if flip else q[::-1]); f.material_index=mi; f.smooth=True
L=[(a-.002,b-.002,zb,0,0,1),(a,b,zb,0,0,1),(a,b,zb+.038,0,0,1),(a+.003,b+.003,zb+.040,0,0,0),(a+.021,b+.024,zb+.066,F*.004,.012,0),(a+.030,b+.034,zb+.084,F*.004,.017,0),(a+.026,b+.030,zb+.093,F*.004,.019,0),(a*.55,b*.55,zt+.022,F*.002,.013,0),(a*.12,b*.12,zt+.024,0,.004,0)]
R=[ring(p,q,z,dy,ti) for p,q,z,dy,ti,_ in L]; [skin(R[i],R[i+1],L[i+1][5]) for i in range(len(R)-1)]; f=bm.faces.new(R[-1] if F>0 else R[-1][::-1]); f.smooth=True
# peak in front
P=13; up=[];dn=[];ou=[];od=[]
for i in range(P):
    t=math.radians(-62+124*i/(P-1)); c=math.cos(math.radians(-90+180*i/(P-1))); x,y=(a+.001)*math.sin(t),cy+F*(b+.001)*math.cos(t); d=.055*c**.7 if c>0 else 0; up.append(bm.verts.new((x,y,zb+.011))); dn.append(bm.verts.new((x,y,zb+.007))); X,Y,Z=x*1.02,y+F*d,zb+.009-.028*(d/.055); ou.append(bm.verts.new((X,Y,Z+.002))); od.append(bm.verts.new((X,Y,Z-.002)))
for i in range(P-1):
    for q in((up[i],up[i+1],ou[i+1],ou[i]),(dn[i+1],dn[i],od[i],od[i+1]),(ou[i],ou[i+1],od[i+1],od[i])):
        try: f=bm.faces.new(q); f.material_index=1; f.smooth=True
        except ValueError: pass
y=cy+F*(b+.013); z=zb+.052
g=[bm.verts.new((.017*math.sin(t),y+F*(.004 if k%2 else .001),z+.020*math.cos(t))) for k,t in enumerate(2*math.pi*k/12 for k in range(12))]; f=bm.faces.new(g); f.material_index=2
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me2); bm.free()
s=np.r_[jean,shirt]; s=s[(abs(s[:,2]-1.035)<.03)&(abs(s[:,0])<.24)]; A,B,CY=s[:,0].max()+.004,(s[:,1].max()-s[:,1].min())/2+.004,(s[:,1].max()+s[:,1].min())/2; print('BELT',A.round(3),B.round(3),'CAP',round(a,3),round(b,3),round(zb,3),'front',F)
sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; o=bpy.data.objects.new('SM_Guard_Cap',me2); sc.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=ROOT+'/SourceFiles/Models/PeopleParts.glb',export_format='GLB',export_materials='EXPORT',export_yup=True,export_animations=False,export_normals=True); print('ALLDONE',flush=True); os._exit(0)
