"""Writes "Free Models/LIST AND LICENCES.md": every downloaded model with maker, licence and link."""
import json,os
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'Free Models'); P=json.load(open(R+'/ph_pick.json')); B=json.load(open(R+'/bk_pick.json',encoding='utf-8')); G={}
for m in P:
    if os.path.exists(f"{R}/{m['g']}/{m['id']}/{m['id']}.blend"): G.setdefault(m['g'],[]).append((m['id'].replace('_',' '),'Poly Haven','CC0 (free for everything)','https://polyhaven.com/a/'+m['id'],m['id']))
for m in B:
    if os.path.exists(f"{R}/{m['g']}/{m['folder']}/{m['folder']}.blend"): G.setdefault(m['g'],[]).append((m['name'],m['by'] or '?','CC0 (free for everything)' if m['lic']=='cc_zero' else 'BlenderKit Royalty Free (games allowed, do not pass the model on)','https://www.blenderkit.com/asset-gallery-detail/'+m['vid']+'/',m['folder']))
d=R+'/Shop and stall things'
for f in sorted(os.listdir(d)):
    if f.startswith('acg_'): G.setdefault('Shop and stall things',[]).append((f[4:],'ambientCG','CC0 (free for everything)','https://ambientcg.com/a/'+f[4:],f))
n=sum(map(len,G.values())); o=[f'# Free models: {n} pieces','','Downloaded on 23 December 2026. None of them is marked "NoAI". The walls in "Walls made in Blender" are our own (scripts/make_walls.py).','The BlenderKit library is called Blendkit now. Its Royalty Free models may be used in a game, but not passed on as single files.','']
for g in sorted(G): o+=[f'## {g} ({len(G[g])})','','| Model | Maker | Licence | Link | Folder |','|---|---|---|---|---|']+['| '+' | '.join(str(x).replace('|','/') for x in r)+' |' for r in sorted(G[g],key=lambda r:r[0].lower())]+['']
open(R+'/LIST AND LICENCES.md','w',encoding='utf-8').write('\n'.join(o)); print(n,{g:len(v) for g,v in sorted(G.items())})
