"""How far cloth may move in the wind: alpha of the points, 0 = held, 1 = free lower edge. Before, all was 1, sacks and brooms too. Writes into glb/details.glb and life.glb. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
for fn in('details','life'):
    b=bytearray(open(OUT+f'glb/{fn}.glb','rb').read()); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(bytes(b[20:20+n])); base=28+n
    def at(i): q=j['accessors'][i]; v=j['bufferViews'][q['bufferView']]; return base+v.get('byteOffset',0)+q.get('byteOffset',0),q['count'],q['componentType'],v.get('byteStride')
    for m in j['meshes']:
        for p in m['primitives']:
            if j['materials'][p['material']]['name']!='P_Cloth': continue
            o,c,t,_=at(p['attributes']['POSITION']); P=np.frombuffer(b,'<f4',c*3,o).reshape(-1,3).copy(); oi,ci,ti,_=at(p['indices']); F=np.frombuffer(b,{5125:'<u4',5123:'<u2'}[ti],ci,oi).reshape(-1,3).astype(int); oc,k,tc,st=at(p['attributes']['COLOR_0']); assert tc==5121 and k==c
            _,w=np.unique(np.round(P*500).astype(int),axis=0,return_inverse=True); w=w.ravel(); e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); _,l=cc(coo_matrix((np.ones(len(e)),(w[e[:,0]],w[e[:,1]])),shape=(w.max()+1,)*2),False); l=l[w]; y=P[:,1]; hi=np.full(l.max()+1,-1e9); lo=-hi; np.maximum.at(hi,l,y); np.minimum.at(lo,l,y); h=(hi-lo)[l]; a=np.clip((hi[l]-y)/np.maximum(h,1e-3),0,1)
            if 'Clothes' in m['name']: a=a**1.2
            elif 'Stall' in m['name']: a=np.where((hi[l]>1.7)&(h>.06),a**1.5*.55,0)      # only the roof cloth and its hanging edge
            else: a=a*0
            C=np.frombuffer(b,'u1',c*4,oc).reshape(-1,4).copy(); C[:,3]=(a*255).round(); b[oc:oc+c*4]=C.tobytes(); print(m['name'],'free edge',round(float(a.max()),2),'mean',round(float(a.mean()),2))
    open(OUT+f'glb/{fn}.glb','wb').write(b)
print('ALLDONE')
