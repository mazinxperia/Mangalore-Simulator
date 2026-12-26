"""where the twelve walkers near the player are in the running game (log of getall)"""
import os,re,time,math
from manpos import where,cmd,L
def ask(c):
    n=os.path.getsize(L); cmd(c); time.sleep(.8); f=open(L,'rb'); f.seek(n); return f.read().decode('utf-8','ignore')
m=where(); t=ask('getall BP_Person_C Tags'); names=[]; cur=None
for l in t.splitlines():
    q=re.search(r'PersistentLevel\.([A-Za-z0-9_]+)\.Tags',l)
    if q: cur=q.group(1)
    if 'Crowd' in l and cur: names.append(cur)
p=ask('getall CapsuleComponent RelativeLocation'); v=ask('getall BP_Person_C bHidden'); print('man',[round(a) for a in m]); 
for n in names:
    q=[l for l in p.splitlines() if n+'.' in l and 'RelativeLocation' in l]; a=[float(x)/100 for x in re.findall(r'[XYZ]=(-?[\d.]+)',q[-1])] if q else None; h=[l.split('=')[-1].strip() for l in v.splitlines() if n+'.bHidden' in l]; print(n[-10:],[round(x) for x in a] if a else None,'distance %.0f'%math.hypot(a[0]-m[0],a[1]-m[1]) if a else '',h)
b=ask('getall BP_CrowdNear_C K'); print([l[-60:] for l in b.splitlines() if 'CrowdNear' in l][:2]); b=ask('getall BP_CrowdNear_C Folk'); print(len([l for l in b.splitlines() if 'BP_Person' in l]))
