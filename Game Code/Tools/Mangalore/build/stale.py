"""are there wrong old shadows? every place: picture as it is, then the shadow memory is emptied once, picture again, compare. args: <pass values, e.g. 0,1> <n places> <seed> [run=0 seconds of running first]"""
import sys,subprocess,os; S=r'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/scripts/photos/work'; sys.path.insert(0,S+'/pylib'); B=r'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/Tools/Mangalore/build'
import numpy as np; from PIL import Image
P=[int(v) for v in sys.argv[1].split(',')]; n=int(sys.argv[2]); seed=sys.argv[3]; run=float(sys.argv[4].split('=')[1]) if len(sys.argv)>4 else 0
L=[l.split('|')[1].strip().rsplit(',',1)[0] for l in subprocess.run(['python',S+'/walkpoints.py','-900,300','2600',str(n),seed,'2'],capture_output=True,text=True).stdout.splitlines() if l.startswith('w')]
R=lambda f:np.asarray(Image.open(f'{S}/{f}.jpg').convert('L').resize((160,100),Image.BOX),float)
for k,g in enumerate(L):
    t=P[k%len(P)]; st=[f'cmd=r.Nanite.Culling.TwoPass {t}',f'go={g},-24','wait=7']
    if run: st+=['cmd=r.Shadow.Virtual.Cache 0','wait=.5','cmd=r.Shadow.Virtual.Cache 1','wait=.5',f'key=W+LeftShift,{run}','wait=1']
    st+=[f'clean=sa{k}','cmd=r.Shadow.Virtual.Cache 0','wait=.5','cmd=r.Shadow.Virtual.Cache 1','wait=1.2',f'clean=sb{k}']
    try: subprocess.run(['python',B+'/g5_see.py',S,*st],capture_output=True,timeout=80); a,b=R(f'sa{k}')[35:],R(f'sb{k}')[35:]; d=(b-a)/(np.maximum(a,b)+8); print('place',k,g,'passes',t+1,'wrong dark',round(float((d>.22).mean()*100),1),'% wrong light',round(float((d<-.22).mean()*100),1),'%',flush=True)
    except Exception as e: print('place',k,'?',str(e)[:80],flush=True)
print('STALEDONE')
