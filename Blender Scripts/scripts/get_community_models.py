"""Downloads the chosen free models of the Blender community library (BlenderKit / Blendkit, free plan, no account) into "Free Models/<group>/<name>/". Two at a time with a pause.  python scripts/get_community_models.py <bk_pick.json>"""
import json,os,sys,re,time,uuid,urllib.request
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'Free Models'); UA={'User-Agent':'mangalore-walk-asset-tool/1.0','Accept':'*/*'}; P=json.load(open(sys.argv[1],encoding='utf-8'))
def blend(b): return b[:7]==b'BLENDER' or b[:4]==b'\x28\xb5\x2f\xfd' or b[:2]==b'\x1f\x8b'
def get(m):
    d=os.path.join(R,m['g'],m['folder']); p=os.path.join(d,m['folder']+'.blend')
    if os.path.exists(p) and os.path.getsize(p)>1000: return m,os.path.getsize(p),None
    F={f['t']:f['u'] for f in m['files']}; order=['resolution_4K','resolution_2K','blend'] if m.get('big') else ['resolution_2K','resolution_1K','blend']; err='no file'
    for t in [x for x in order if x in F]+['blend']:
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(F[t]+'?scene_uuid='+str(uuid.uuid4()),headers=UA),timeout=40)); u=r['filePath']
            if not re.match(r'https://[a-z0-9.\-]*\.(blendkit|blenderkit)\.com/',u): raise ValueError('strange address '+u[:40])
            b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=240).read()
            if not blend(b): raise ValueError('not a Blender file')
            os.makedirs(d,exist_ok=True); open(p+'.part','wb').write(b); os.replace(p+'.part',p); m['got']=t; time.sleep(.6); return m,len(b),None
        except Exception as e: err=str(e)[:90]; time.sleep(2)
    return m,0,err
if __name__=='__main__':
    t=time.time(); n=B=0; bad=[]
    with ThreadPoolExecutor(2) as X:
        for m,b,e in X.map(get,P):
            n+=1; B+=b
            if e: bad.append((m['name'],e))
            if n%25==0: print('%d of %d models, %.1f GB, %d s'%(n,len(P),B/2**30,time.time()-t),flush=True)
    print('DONE',n-len(bad),'models,',round(B/2**30,2),'GB, failed',len(bad),bad[:8],round(time.time()-t),'s')
