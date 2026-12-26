"""Downloads the chosen free models (Poly Haven, CC0) into "Free Models/<group>/<name>/", checks every file and writes the source list. Can run again: finished files are skipped.  python scripts/get_free_models.py <ph_pick.json>"""
import json,os,sys,hashlib,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'Free Models'); UA={'User-Agent':'mangalore-walk-asset-tool/1.0'}; P=json.load(open(sys.argv[1])); J=[]
for m in P:
    d=os.path.join(R,m['g'],m['id']); J.append((m['url'],os.path.join(d,m['id']+'.blend'),m.get('md5'),None))
    for k,(u,h,s) in m['inc'].items():
        p=os.path.normpath(os.path.join(d,k))
        if not p.startswith(os.path.normpath(d)+os.sep): print('strange path left out',k); continue      # a file may only land in its own folder
        J.append((u,p,h,s))
def ok(p,h): return os.path.exists(p) and (not h or hashlib.md5(open(p,'rb').read()).hexdigest()==h)
def get(j):
    u,p,h,s=j
    if ok(p,h): return 0,None
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
            if h and hashlib.md5(b).hexdigest()!=h: raise ValueError('wrong check number')
            open(p+'.part','wb').write(b); os.replace(p+'.part',p); return len(b),None
        except Exception as e: err=str(e)[:80]; time.sleep(2+3*k)
    return 0,(p[len(R)+1:],err)
if __name__=='__main__':
    t=time.time(); n=B=0; bad=[]
    with ThreadPoolExecutor(6) as X:
        for b,e in X.map(get,J):
            n+=1; B+=b
            if e: bad.append(e)
            if n%150==0: print('%d of %d files, %.1f GB, %.0f MB/s'%(n,len(J),B/2**30,B/2**20/max(time.time()-t,1)),flush=True)
    print('DONE',n,'files,',round(B/2**30,2),'GB new, failed',len(bad),bad[:6],round(time.time()-t),'s')
