"""Parts of the real buildings that stick out onto a driving lane (a boat as decoration, signs on posts, steps) are cut out of the models: connected pieces, whole. -> glb/real_*.glb again. args: <pylib> [do]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; import glob,os
z=np.load(OUT+'life/lanes.npz'); rk=np.repeat(z['rank'],np.diff(z['first'])); T=cKDTree(z['P'][rk<=3]); PL=json.load(open(OUT+'real/placed.json'))['placed']; by={}
for p in PL: by.setdefault(p['model'],[]).append(p)
DO='do' in sys.argv; BLK=[]; tot=0
def acc(b,j,base,i): q=j['accessors'][i]; v=j['bufferViews'][q['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[q['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[q['type']]; o=base+v.get('byteOffset',0)+q.get('byteOffset',0); return np.frombuffer(b,t,q['count']*k,o).reshape(-1,k),o,t
for f in sorted(glob.glob(OUT+'glb/real_*.glb')):
    b=bytearray(open(f,'rb').read()); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(bytes(b[20:20+n])); base=28+n; ch=0
    for m in j['meshes']:
        idn=m['name'].split('_',2)[2]; pl=by.get(idn,[])
        if not pl: continue
        A=[(acc(b,j,base,p['attributes']['POSITION'])[0][:,[0,2,1]]*[1,-1,1],*acc(b,j,base,p['indices'])) for p in m['primitives']]; V=np.concatenate([a[0] for a in A]); o=np.r_[0,np.cumsum([len(a[0]) for a in A])]; F=np.concatenate([a[1].reshape(-1,3).astype(int)+o[i] for i,a in enumerate(A)]); _,w=np.unique(np.round(V*100).astype(int),axis=0,return_inverse=True); w=w.ravel(); e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); _,l=cc(coo_matrix((np.ones(len(e)),(w[e[:,0]],w[e[:,1]])),shape=(w.max()+1,)*2),False); lt=l[w[F[:,0]]]; c=V[F].mean(1); bad=np.zeros(len(F),bool)
        for p in pl:
            s=c*[p['sx'],p['sy'],p.get('sz',p['sx'])]; x=p['x']+s[:,0]*np.cos(p['th'])-s[:,1]*np.sin(p['th']); y=p['y']+s[:,0]*np.sin(p['th'])+s[:,1]*np.cos(p['th']); d,i=T.query(np.stack([x,y,np.zeros(len(x))+p['z']],1)); h=p['z']+s[:,2]-T.data[i][:,2]; q=np.hypot(x-T.data[i][:,0],y-T.data[i][:,1]); bad|=(q<1.35)&(h>.25)&(h<3.6)
        if not bad.any(): continue
        ids=np.unique(lt[bad]); k=np.isin(lt,ids); ex=V[F[k]].reshape(-1,3); sz=np.ptp(ex,0); big=[int(q) for q in ids if np.ptp(V[F[lt==q]].reshape(-1,3),0)[:2].max()>14]; tot+=1; say(idn,pl[0]['name'][:34],'on the lane',int(bad.sum()),'pieces',len(ids),'their size',sz.round(1),'too big to cut',len(big))
        if DO:
            small=[q for q in ids if np.ptp(V[F[lt==q]].reshape(-1,3),0)[:2].max()<9 and not idn.startswith('C_')]; k=np.isin(lt,small)
            if idn=='P157': yc=np.full(l.max()+1,-1e9); np.maximum.at(yc,lt,V[F][:,:,1].max(1)); k|=yc[lt]<-1.2; say('  boat and what lies in front',int(k.sum()))
            t0=0
            for a in A: nt=a[1].size//3; G=a[1].reshape(-1,3).copy(); kk=k[t0:t0+nt]; G[kk]=G[kk][:,:1]; b[a[2]:a[2]+G.nbytes]=G.astype(a[3]).tobytes(); t0+=nt
            ch=1
        left=bad&~k if DO else bad
        for p in pl:
            s=c[left]*[p['sx'],p['sy'],p.get('sz',p['sx'])]; BLK.append(np.stack([p['x']+s[:,0]*np.cos(p['th'])-s[:,1]*np.sin(p['th']),p['y']+s[:,0]*np.sin(p['th'])+s[:,1]*np.cos(p['th']),p['z']+s[:,2]],1))
    if ch: open(f,'wb').write(b); say('written',os.path.basename(f))
np.save(OUT+'life/blocked.npy',np.concatenate(BLK) if BLK else np.zeros((0,3))); say('meshes with parts on a lane',tot,'ALLDONE')
