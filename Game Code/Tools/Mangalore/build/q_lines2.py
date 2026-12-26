"""Painted lines that jump: neighbours that share a corner must agree on the sideways number there. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],'.']
import json,struct,glob,numpy as np
OUT='../../../SourceFiles/Mangalore/glb/'; H=np.zeros(4); N=0; worst=[]
for f in sorted(glob.glob(OUT+'roads_'+(sys.argv[2] if len(sys.argv)>2 else '[0-9][0-9]')+'.glb')):
    b=open(f,'rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); o=28+k
    def acc(i,t,c): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(b,t,a['count']*c,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    T={n['mesh']:n.get('translation',[0,0,0]) for n in j['nodes'] if 'mesh' in n}
    for mi,m in enumerate(j['meshes']):
        PP=[];UU=[];JJ=[]
        for p in m['primitives']:
            if not j['materials'][p['material']]['name'].startswith('Road_'): continue
            a=p['attributes']; PP.append(acc(a['POSITION'],'<f4',3).astype(float)+T.get(mi,[0,0,0])); UU.append(acc(a['TEXCOORD_0'],'<f4',2).astype(float))
        if not PP: continue
        P=np.concatenate(PP); U=np.concatenate(UU); key=np.round(P[:,[0,2]]*200).astype(np.int64); q,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); u=U[:,0]; lo=np.full(len(q),9e9); hi=-lo; np.minimum.at(lo,inv,u); np.maximum.at(hi,inv,u); c=(abs(lo)<.5)&(abs(hi)<.8); d=(hi-lo)[c]; N+=len(d); H+=[(d>.03).sum(),(d>.06).sum(),(d>.12).sum(),(d>.25).sum()]
print('corners near the middle',N,'| jump over 3, 6, 12, 25 cm in %:',np.round(100*H/N,1))
