"""Steam and smoke over tea and food stalls: a small mesh of 6 loose sheets, the surface P_Smoke makes them rise, grow and fade towards the eye. -> glb/smoke.glb, inst Smoke. args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a9_instances import save,index,quat; src=open(__file__.replace('a54_smoke','a48_night_lights'),encoding='utf-8').read(); exec(src[src.index('def raw('):src.index('def h01(')])
K=6; P=[];F=[];U=[];V=[]
for k in range(K):
    b=len(P); P+=[(-.05,.002*k,.0),(.05,.002*k,0.),(.05,.002*k,.1),(-.05,.002*k,.1)]; F+=[(b,b+1,b+2),(b,b+2,b+3)]; U+=[(0,1),(1,1),(1,0),(0,0)]; V+=[(k/K+.001,.5)]*4
G=GLB(); G.add('SM_Smoke',[dict(mat='P_Smoke',P=np.array(P,float),F=np.array(F),N=np.tile([0,-1.,0],(len(P),1)),UV=[np.array(U,float),np.array(V,float)],C=np.ones((len(P),4)))]); G.save(OUT+'glb/smoke.glb')
J=json.load(open(OUT+'inst/index.json')); rg=np.random.default_rng(77); X=[]
for q in J['Life']:
    if q['file'].startswith('stall_') and q['file'][-1] in'0245': A=rows(q); w=put(A,[-.75,.15,1.02]); X.append(w[rg.random(len(A))<.62])
q=next(q for q in J['Stations'] if 'teastall' in q['file']); X.append(put(rows(q),[.5,.1,1.05])); X=np.concatenate(X)/100
index('Smoke',[save('smoke','Life/SM_Smoke',X[:,0],-X[:,1],X[:,2],quat(np.zeros(len(X))),1.,cd=rg.random((len(X),1)),coll=0,shadow=0,df=0,far=90)]); print('smoke places',len(X))
