"""before the workers: which squares changed (or lack), take their old files away (Unreal remembers files from its start), write the shares. args: <workers> [all]"""
import json,os,sys,glob; W=int(sys.argv[1]); AL='all' in sys.argv; ROOT=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..').replace('\\','/')+'/'; R=ROOT+'SourceFiles/Mangalore/squares/'; F=ROOT+'Content/Mangalore/Squares/'; os.makedirs(F,exist_ok=True); S=json.load(open(R+'squares.json'))['squares']; done={}
for f in sorted(glob.glob(R+'done_*.json'),key=os.path.getmtime): done.update(json.load(open(f)))
todo=[q for q in sorted(S) if AL or done.get(q)!=S[q]['h'] or not os.path.exists(F+q+'.umap')]; old=[f for f in os.listdir(F) if f.endswith('.umap') and (f[:-5] in set(todo) or f[:-5] not in S)]
for f in old: os.remove(F+f)
for f in glob.glob(R+'done_*.json'): os.remove(f)
json.dump({q:h for q,h in done.items() if q in S and q not in set(todo)},open(R+'done_00.json','w')); T=sorted(todo,key=lambda q:-S[q]['n'])
for i in range(W): json.dump(sorted(T[i::W]),open(R+f'share_{i}.json','w'))
print('squares',len(S),'to make',len(todo),'old files taken away',len(old))
# the exe only packs levels that are listed by name (DirectoriesToAlwaysCook takes no levels)
p=ROOT+'Config/DefaultEditor.ini'; t=open(p,encoding='utf-8').read(); c=t.find('; ---- city squares'); t=(t[:c] if c>=0 else t).rstrip()+'\n\n; ---- city squares (written by Tools/Mangalore/build/squares_prep.py, keep at the end)\n[AlwaysCookMaps]\n'+'\n'.join('+Map=/Game/Mangalore/Squares/'+q for q in sorted(S))+'\n'; open(p,'w',encoding='utf-8').write(t)
