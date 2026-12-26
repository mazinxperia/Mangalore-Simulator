"""Where can things hang on a house? Runs the house generator again for every one of the 439 models (same seeds, nothing is written) and notes all windows, doors, free wall pieces, flat roofs, tanks and railings. -> SourceFiles/Mangalore/anchors.json. args: <pylib>
window: [x,y,z of the lower middle, nx,ny (outwards), width, height, kind]   door: the same   wall: [x,y (left end seen from outside), ex,ey, nx,ny, length, z0, z1, [[a,b,c,d] openings]]
roof: [x0,x1,y0,y1,z,parapet, sheet 0/1, stair room 0/1]   tank: [x,y,z]   rail: [x0,y0,x1,y1,z]"""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; import concurrent.futures as cf
def one(q):
    i,d=q; import houses,kit; R=dict(win=[],door=[],wall=[],roof=[],tank=[],rail=[]); K={k:getattr(houses,k) for k in('window','door','wall','terrace','tank','rail')}; r=lambda *v:[round(float(a),3) for a in v]
    at=lambda M,x,y,z:M[:,:3]@np.array([x,y,z])+M[:,3]
    def window(m,M,a,b,c,dd,kind='wood',*ar,**kw): p=at(M,(a+b)/2,0,c); R['win'].append(r(*p,-M[0,1],-M[1,1],b-a,dd-c)+[kind]); return K['window'](m,M,a,b,c,dd,kind,*ar,**kw)
    def door(m,M,a,b,c,dd,*ar,**kw): p=at(M,(a+b)/2,0,c); R['door'].append(r(*p,-M[0,1],-M[1,1],b-a,dd-c)); return K['door'](m,M,a,b,c,dd,*ar,**kw)
    def wall(m,M,L,z0,z1,ops,*ar,**kw): p=at(M,0,0,0); R['wall'].append(r(p[0],p[1],M[0,0],M[1,0],-M[0,1],-M[1,1],L,z0+p[2],z1+p[2])+[[r(*o[:4]) for o in ops]]); return K['wall'](m,M,L,z0,z1,ops,*ar,**kw)
    def terrace(m,out,z,style,tanks=1,mumty=True): Q=houses.rects(out); b=max(Q,key=lambda q:(q[1]-q[0])*(q[3]-q[2])); R['roof'].append(r(*b,z,.8)+[int(style=='sheet' and b[1]-b[0]>4 and b[3]-b[2]>4),int(bool(mumty) and b[1]-b[0]>5.5 and b[3]-b[2]>5.5)]); return K['terrace'](m,out,z,style,tanks,mumty)
    def tank(m,x,y,z,*ar,**kw): R['tank'].append(r(x,y,z)); return K['tank'](m,x,y,z,*ar,**kw)
    def rail(m,M,a,b,z,kind,h=1.,y=0.): p,q=at(M,a,y,z),at(M,b,y,z); R['rail'].append(r(p[0],p[1],q[0],q[1],p[2])); return K['rail'](m,M,a,b,z,kind,h,y)
    for k,f in dict(window=window,door=door,wall=wall,terrace=terrace,tank=tank,rail=rail).items(): setattr(houses,k,f)
    try: m=houses.build(d['kind'],d['a'],d['b'],d['nf'],d['seed'],tuple(d['ell']) if d['ell'] else None); O=m.merged(); R['top']=round(float(max(p['P'][:,2].max() for p in O)),2); R['tris']=int(m.tris())
    except Exception as e: R['error']=repr(e)[:200]
    for k,f in K.items(): setattr(houses,k,f)
    R.update(kind=d['kind'],a=d['a'],b=d['b'],nf=d['nf']); return i,R
if __name__=='__main__':
    A=json.load(open(OUT+'archetypes.json')); O={}
    with cf.ProcessPoolExecutor(7) as ex:
        for i,r in ex.map(one,list(enumerate(A)),chunksize=6): O[i]=r
    json.dump(O,open(OUT+'anchors.json','w')); M=json.load(open(OUT+'archetypes_meta.json')); bad=[i for i in O if abs(O[i].get('top',0)-M[str(i)].get('top',0))>.02]
    print('models',len(O),'errors',[(i,v['error']) for i,v in O.items() if 'error' in v][:4],'not the same as the built model',len(bad),bad[:8]); print({k:sum(len(v[k]) for v in O.values()) for k in('win','door','wall','roof','tank','rail')},'triangles',sum(v.get('tris',0) for v in O.values()))
    import collections; print(collections.Counter((v['kind'],v['nf']) for v in O.values()).most_common(40)); say('done')
