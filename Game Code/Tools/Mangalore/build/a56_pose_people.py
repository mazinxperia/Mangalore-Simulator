"""Blender: the town people in recorded poses as light meshes. blender -b --factory-startup -P a56_pose_people.py -- <pylib> P1_stand P1_sit ... -> SourceFiles/Mangalore/glb/people_<P#>.glb (one mesh per pose, surfaces PC_*, PS_*)"""
import sys,os; A_=sys.argv[sys.argv.index('--')+1:]; D_=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])); sys.path[:0]=[D_]
import bpy,numpy as np,math
from mathutils import Matrix
import importlib.util
MH=D_+'/../../../SourceFiles/Player/mh/'; AN=D_+'/../../../SourceFiles/Player/mocap/out_mh/'; OUT=D_+'/../../../SourceFiles/Mangalore/'; src=open(D_+'/mlib.py',encoding='utf-8').read(); import struct,json; i=src.index('class GLB:'); j=src.find('\nclass ',i+10); k=src.find('\ndef ',i+10); e=min(x for x in(j,k,len(src)) if x>0); exec(src[i:e])
POSE=dict(stand=('AN_Idle',2.),sit=('AN_SitStool',1.),hand=('AN_HandOver',1.35),talk=('AN_Talk',2.2),talk2=('AN_Talk',6.1),phonel=('*AN_I_PhoneL',1.2),phoner=('*AN_I_PhoneR',1.2),folded=('*AN_I_Folded',1.5),pockets=('*AN_I_Pockets',1.5),behind=('*AN_I_Behind',1.5),umb=('*AN_I_Umbrella',1.5),old=('*AN_I_Old',1.5),heavy=('*AN_I_Heavy',1.5)); W={}      # * = 100STYLE clips
PROP=dict(phonel='hand_l',phoner='hand_r',umb='hand_r')
def glbparts(fn):
    b=open(fn,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); B=b[28+l:]; O=[]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; r=np.frombuffer(B,t,a['count']*c,o).reshape(-1,c); return r/255. if t=='u1' else r/65535. if t=='<u2' and a.get('normalized') else r
    for m in j['meshes']:
        for p in m['primitives']:
            A=p['attributes']; P,N=acc(A['POSITION']),acc(A['NORMAL']); z=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1).astype(float); O.append(dict(mat=j['materials'][p['material']]['name'],P=z(P),N=z(N),F=acc(p['indices']).reshape(-1,3).astype(int),UV=[acc(A[k]).astype(float) for k in sorted(A) if k.startswith('TEXCOORD')],C=acc(A['COLOR_0']).astype(float) if 'COLOR_0' in A else np.ones((len(P),4))))
    return O
NAME=next((n[4:] for n in A_ if n.startswith('out=')),'people'); A_=[n for n in A_ if not n.startswith('out=')]
for n in A_[1:]: W.setdefault(n.split('_')[0],[]).append(n.split('_')[1])
def load(f): b=set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=f); return list(set(bpy.data.objects)-b)
def nrm(V,F):
    N=np.zeros_like(V); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.cross(b-a,c-a); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def mesh(o,bones,up,keep=None):
    """per surface: points (world, metres), faces, uv sets, colours, weights; corners with different uv are split"""
    me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; nl=len(me.loops); lv=np.empty(nl,int); me.loops.foreach_get('vertex_index',lv); U=[]
    for l in me.uv_layers: u=np.empty(nl*2); l.data.foreach_get('uv',u); U.append(u.reshape(-1,2))
    C=np.ones((nl,4))
    if me.color_attributes:
        ca=me.color_attributes[0]; q=np.empty(len(ca.data)*4); ca.data.foreach_get('color',q); q=q.reshape(-1,4); C=q if ca.domain=='CORNER' else q[lv]
    T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3); mi=np.empty(len(me.loop_triangles),int); me.loop_triangles.foreach_get('material_index',mi); wt=np.zeros((len(V),len(bones)),np.float32)
    if up is not None:
        g=[up(x.name) for x in o.vertex_groups]
        for v in me.vertices:
            for e in v.groups: wt[v.index,g[e.group]]+=e.weight
        wt/=np.maximum(wt.sum(1,keepdims=True),1e-6)
    O=[]
    for s,mt in enumerate(me.materials):
        n=mt.name.split('.')[0] if mt else ''; t=T[mi==s]
        if not len(t) or (keep and not keep(n,len(t))): continue
        l=t.ravel(); key=np.concatenate([lv[l][:,None].astype(float),np.round(np.concatenate([u[l] for u in U],1),5) if U else np.zeros((len(l),0)),np.round(C[l],2)],1); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); f=l[first]; O.append(dict(name=n,V=V[lv[f]],vi=lv[f],F=inv.reshape(-1,3),U=[u[f]*[1,1] for u in U],C=C[f],W=wt[lv[f]]))
    return O
