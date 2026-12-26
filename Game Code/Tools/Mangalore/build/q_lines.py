"""How straight are the painted lines? For every triangle near the middle of a road: does the sideways number (UV0.x) grow by one metre per metre? args: <pylib> [x y r]"""
import sys; sys.path[:0]=[sys.argv[1],'.']
import json,struct,glob,os,numpy as np
OUT='../../../SourceFiles/Mangalore/glb/'; tot={}; ex=[]
A3=[float(v) for v in sys.argv[2:5]] if len(sys.argv)>4 else None
for f in sorted(glob.glob(OUT+'roads_[0-9][0-9].glb')):
    b=open(f,'rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); o=28+k
    def acc(i,t,c): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(b,t,a['count']*c,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    T={}
    for n in j['nodes']:
        if 'mesh' in n: T[n['mesh']]=n.get('translation',[0,0,0])
    for mi,m in enumerate(j['meshes']):
        for p in m['primitives']:
            mat=j['materials'][p['material']]['name']
            if not mat.startswith('Road_'): continue
            P=acc(p['attributes']['POSITION'],'<f4',3).astype(float)+T.get(mi,[0,0,0]); U=acc(p['attributes']['TEXCOORD_0'],'<f4',2).astype(float); ia=j['accessors'][p['indices']]; F=acc(p['indices'],{5125:'<u4',5123:'<u2'}[ia['componentType']],1).astype(np.int64).reshape(-1,3)
            X=P[F][:,:,[0,2]]; u=U[F][:,:,0]; e1,e2=X[:,1]-X[:,0],X[:,2]-X[:,0]; det=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; ok=abs(det)>1e-4; d1,d2=u[:,1]-u[:,0],u[:,2]-u[:,0]; g=np.stack([(d1*e2[:,1]-d2*e1[:,1]),(d2*e1[:,0]-d1*e2[:,0])],1)/np.where(ok,det,1)[:,None]; G=np.hypot(g[:,0],g[:,1]); near=(abs(u).min(1)<.35)&ok; ar=abs(det)/2; bad=near&((G>1.35)|(G<.70)); q=tot.setdefault(mat,[0.,0.,0]); q[0]+=ar[near].sum(); q[1]+=ar[bad].sum(); q[2]+=int(bad.sum())
            c=X.mean(1); 
            if A3:
                s=np.flatnonzero(near&(np.hypot(c[:,0]-A3[0],c[:,1]+A3[1])<A3[2]))
                for i in s[:14]: ex.append((mat,np.round(X[i],2).tolist(),np.round(u[i],2).tolist(),round(float(G[i]),2)))
            else:
                for i in np.flatnonzero(bad)[:2]: ex.append((os.path.basename(f),mat,round(float(c[i,0]),1),round(float(-c[i,1]),1),round(float(G[i]),2)))
for k,v in tot.items(): print(k,'near the middle %.0f m2, crooked %.0f m2 = %.1f %%, triangles %d'%(v[0],v[1],100*v[1]/max(v[0],1),v[2]))
for e in ex[:26]: print(e)
