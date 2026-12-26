"""Blender: the three free temple towers ("Indian Temples" by yanix, CC BY 4.0) as game landmarks: gopuram (gate tower), vimana (tower with dome), mandapam (open hall). Metres, origin at the foot middle, entrance to -y; vertex colour R = height 0..1, G = open sky (dark in corners).
blender -b --factory-startup -P a114_temples.py -- <pylib> -> glb/temples.glb, tex/T_MG_Temple1..3_D.png"""
import sys,os; A_=sys.argv[sys.argv.index('--')+1:]; D_=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])).replace('\\','/'); sys.path[:0]=[D_]
import bpy,numpy as np,math,struct,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src=open(D_+'/mlib.py',encoding='utf-8').read(); i=src.index('class GLB:'); j=src.find('\nclass ',i+10); k=src.find('\ndef ',i+10); exec(src[i:min(x for x in(j,k,len(src)) if x>0)])
OUT=D_+'/../../../SourceFiles/Mangalore/'; F=os.path.expanduser('~').replace('\\','/')+'/Documents/Mangalore simulator/Blender Models/Free Models/Sketchfab/temples/temples.glb'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F); S={}
for o in bpy.data.objects:
    if o.type=='MESH': S.setdefault(o.data.materials[0].name.split('.')[0],[]).append(o)
G=GLB(); rg=np.random.default_rng(1)
for mat,name,num in(('Temple_03','SM_LM_Gopuram',3),('Temple_01','SM_LM_Vimana',1),('Temple_02','SM_LM_Mandapam',2)):
    V=[];FA=[];N=[];U=[];b=0
    for o in S[mat]:
        me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world); nl=len(me.loops); lv=np.empty(nl,int); me.loops.foreach_get('vertex_index',lv); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; cn=np.empty(nl*3); me.corner_normals.foreach_get('vector',cn); Q=np.linalg.inv(M[:3,:3]).T; cn=cn.reshape(-1,3)@Q.T; cn/=np.maximum(np.linalg.norm(cn,axis=1,keepdims=True),1e-9); uv=np.empty(nl*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',T)
        key=np.c_[lv,np.round(uv,5),np.round(cn,2)]; _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); V.append(co[lv[first]]); N.append(cn[first]); U.append(np.c_[uv[first][:,0],1-uv[first][:,1]]); FA.append(inv.ravel()[T].reshape(-1,3)+b); b+=len(first)
    V,N,U,FA=np.concatenate(V)/100.,np.concatenate(N),np.concatenate(U),np.concatenate(FA); lo,hi=V.min(0),V.max(0); V-=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]; H=V[:,2].max(); w=hi-lo
    if name=='SM_LM_Gopuram' and w[1]>w[0]: V=V[:,[1,0,2]]*[1,-1,1]; N=N[:,[1,0,2]]*[1,-1,1]
    t=BVHTree.FromPolygons([Vector(v) for v in V],[tuple(int(q) for q in f) for f in FA],all_triangles=True); vis=np.ones(len(V)); R=rg.normal(size=(14,3)); R/=np.linalg.norm(R,axis=1)[:,None]
    for q in range(len(V)):
        n=Vector(N[q]); p=Vector(V[q])+n*.03; h=0;c=0
        for r in R:
            d=Vector(r); d=d if d.dot(n)>0 else -d; c+=1; h+=t.ray_cast(p,d,1.6)[0] is not None
        vis[q]=1-h/c
    _,pid=np.unique(np.round(V,3),axis=0,return_inverse=True); pid=pid.ravel(); lab=np.arange(pid.max()+1); TP=pid[FA]      # pieces that hang together (one figure, one ledge) get one number
    for _i in range(400):
        mn=lab[TP].min(1); new=lab.copy(); [np.minimum.at(new,TP[:,c_],mn) for c_ in range(3)]; new=new[new]
        if (new==lab).all(): break
        lab=new
    comp=lab[pid]; uq,ci=np.unique(comp,return_inverse=True); lo_=np.full((len(uq),3),1e9); hi_=-lo_; [np.minimum.at(lo_[:,c_],ci,V[:,c_]) for c_ in range(3)]; [np.maximum.at(hi_[:,c_],ci,V[:,c_]) for c_ in range(3)]; big=np.linalg.norm((hi_-lo_)[:,:2],axis=1)>3.4; rd=np.where(big,0.,.08+.92*np.random.default_rng(7).random(len(uq))); print('PIECES',name,len(uq),'big',int(big.sum()),'rounds',_i,flush=True)
    C=np.c_[V[:,2]/H,np.clip(vis,0,1),rd[ci],np.ones(len(V))]; G.add(name,[dict(mat=f'P_Temple{num}',P=V,F=FA,N=N,UV=[U,U],C=C)]); print('TEMPLE',name,'size',(V.max(0)-V.min(0)).round(2),'tris',len(FA),'open',vis.mean().round(2),flush=True)
    im=S[mat][0].data.materials[0].node_tree.nodes; im=next(n.image for n in im if n.type=='TEX_IMAGE'); im.filepath_raw=OUT+f'tex/T_MG_Temple{num}_D.png'; im.file_format='PNG'; im.save(); px=np.empty(len(im.pixels),'f4'); im.pixels.foreach_get(px); px=px.reshape(-1,4)[::97,:3]; print('PICTURE',num,im.size[:],'mean',px.mean(0).round(3),flush=True)
G.save(OUT+'glb/temples.glb'); print('ALLDONE')