for p,PS in W.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30; N=load(MH+p+'_Clothes.fbx'); BA=next(o for o in N if o.type=='ARMATURE'); BM=next(o for o in N if o.type=='MESH'); N=load(MH+p+'_Face.fbx'); FA=next(o for o in N if o.type=='ARMATURE'); FM=next(o for o in N if o.type=='MESH'); BL=[b.name for b in BA.data.bones]; BI={k:i for i,k in enumerate(BL)}; par={b.name:(b.parent.name if b.parent else None) for b in FA.data.bones}
    def up(n):
        while n and n not in BI: n=par.get(n)
        return BI.get(n,BI['head'])
    parts=[]
    for q in mesh(BM,BL,up): q['mat']='PS_%s_Body'%p if q['name']=='PC_Body' else 'PC_ShirtWhite' if p=='P3' and q['name']=='PC_Shirt' else q['name']; parts.append(q)
    big=max(np.bincount([f.material_index for f in FM.data.polygons])); FMn=[m.name if m else '' for m in FM.data.materials]; cnt=np.bincount([f.material_index for f in FM.data.polygons],minlength=len(FMn))
    dec=FM.modifiers.new('d','DECIMATE'); dec.ratio=.42; dg=bpy.context.evaluated_depsgraph_get()
    for m_ in [m for m in FM.modifiers if m.type=='ARMATURE']: m_.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get(); nm=bpy.data.meshes.new_from_object(FM.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); FM.modifiers.clear(); FM.data=nm; head=int(cnt.argmax())
    for q in mesh(FM,BL,up):
        k='Face' if q['name']==FMn[head].split('.')[0] else 'EyeL' if 'eyeLeft' in q['name'] else 'EyeR' if 'eyeRight' in q['name'] else None
        if k: q['mat']=f'PS_{p}_{k}'; parts.append(q)
    for k in('Hair',):
        if os.path.exists(MH+f'{p}_{k}.fbx'):
            for o in load(MH+f'{p}_{k}.fbx'):
                if o.type!='MESH': continue
                for q in mesh(o,BL,None): q['mat']=f'PS_{p}_{k}'; hc=np.array([0,.015,q['V'][:,2].max()-.115]); d_=q['V']-hc; q['V']=hc+d_*(1+.006/np.maximum(np.linalg.norm(d_,axis=1,keepdims=True),.05)); q['W']=np.zeros((len(q['V']),len(BL)),np.float32); q['W'][:,BI['head']]=1; parts.append(q)
    R0={b.name:np.array(BA.matrix_world@b.matrix_local) for b in BA.data.bones}; G=GLB(); acts={}
    for ps in PS:
        an,t=POSE[ps]
        if an not in acts: L=load((AN+an if an[0]!='*' else AN+'../out_style/'+an[1:])+'.fbx'); acts[an]=next(o for o in L if o.type=='ARMATURE')
        a=acts[an]; sc.frame_set(int(t*30),subframe=t*30%1); dg=bpy.context.evaluated_depsgraph_get(); ae=a.evaluated_get(dg); M=np.zeros((len(BL),4,4))
        ra={b.name:np.array(a.matrix_world@b.matrix_local) for b in a.data.bones}; P={b.name:np.array(ae.matrix_world@b.matrix) for b in ae.pose.bones}
        # turn of every bone against its rest, put on this person's own skeleton (own lengths)
        done={}
        def world(n):
            if n in done: return done[n]
            b=BA.data.bones[n]; pn=b.parent.name if b.parent else None; loc=np.linalg.inv(R0[pn])@R0[n] if pn else R0[n].copy()
            if n in P:
                pa=pn
                la=np.linalg.inv(ra[pa])@ra[n] if pa in ra else ra[n]; lp=np.linalg.inv(P[pa])@P[n] if pa in P else P[n]; d=np.linalg.inv(la)@lp; q=np.eye(4); q[:3,:3]=d[:3,:3]
                if n in('pelvis','root') or not pn: s=R0['pelvis'][2,3]/max(ra['pelvis'][2,3],1e-3); q[:3,3]=d[:3,3]*s
                loc=loc@q
            done[n]=(world(pn)@loc) if pn else loc; return done[n]
        for n in BL: M[BI[n]]=world(n)@np.linalg.inv(R0[n])
        prim=[]; lo=9.
        for q in parts: B_=np.einsum('vb,bij->vij',q['W'],M); X=np.einsum('vij,vj->vi',B_[:,:3,:3],q['V'])+B_[:,:3,3]; q['X']=X; lo=min(lo,X[:,2].min()) if q['mat'].startswith('PC_Sandal') else lo
        for q in parts:
            X=q['X'].copy(); X[:,2]-=lo if lo<8 else 0; f=q['F']; uni,inv=np.unique(q['vi'],return_inverse=True); Vv=np.zeros((len(uni),3)); Vv[inv]=X; n=nrm(Vv,inv[f])[inv]; UV=[np.c_[u[:,0],1-u[:,1]] for u in q['U'][:4]] or [np.zeros((len(X),2))]; prim.append(dict(mat=q['mat'],P=X,F=f,N=n,UV=UV if len(UV)>1 else UV*2,C=np.clip(q['C'],0,1)))
        if ps in PROP:      # a phone at the ear or an umbrella over the head, in the hand of this pose
            hb=PROP[ps]; W_=lambda n:np.array(world(n))[:3,3]-[0,0,lo if lo<8 else 0]; sd=hb[-1]; hand,mid,idx,pin=W_(hb),W_('middle_01_'+sd),W_('index_01_'+sd),W_('pinky_01_'+sd); fw=mid-hand; fw/=np.linalg.norm(fw); ac=idx-pin; ac-=fw*ac.dot(fw); ac/=np.linalg.norm(ac); pn=np.cross(fw,ac); head_=W_('head')+[0,0,.08]; pc=(hand+mid)/2; pn*=1 if (head_-pc).dot(pn)>0 else -1
            if ps=='umb':
                for q in glbparts(OUT+'glb/v2_umbrella_c.glb'): prim.append(dict(q,P=q['P']+pc+pn*.022))      # the origin of the umbrella is the place of the grip
            else:
                c=pc+pn*.030+fw*.03; ax=np.stack([ac,fw,pn],1); h_=np.array([.037,.077,.0045]); P_=[];N_=[];F_=[]
                for k_ in range(3):
                    for s_ in(-1,1):
                        n_=np.zeros(3); n_[k_]=s_; u_,v_=[e for e in range(3) if e!=k_]; b0=len(P_)
                        for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1)): e_=n_*h_; e_=e_.copy(); e_[u_]=a_*h_[u_]; e_[v_]=b_*h_[v_]; P_.append(c+ax@e_); N_.append(ax@n_)
                        t_=[[b0,b0+1,b0+2],[b0,b0+2,b0+3]]; e1=P_[b0+1]-P_[b0]; e2=P_[b0+2]-P_[b0]; F_+=t_ if np.cross(e1,e2).dot(N_[b0])>0 else [r_[::-1] for r_ in t_]
                prim.append(dict(mat='P_Plastic',P=np.array(P_),F=np.array(F_),N=np.array(N_),UV=[np.zeros((len(P_),2)),np.zeros((len(P_),2))],C=np.tile([.012,.012,.014,1.],(len(P_),1))))
        G.add(f'SM_{p}_{ps}',prim); print('POSE',p,ps,'tris',sum(len(q['F']) for q in parts),'height',round(max(q['X'][:,2].max() for q in parts)-lo,2),'low',round(lo,3),flush=True)
    G.save(OUT+f'glb/{NAME}_{p}.glb')
print('ALLPOSED')
