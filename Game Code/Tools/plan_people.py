"""Finds free walking lines for the people from the walk map: Layout/people.json (wishes) -> Layout/people_ready.json (checked places and routes). Run before 55_ue_people.py"""
import json,math,os,heapq
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=json.load(open(P+'/Saved/Shots/walk_map.json')); st=d['step']; G={}
for i,j,z in d['cells']: G.setdefault((i,j),[]).append(z)
def ok(i,j,z,r): return all(any(abs(q-z)<.3 for q in G.get((i+a,j+b),[])) for a in range(-r,r+1) for b in range(-r,r+1))
def snap(x,y,z,r):
    i0,j0=round(x/st),round(y/st); C=sorted(((a*a+b*b,i0+a,j0+b) for a in range(-14,15) for b in range(-14,15)))
    return next(((i,j) for _,i,j in C if ok(i,j,z,r)),None)
def path(a,b,z,r):
    H=[(0,0,a,None)]; came={}; best={a:0}
    while H:
        _,g,n,p=heapq.heappop(H)
        if n in came: continue
        came[n]=p
        if n==b: L=[]; 
        if n==b:
            while n: L.append(n); n=came[n]
            return L[::-1]
        for di,dj in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            m=(n[0]+di,n[1]+dj); c=g+math.hypot(di,dj)
            if m in came or c>=best.get(m,1e9) or not ok(*m,z,r): continue
            best[m]=c; heapq.heappush(H,(c+math.dist(m,b),c,m,n))
def clear(a,b,z,r): n=max(2,int(math.dist(a,b)*2)); return all(ok(round(a[0]+(b[0]-a[0])*k/n),round(a[1]+(b[1]-a[1])*k/n),z,r) for k in range(n+1))
def straight(L,z,r):
    o=[L[0]]; i=0
    while i<len(L)-1: j=next(k for k in range(len(L)-1,i,-1) if k==i+1 or clear(L[i],L[k],z,r)); o.append(L[j]); i=j
    return o
out=[]
for e in json.load(open(P+'/SourceFiles/Layout/people.json')):
    if e.get('fixed'): out.append(e); print(e['name'],'fixed place'); continue
    R=e['route']; r=2 if len(R)>1 else 1; z=R[0][2]; S=[snap(*p[:2],z,r) for p in R]
    if None in S: print(e['name'],'NO PLACE',S); continue
    W=[S[0]]
    if len(S)>1:
        for a,b in zip(S,S[1:]+S[:1]):
            q=path(a,b,z,r)
            if not q: print(e['name'],'no way',a,b); W=None; break
            W+=straight(q,z,r)[1:]
        if W: W=W[:-1]
    if W: e['route']=[[round(i*st,2),round(j*st,2),z] for i,j in W]; out.append(e); print(e['name'],len(W),'points',round(sum(math.dist(a,b) for a,b in zip(W,W[1:]+W[:1]))*st),'m',e['route'][:3])
json.dump(out,open(P+'/SourceFiles/Layout/people_ready.json','w'),indent=0)
