"""All building models of the plan -> glb/house_XX.glb (about 40 models each) and archetypes_meta.json (places for boards, lamps, doors). args: <pylib> [workers=3]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import concurrent.futures as cf,glob,os
def job(q):
    import houses; g,L=q; G=GLB(); M={}; t=0
    for i,d in L:
        try: m=houses.build(d['kind'],d['a'],d['b'],d['nf'],d['seed'],tuple(d['ell']) if d['ell'] else None)
        except Exception as e: import traceback; M[i]=dict(error=str(e)[:200]+traceback.format_exc()[-300:]); continue
        O=m.merged(); G.add(f'SM_H_{i:03d}',O); z=max(p['P'][:,2].max() for p in O); M[i]=dict(tris=m.tris(),top=round(float(z),2),**{k:([[round(float(v),3) if not isinstance(v,str) else v for v in q] for q in m.meta[k]] if k!='door' else [round(float(v),2) for v in m.meta['door']] if m.meta['door'] else None) for k in('boards','lamps','door')}); t+=m.tris()
    G.save(OUT+f'glb/house_{g:02d}.glb'); return g,t,M
if __name__=='__main__':
    A=json.load(open(OUT+'archetypes.json')); [os.remove(f) for f in glob.glob(OUT+'glb/house_*.glb')]; I=list(enumerate(A)); J=[(k,I[k*36:(k+1)*36]) for k in range((len(I)+35)//36)]; M={}; T=0
    with cf.ProcessPoolExecutor(int(next((q[8:] for q in sys.argv if q.startswith('workers=')),6))) as ex:
        for g,t,m in ex.map(job,J): M.update(m); T+=t; say('file',g,'triangles',t)
    json.dump(M,open(OUT+'archetypes_meta.json','w')); print('models',len(M),'triangles',T,'errors',[(k,A[k]['kind'],v['error'][-160:]) for k,v in M.items() if 'error' in v][:5]); say('ALLDONE')
