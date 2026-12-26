"""ambientCG (CC0): scanned bread, cakes and fruit for bakeries and stalls -> "Free Models/Shop and stall things/acg_<name>/"."""
import os,io,zipfile,urllib.request,time
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'Free Models','Shop and stall things')
for n in '3DBread001 3DBread002 3DBread005 3DBread007 3DBread008 3DBread010 3DBread011 3DBread013 3DCake001 3DPastry001 3DPastry002 3DPastry003 3DCookie001 3DMango001 3DMelon001 3DCucumber001'.split():
    d=os.path.join(R,'acg_'+n)
    if os.path.isdir(d) and os.listdir(d): continue
    for q in('LQ-2K-JPG','HQ-2K-JPG'):
        try: b=urllib.request.urlopen(urllib.request.Request(f'https://ambientcg.com/get?file={n}_{q}.zip',headers={'User-Agent':'mangalore-walk-asset-tool/1.0'}),timeout=90).read(); break
        except Exception as e: b=None; print(n,q,str(e)[:60])
    if not b: continue
    os.makedirs(d,exist_ok=True); z=zipfile.ZipFile(io.BytesIO(b)); k=0
    for i in z.infolist():
        f=os.path.basename(i.filename)
        if i.is_dir() or not f.lower().endswith(('.jpg','.png','.obj','.mtl','.usdc','.usd','.usda','.fbx','.glb','.gltf','.bin','.blend','.tres','.mtlx')): continue
        open(os.path.join(d,f),'wb').write(z.read(i)); k+=1
    print(n,round(len(b)/1048576),'MB',k,'files',flush=True); time.sleep(.4)
