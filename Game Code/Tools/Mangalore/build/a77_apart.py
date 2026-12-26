"""Nobody stands inside somebody else or inside a thing: of two people closer than 62 cm the standing one goes; free models (chairs, crates, pots, plants ...) that reach into a person go. Run after a53, a69 to a73. args: <pylib> [write]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json; from scipy.spatial import cKDTree
I_=OUT+'inst/'; J=json.load(open(I_+'index.json')); W='write' in sys.argv; M={m['name']:m for m in json.load(open(OUT+'free/models.json'))['models']}; R=lambda e:np.fromfile(I_+e['file']+'.bin',np.float32).reshape(e['n'],-1); gone={}
def put(e,a): e['n']=int(len(a)); a.astype(np.float32).tofile(I_+e['file']+'.bin')
A=[R(e) for e in J['People']]; own=np.repeat(np.arange(len(A)),[len(a) for a in A]); ix=np.concatenate([np.arange(len(a)) for a in A]); P=np.concatenate([a[:,:3] for a in A])/100.; sit=np.array(['sit' in J['People'][o]['mesh'] for o in own]); drop=np.zeros(len(P),bool)
for a,b in sorted(cKDTree(P).query_pairs(.62)):
    if drop[a] or drop[b]: continue
    drop[b if sit[a] or not sit[b] else a]=True
say('people',len(P),'one inside another',int(drop.sum())); keep=~drop
if W:
    for k,e in enumerate(J['People']): put(e,A[k][keep[own==k]])
T=cKDTree(P[keep]); st=sit[keep]
for g in('Clutter','Street','Yards','Details','Median','Green','Trees','YardTrees','Shore','Life'):
    for e in J.get(g,[]):
        n=e['mesh'].split('/')[-1]
        if not e['mesh'].startswith('Free/') or n not in M: continue
        if W and M[n].get('sink') and g in('Clutter','Street','Details') and not e.get('sunk'): a=R(e); a[:,2]-=M[n]['sink']*100*a[:,7]; put(e,a); e['sunk']=1      # scans with open borders stand a little in the ground
        a=R(e); s=M[n]['size']; seat=any(w in n for w in('chair','stool','bench')); r=min(.30*(s[0]+s[1])*float(np.median(a[:,7])) if not M[n].get('foliage') or 'tree' in n else .22*(s[0]+s[1]),1.4) if 'tree' not in n and 'palm' not in n and 'mango' not in n else .35; d,i=T.query(a[:,:3]/100.); hit=(d<r+(.0 if seat else .12))&(np.abs(a[:,2]/100.-P[keep][i.clip(0,len(st)-1)][:,2])<1.6); hit&=~(seat&st[i.clip(0,len(st)-1)])
        if hit.sum(): gone[g+' '+n]=int(hit.sum())
        if W and hit.sum(): put(e,a[~hit])
say('groups',sorted({k.split()[0] for k in gone})); say('things inside people',sum(gone.values()),dict(sorted(gone.items(),key=lambda q:-q[1])[:14]))
if W: json.dump(J,open(I_+'index.json','w'),indent=0)
say('ALLDONE')
