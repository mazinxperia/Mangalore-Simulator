"""Free trees in two parts: leaves keep their area from far (Nanite), wood does not (it became big torn triangles). Writes glb/sp_XX.glb and doubles the kinds in index.json (same places). args: <pylib>"""
import sys,json,struct,os,glob; sys.path[:0]=[sys.argv[1]]; R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..').replace('\\','/')+'/SourceFiles/Mangalore/'; J=json.load(open(R+'inst/index.json')); W=('bark','trunk','wood','branch','stem'); names=sorted({k['mesh'][5:] for g in('Trees','YardTrees') for k in J[g] if k['mesh'].startswith('Free/') and not k['mesh'].endswith('_wood')}); ok=[]; skip=[]; out=[]
for n in names:
    f=(glob.glob(R+f'free/**/{n}.glb',recursive=True) or [None])[0]
    if not f: skip.append(n); continue
    b=open(f,'rb').read(); jl=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+jl]); rest=b[20+jl:]; M=j['meshes']; mat=lambda p:j['materials'][p['material']]['name'].lower(); P=[p for m in M for p in m['primitives']]; w=[p for p in P if any(q in mat(p) for q in W)]; l=[p for p in P if p not in w]
    if not w or not l or len(M)!=1: skip.append(n); continue
    nd=next(i for i,q in enumerate(j['nodes']) if q.get('mesh')==0); j['meshes']=[dict(M[0],name=n,primitives=l),dict(M[0],name=n+'_wood',primitives=w)]; j['nodes'][nd]['name']=n; j['nodes'].append({**{k:v for k,v in j['nodes'][nd].items() if k!='children'},'mesh':1,'name':n+'_wood'}); q=next((q for q in j['nodes'] if nd in q.get('children',[])),None); (q['children'] if q else j['scenes'][0]['nodes']).append(len(j['nodes'])-1)
    t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); o=struct.pack('<III',0x46546C67,2,12+8+len(t)+len(rest))+struct.pack('<II',len(t),0x4E4F534A)+t+rest; open(R+f'glb/sp_{n}.glb','wb').write(o); ok.append(n); out.append(f'sp_{n}')
S=set(ok)
for g in('Trees','YardTrees'):
    L=[]
    for k in J[g]:
        if k['mesh'].endswith('_wood'): continue
        n=k['mesh'][5:]
        if k['mesh'].startswith('Free/') and n in S: c=k.get('coll0',k.get('coll',0)); L+=[dict(k,coll=c,coll0=c,split=1),dict(k,mesh=k['mesh']+'_wood',coll=0,coll0=c,split=1)]
        else: L.append(k)
    J[g]=L
t=json.dumps(J); open(R+'inst/index.json','w').write(t); json.dump(out,open(R+'free/split.json','w')); print('split',len(ok),ok[:40],'left',skip)
